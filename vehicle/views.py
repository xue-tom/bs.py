from urllib.parse import urlparse
from django.contrib.auth.hashers import make_password, check_password
from Cython import returns
from Cython.Compiler.Errors import message
from IPython.testing.tools import full_path
from django.core import paginator
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.http import JsonResponse,HttpResponse,HttpResponseRedirect
from django.shortcuts import render
from .models import *
from django.conf import settings
import logging,datetime,random,re,os
from uuid import uuid4
# 配置日志
logger = logging.getLogger(__name__)
#绘制图表
import matplotlib.pyplot as plt
from io import BytesIO


#注册：从模板找到regist.html，响应到前端
def user_to_regist_views(request):
    return render(request,"user/page/regist.html")

#完成具体注册的业务
def user_regist_views(request):
        uname = request.POST["uname"]
        email = request.POST["email"]
        password = request.POST["upwd"]
        if User.objects.filter(uname=uname).exists():
            return JsonResponse({
                "success": False,
                'message': '用户名已存在'
            })

        email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        if not email_pattern.match(email):
            return JsonResponse({"success": False, "message": "邮箱格式不正确"})
        hashed_password = make_password(password) #密码哈希加密
        user = User(uname=uname, email=email, password=hashed_password)
        user.save()
        return JsonResponse({
                'success': True,
                'message': '注册成功',
                # 添加重定向URL，让前端处理跳转
                'login_url': '/vehicle/user/to_login'
            })

#登陆：完成login.html页面的响应
def user_to_login_views(request):
    return render(request,"user/page/login.html")

#登陆:登陆功能的判断实现
def user_login_views(request):
    uname = request.POST.get("uname","").strip()
    password = request.POST.get("upwd","").strip()
    # 查找用户并验证
    try:
        user = User.objects.get(uname=uname)
    except User.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "密码或用户名错误"
        })

    if not check_password(password, user.password):
        return JsonResponse({
            "success": False,
            "message": "密码或用户名错误"
        })

    request.session["user_id"] = user.id
    request.session["username"] = user.uname
    request.session["role"] = "user"
    request.session.set_expiry(3600)

    return JsonResponse({
        "success": True,
        "message": "登录成功",
        "index_url": "/vehicle/user/to_index"
    })

#退出登录,清除所有session数据
def user_logout_views(request):
    request.session.flush()
    return HttpResponseRedirect('/vehicle/user/to_login')

#首页：完成index.html页面的响应
def user_to_index_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    #把CarInfo表的全部数据传到前端
    car_info = CarInfo.objects.all().order_by('-created_at')  # 按 created_at 字段【降序】排列
    cars_price = CarInfo.objects.all().order_by('price')
    return render(request, "user/page/index.html", locals())

#汽车信息模块：完成car-info.html页面的响应
def user_to_car_info_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    car_info = CarInfo.objects.all()
    category = Category.objects.all()
    brands = Brand.objects.all()
    colors = CarColor.objects.all()
    return render(request,"user/page/car-info.html", locals())

#汽车信息模块里面的查找功能
def user_car_info_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    cname = request.POST.get("cname","").strip() #返回参数不存在，则返回第二个参数作为默认值，去空格换行符
    brand = request.POST.get("brand","")          # 品牌筛选
    color = request.POST.get("color","")          # 颜色筛选
    selected_category = request.GET.get("category", "")  # 分类筛选

    # 获取当前页码，默认为1
    page = request.GET.get("page", 1)

    cars = CarInfo.objects.all()

    # 汽车筛选条件
    if cname:
        cars = cars.filter(car_name__icontains=cname)   #获取汽车信息表中等于搜索名的数据,使用 __icontains支持模糊匹配
    if brand and brand != '全部品牌':
        cars = cars.filter(brand=brand)
    if color and color != '全部颜色':
        cars = cars.filter(color=color)
    if selected_category:
        cars = cars.filter(category=selected_category)

    # 创建分页器，每页显示8个汽车
    paginator = Paginator(cars, 8)

    try:
        # 获取指定页码的汽车
        cars_page = paginator.page(page)
    except PageNotAnInteger:
        # 如果页码不是整数，显示第一页
        cars_page = paginator.page(1)
    except EmptyPage:
        # 如果页码超出范围，显示最后一页
        cars_page = paginator.page(paginator.num_pages)

    #把获取的数据打包,发送到前端car-info.html页面
    context = {
        "category": Category.objects.all(),
        "brands": Brand.objects.all(),
        "colors": CarColor.objects.all(),
        "car_info": cars_page,  # 使用分页后的数据
        "cname": cname,
        "selected_brand": brand,
        "selected_color": color,
        "selected_category": selected_category  # 传递选中的分类
    }
    return render(request, "user/page/car-info.html", context)

#汽车信息去添加对比
def user_to_compare_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    # 如果 session 里没有 'compare_list'，就返回一个空列表
    compare_list = request.session.get('compare_list', [])

    car_id = int(request.POST.get("car_id",''))
    # 如果当前车辆 id 不在对比列表中
    if car_id not in compare_list:
        if len(compare_list) < 4:  # 限制最多4辆
            # 将当前车辆 id 添加到对比列表
            compare_list.append(car_id)
            request.session['compare_list'] = compare_list
            request.session.modified = True
            return JsonResponse({
                "success": True,
                "message": "添加比较成功"
            })
        else:
            return JsonResponse({
                "success": False,
                "message":"最多比较4辆车"
            })
    else:
        return JsonResponse({"success": False, "message": "该车辆已在对比列表中"})

#汽车信息去对比模块
def user_car_info_compare_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    compare_list = request.session.get('compare_list', [])
    cars = CarInfo.objects.filter(id__in=compare_list)  #查找id在compare_list里面的车辆记录，返回QuerySet（查询结果集）
    return render(request, "user/page/compare.html", {'cars': cars})

#删除信息去对比内容
def user_delete_from_compare_views(request):
    # 检查用户是否登录
    user_id = request.session.get('user_id')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login')

    compare_list = request.session.get('compare_list', [])

    # 清空全部
    if request.POST.get('clear_all') == '1':
        request.session['compare_list'] = []
        request.session.modified = True
        return JsonResponse({'success': True, 'message': '已清空所有对比车辆'})

    # 删除单个
    try:
        car_id = int(request.POST.get('car_id', ''))
        if car_id in compare_list:
            compare_list.remove(car_id)
            request.session['compare_list'] = compare_list
            request.session.modified = True
            return JsonResponse({'success': True, 'message': '已移除对比车辆'})
        else:
            return JsonResponse({'success': False, 'message': '车辆不在对比列表'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

#个人中心模块：完成个人中心personal.html页面的响应
def user_to_personal_views(request):
    # 检查用户是否登录
    user_id = request.session.get('user_id')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login')

    # 获取当前选中的标签，默认为地址personal
    content_tab = request.GET.get('tab', 'personal')

    # 获取当前用户ID
    user_id = request.session.get('user_id')

    # 根据不同标签获取对应数据
    context = {'content_tab': content_tab}
    # 根据内容类型准备数据
    if content_tab == 'personal':
        # 获取单个用户对象（使用get）
        try:
            user = User.objects.get(id=user_id)  # get返回单个对象
            context['user'] = user
        except User.DoesNotExist:
            # 处理用户不存在的情况（如session失效）
            return HttpResponseRedirect('/vehicle/user/to_order')

    elif content_tab == 'address':
        # 获取地址数据
        addresses = Address.objects.filter(userid=user_id).order_by('-isdefault', '-addtime') #对查询结果进行排序,`-`表示降序
        context['addresses'] = addresses
    elif content_tab == 'orders':
        #跳转订单界面
        return HttpResponseRedirect('/vehicle/user/to_order')
    elif content_tab == 'favorites':
        #跳转收藏界面
        return HttpResponseRedirect('/vehicle/user/to_favorite')
    return render(request,"user/page/personal.html", context)

# 个人中心模块：更新个人信息
def user_update_personal_views(request):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': '请使用POST方法'
        })

    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '请先登录'
        })
    uname = request.POST.get("uname","").strip()
    new_password = request.POST.get("password","").strip()
    gender = request.POST.get("gender","")
    email = request.POST.get("email","").strip()

    try:
        user = User.objects.get(id=user_id)
        # 更新可修改的字段
        user.uname = uname
        user.gender = gender
        user.email = email

        # 密码不为空时才更新
        if new_password:
            user.password = make_password(new_password)

        user.save()

        return JsonResponse({
            'success': True,
            'message': '信息更新成功'
        })
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': '用户不存在'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'更新失败: {str(e)}'
        })

# 处理用户余额充值
def user_recharge_views(request):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message':'请使用POST方法'
        })
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({
            'success': False,
            'message':'用户未登录，请重新登录'
        })

    # 获取充值金额和支付方式
    try:
        amount = float(request.POST.get("amount",0))
        payment_method = request.POST.get("payment_method","")

        # 验证金额
        if amount < 0:
            return JsonResponse({
                'success': False,
                'message':'充值金额必须大于0元'
            })

        user = User.objects.get(id=user_id)

        # 更新用户余额
        # 如果之前没有余额，设为0
        if user.money is None:
           user.money = 0

        # 增加余额
        user.money += amount
        user.save()

        return JsonResponse({
            'success': True,
            'message':f'已经成功充值{amount}元',
            'new_balance': user.money
        })
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': '用户不存在'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'充值失败: {str(e)}'
        })

#个人中心模块:地址信息添加
def user_add_address_views(request):
    sname = request.POST.get("sname","").strip()
    phone = request.POST.get("phone","").strip()
    address = request.POST.get("address","").strip()
    isdefault = request.POST.get("isdefault","no")

    # 获取当前登录用户的id
    user_id = request.session.get('user_id')

    if not all([sname, phone, address]):
        return JsonResponse({"success": False,"message": "请填写完整的信息"} )

    # 添加地址数量限制检查
    max_addresses = 5
    current_address_count = Address.objects.filter(userid=user_id).count()

    if current_address_count >= max_addresses:
        return JsonResponse({
            'success': False,
            'message': f'最多只能添加{max_addresses}个地址'
        })

    try:
        # 默认地址，如果是“是”，则先清空该用户的其他默认地址
        if isdefault == "yes":
                Address.objects.filter(userid=user_id, isdefault=True).update(isdefault=False)

        # 创建对象并立即保存到数据库
        new_address = Address.objects.create(
                userid=user_id,
                name=sname,
                phone=phone,
                address=address,
                isdefault=(isdefault == "yes")
            )
        new_address.save()

        return JsonResponse({
            'success': True,
            'message': '地址添加成功',
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'地址添加失败: {str(e)}'
        })

# 设置默认地址
def user_set_default_address_views(request):
        address_id = request.POST.get("address_id","")

        if not address_id:
            return JsonResponse({
                'success': False,
                'message': '缺少参数 address_id'
            })

        user_id = request.session.get('user_id')

        try:
            # 将该用户的所有地址设为非默认
            Address.objects.filter(userid=user_id).update(isdefault=False)
            #  将指定地址设为默认
            address = Address.objects.get(id=address_id,userid=user_id)
            address.isdefault = True
            address.save()

            return JsonResponse({
                'success': True,
                'message':'默认地址设置成功'
            })
        except Address.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': f'地址 ID[{address_id}] 不存在或不属于当前用户'
            })
        #通用异常捕获
        except Exception as e:
                    return JsonResponse({
                        'success': False,
                        'message': f'设置失败: {str(e)}'
        })

# 删除用户地址
def user_delete_address_views(request):
    # 检查请求方法
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': '请使用POST方法请求'
        })
    #检查登陆状态
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '用户未登录，请重新登录'
        })

    address_id = request.POST.get("address_id","")
    if not address_id:
        return JsonResponse({
            'success': False,
            'message': '缺少参数 address_id'
        })

    try:
        # 先检查地址是否存在,返回所有符合条件的记录集合
        address = Address.objects.filter(userid=user_id,id=address_id)
        # 执行删除操作
        address.delete()
        return JsonResponse({
            'success': True,
            'message': '删除地址成功'
        })
    except Address.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': f'地址 ID[{address_id}] 不存在或不属于当前用户'
        })
    # 通用异常捕获
    except Exception as e:
        # 记录错误日志
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"删除地址错误: {str(e)}")

        return JsonResponse({
            'success': False,
            'message': f'删除失败: {str(e)}'
        })

# 获取地址详情（用于编辑）
def user_get_address_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '用户未登录，请重新登录'
        })

    address_id = request.POST.get("address_id","")
    if not address_id:
        return JsonResponse({
            'success': False,
            'message': '缺少参数 address_id'
        })
    try:
        address = Address.objects.get(userid=user_id,id=address_id) #返回唯一一条符合条件的记录,没有匹配到记录：抛出DoesNotExist异常
        return JsonResponse({
            'success': True,
            'address': {
                'id': address.id,
                'name': address.name,
                'phone': address.phone,
                'address': address.address,
                'isdefault': address.isdefault
            }
        })
    except Address.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': f'地址 ID[{address_id}] 不存在或不属于当前用户'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'获取地址失败: {str(e)}'
        })

# 编辑地址信息
def user_edit_address_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '用户未登录，请重新登录'
        })

    address_id = request.POST.get("address_id", "")
    sname = request.POST.get("sname", "").strip()
    phone = request.POST.get("phone", "").strip()
    address = request.POST.get("address", "").strip()
    isdefault = request.POST.get("isdefault", "no")

    # 验证参数
    if not all([address_id, sname, phone, address]):
        return JsonResponse({
            'success': False,
            'message': '请填写完整的信息'
        })
    try:
        new_address = Address.objects.get(id=address_id,userid=user_id)

        # 处理默认地址逻辑
        if isdefault == "yes":
            # 清除其他默认地址
            Address.objects.filter(userid=user_id, isdefault=True).update(isdefault=False)
            new_address.isdefault = True

        new_address.name = sname
        new_address.phone = phone
        new_address.address = address
        new_address.save()
        return JsonResponse({
            'success': True,
            'message': '地址修改成功'
        })

    except Address.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': '地址不存在或无权修改'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'修改失败: {str(e)}'
        })

#汽车详情模块，传入点击车辆id
def user_to_detail_views(request,id):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    car = CarInfo.objects.get(id=id)
    user = User.objects.get(id=user_id)
    collect = Favorite.objects.filter(car_id=car,user_id=user).exists()

    return  render(request,"user/page/car-detail.html",{'car':car,'collect':collect})

#汽车详情模块:商品单独购买
def user_detail_pay_order_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({ 'success': False,'message': '请先登录'})

    car_id = request.POST.get("car_id","").strip()
    if not car_id:
        return JsonResponse({
            'success': False,
            'message':'汽车id,参数不对'
        })

    try:
        car = CarInfo.objects.get(id=car_id)
        my_cart = MyCart.objects.create(
            addtime=timezone.now(),
            userid=user_id,
            goodid=car.id,
            goodname=car.car_name,
            picture=car.image,
            buynumber=1,
            price=car.price
        )

        cart_id=my_cart.id
        return JsonResponse({
            'success': True,
            'message':'商品单独添加成功',
            'cart_id': cart_id
        })

    except CarInfo.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message':'车辆不存在'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message':f'操作失败: {str(e)}'
        })

# 汽车详情模块:商品单独购买去确认界面
def user_detail_confirm_order_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    cart_id = request.GET.get("cart_id", "").strip()
    if not cart_id:
        return HttpResponse("获购物车id失败，请重试")

    try:
        # 使用filter查询后，检查结果是否存在
        cart_items = MyCart.objects.filter(id=cart_id, userid=user_id)
        if not cart_items.exists():  # 检查是否有数据
            return HttpResponse("购物车记录不存在，请重试")

    except Exception as e:
        logger.error(f"查询单个购物车失败: {str(e)}")
        return HttpResponse("获取单个购物车数据失败，请重试")

    for cart in cart_items:
        cart.item_total = cart.price * cart.buynumber  # 单个总价属性

    total_price = sum(float(cart.item_total) for cart in cart_items)
    #  查询用户的收货地址
    addresses = Address.objects.filter(userid=user_id).order_by('-isdefault')  # 优先显示默认地址

    return render(request, "user/page/order-confirm.html",{
        'cart_items': cart_items,  # 购物车商品列表
        'total_price': round(total_price, 2),  # 总金额（保留2位小数）
        'addresses': addresses , # 用户地址列表
        'cart_id':cart_id,  # 传入购物车id，代表单独购买
    })

# 汽车详情模块:添加收藏功能
def user_toggle_favorite_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    car_id = request.POST.get("car_id", "").strip()
    if not car_id:
        return JsonResponse({'success': False, 'message': '缺少汽车ID'})

    try:
        # 获取对象,ForeignKey 在赋值时，必须传 User对象，而不能直接传一个整数 ID
        user = User.objects.get(id=user_id)
        car = CarInfo.objects.get(id=car_id)

        # 查找是否已有收藏记录
        favorite = Favorite.objects.filter(user_id=user, car_id=car).first()

        if favorite:
            # 取消收藏
            favorite.delete()
            action = '取消收藏成功'
        else:
            # 添加收藏
            Favorite.objects.create(
                user_id=user,  # 注意这里传对象
                car_id=car     # 注意这里传对象
            )
            action = '收藏成功'

        return JsonResponse({'success': True, 'message': action})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'操作失败: {str(e)}'})

#汽车收藏页面展示
def user_to_favorite_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    favorite_cars = CarInfo.objects.filter(
        favorite__user_id=user_id      #双下划线__进行跨表查询
    ).select_related().distinct()      #.select_related()使用JOIN查询，一次性获取相关联的表数据  .distinct() - 去重

    # 分页
    paginator = Paginator(favorite_cars, 8)  # 每页8条
    page = request.GET.get("page", 1)
    try:
        favorite_page = paginator.page(page)
    except PageNotAnInteger:
        favorite_page = paginator.page(1)
    except EmptyPage:
        favorite_page = paginator.page(paginator.num_pages)

    context = {
        'favorite_cars': favorite_cars,   # 所有收藏的车
        'favorite_page': favorite_page,   # 当前页
        'total_count': favorite_cars.count(),  # 总收藏数量
    }
    return render(request, "user/page/favorite.html",context)

#用户取消收藏
def user_cancel_favorite_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    car_id = request.POST.get("car_id", "").strip()
    if not car_id:
        return JsonResponse({"success": False, 'message': '参数错误,缺少car_id'})
    try:
        favorite = Favorite.objects.get(
            user_id_id=user_id,  # 外键字段名+_id → 对应数据库中的user_id列（数字）
            car_id_id=car_id  # 外键字段名+_id → 对应数据库中的car_id列（数字）
        )
        favorite.delete()
        return JsonResponse({'success': True, 'message': '取消收藏成功'})

    except Exception as e:
        # 捕获其他可能的异常
        print(f"取消收藏异常：{str(e)}")  # 可在日志中记录
        return JsonResponse({"success": False, 'message': '服务器异常，请稍后重试'})

#立即购买返回汽车信息页面,清除单独购物车
def user_recover_car_info_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    cart_id = request.GET.get("cart_id", "").strip()
    cart = MyCart.objects.get(id=cart_id)
    cart.delete()
    cart.save()
    return HttpResponseRedirect('/vehicle/user/car_info')

#商品添加进购物车
def user_to_add_my_cart_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '请先登录'
        })

    # 获取车辆ID
    car_id = request.POST.get("car_id","")
    if not car_id:
        return JsonResponse({
            'success': False,
            'message': '缺少车辆ID'
        })

    try:
        # 查询车辆信息
        car = CarInfo.objects.get(id=car_id)

        # 检查购物车中是否已存在该商品
        cart_item = MyCart.objects.filter(userid=user_id, goodid=car_id).first()

        if cart_item:
            # 已存在则数量+1
            cart_item.buynumber += 1
            cart_item.save()
        else:
            # 不存在则创建新记录
            MyCart.objects.create(
                addtime=timezone.now(),
                userid=user_id,
                goodid=car.id,
                goodname=car.car_name,
                picture=car.image,
                buynumber=1,
                price=car.price
            )

        return JsonResponse({
            'success': True,
            'message': '添加购物车成功'
        })

    except CarInfo.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': '车辆不存在'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'操作失败: {str(e)}'
        })

#购物车模块：完成购物车my-cart.html页面的响应
def user_to_my_cart_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect("/vehicle/user/to_login")

    # 获取用户的购物车
    goods =MyCart.objects.filter(userid=user_id)

    # 给每件商品添加一个单个总价属性
    for cart in goods:
        cart.item_total = cart.price * cart.buynumber

    total_price = sum(float(cart.item_total) for cart in goods) # 计算总价
    return render(request,"user/page/my-cart.html",{
        'goods':goods,
        'total_price':round(total_price, 2)   # 总金额（保留2位小数）
    })

#删除购物车商品
def user_del_my_cart_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '请先登录'
        })

    #获取购物车id
    cart_id = request.POST.get("cart_id","")
    if not cart_id:
        return JsonResponse({
            'success': False,
            'message':'购物车ID无效'
        })
    try:
        cart = MyCart.objects.get(id=cart_id,userid=user_id)
        cart.delete()
        return JsonResponse({
            'success': True,
            'message':'购物车删除成功'
        })
    except MyCart.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message':'这个购物车不存在'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'操作失败: {str(e)}'
        })

# 更新购物车商品数量
def user_update_art_quantity_views(request):
    # 检查请求方法
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': '请使用POST方法请求'
        })

    # 检查用户登录状态
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '用户未登录，请重新登录'
        })

    # 获取请求参数
    cart_id = request.POST.get('cart_id', '').strip()
    quantity = request.POST.get('quantity', '').strip()

    if not cart_id:
        return JsonResponse({
            'success': False,
            'message': '缺少购物车ID参数'
        })

    try:
        # 转换数量为整数并验证
        quantity = int(quantity)
        if quantity < 1:
            return JsonResponse({
                'success': False,
                'message': '商品数量不能小于1'
            })
    except ValueError:
        return JsonResponse({
            'success': False,
            'message': '数量必须是有效的数字'
        })

    try:
        # 查找当前用户的购物车项
        single_cart = MyCart.objects.get(id=cart_id,userid=user_id)

         # 更新数量和更新时间
        single_cart.buynumber = quantity
        single_cart.addtime = timezone.now()
        single_cart.save()

        # 计算更新后的总价
        item_total = single_cart.price * quantity

        return JsonResponse({
            'success': True,
            'message': '数量更新成功',
            'item_total': item_total,  # 返回当前商品的总价，方便前端更新
            'quantity': quantity  # 返回更新后的数量
        })
    except MyCart.DoesNotExist:
        logger.warning(f"用户{user_id}尝试更新不存在的购物车项{cart_id}")
        return JsonResponse({
            'success': False,
            'message': '购物车项不存在或不属于当前用户'
        })
    except Exception as e:
        logger.error(f"更新购物车数量失败: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'message': f'更新失败: {str(e)}'
        })

#购物车去订单确认页面
def user_to_order_confirm_views(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    # 查询当前用户的购物车商品
    try:
        cart_items = MyCart.objects.filter(userid=user_id)
        if not cart_items.exists():
            # 购物车为空时返回购物车页面并提示
            return HttpResponseRedirect('/vehicle/user/to_my_cart/?empty=1')
    except Exception as e:
        logger.error(f"查询购物车失败: {str(e)}")
        return HttpResponse("获取购物车数据失败，请重试")

    # 给每件商品添加一个单个总价属性
    for cart in cart_items:
        cart.item_total = cart.price * cart.buynumber    #单个总价属性

    total_price = sum(float(cart.item_total) for cart in cart_items) # 计算总价

    #  查询用户的收货地址
    addresses = Address.objects.filter(userid=user_id).order_by('-isdefault')  # 优先显示默认地址


    return render(request, "user/page/order-confirm.html",{
        'cart_items': cart_items,  # 购物车商品列表
        'total_price': round(total_price, 2),  # 总金额（保留2位小数）
        'addresses': addresses  # 用户地址列表
    })

# 生成唯一订单编号（格式：时间戳+4位随机数）
def generate_order_no():
    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    random_num = random.randint(1000, 9999)
    return f"ORD{timestamp}{random_num}"

# 订单支付处理
def user_to_pay_order_views(request):
    # 1.验证用户登录状态
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})

    address_id = request.POST.get("address_id", "").strip()
    total_price = request.POST.get("total_price", "").strip()
    cart_ids = request.POST.get("cart_ids", "").strip()

    # 2.参数校验
    if not all([address_id, total_price]):
        return JsonResponse({'success': False, 'message': '缺少必要的订单参数'})

    try:
        total_price = float(total_price)
    except ValueError:
        return JsonResponse({'success': False, 'message': '订单金额格式错误'})

    # 3. 查询用户、地址、购物车数据
    try:
        user = User.objects.get(id=user_id)
        if user.money is None:
            user.money = 0.0

        if user.money < total_price:
            return JsonResponse({
                'success': False,
                'message': f'余额不足！当前余额：{user.money:.2f} RMB，需支付：{total_price:.2f} RMB',
                'need_recharge': True
            })

        # 4获取选中的收货地址和购物车商品（验证归属当前用户，确保不为空）
        address = Address.objects.get(id=address_id, userid=user_id)

        #判断立即购买还是购物车购买
        if cart_ids:  #立即购买
            cart_items = MyCart.objects.filter(id=cart_ids,userid=user_id)
        else:  #购物车购买
            cart_items = MyCart.objects.filter(userid=user_id)

        if cart_items is None:
            return JsonResponse({'success': False, 'message': '购物车为空，无法创建订单'})

    except Exception as e:
        logger.error(f"支付前数据查询失败：{str(e)}")
        return JsonResponse({'success': False, 'message': f'系统错误：{str(e)}'})

    # 5. 创建订单（原子操作，确保数据一致性）
    try:
        # 创建订单主表（Order）
        order_no = generate_order_no() # 生成唯一订单号
        new_order = Order.objects.create(
            order_no=order_no,
            userid=user_id,
            address_id=address_id,
            receiver_name=address.name,
            receiver_phone=address.phone,
            receiver_address=address.address,
            total_price=total_price,
            create_time=datetime.datetime.now(),
            status='paid'  # 模拟支付成功
        )

        #创建订单项表（OrderItem，关联订单主表）
        for cart in cart_items:
            # 计算单项总价（单价*数量）
            item_total = cart.price * cart.buynumber
            OrderItem.objects.create(
                order_id=new_order.id,
                car_id=cart.goodid,
                car_name=cart.goodname,
                car_image=cart.picture,
                price=cart.price,
                buynumber=cart.buynumber,
                total_price=item_total
            )

         #6 扣减用户余额（更新用户表）
        user.money -= total_price
        user.save()

        # 7 清空本次付款的购物车（订单创建成功后）
        cart_items.delete()

        # 8 返回支付成功结果（携带订单ID）
        return JsonResponse({
            'success': True,
            'message': '支付成功！',
            'order_id': new_order.id,
            'order_no': order_no
        })

    except Exception as e:
        logger.error(f"订单创建/支付失败：{str(e)}")
        return JsonResponse({'success': False, 'message': f'支付失败：{str(e)}'})

#暂时保存订单功能
def user_save_order_temporarily_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({"success": False, "message": "请先登录"})

    cart_ids = request.POST.get("cart_ids", "")
    address_id = request.POST.get("address_id", "").strip()
    total_price = request.POST.get("total_price", "0").strip()

    if cart_ids:
        #立即购买(单个商品)
        cart_items = MyCart.objects.filter(id=cart_ids,userid=user_id)
    else:
        #购物车(所有商品)
        cart_items = MyCart.objects.filter(userid=user_id)

    if not cart_items.exists():
        return JsonResponse({"success": False, "message": "购物车商品不存在"})

    # 查询收货地址
    address = Address.objects.get(id=address_id, userid=user_id)

    try:
        # 创建订单主表（Order）
        order_no = generate_order_no() # 生成唯一订单号
        new_order = Order.objects.create(
            order_no=order_no,
            userid=user_id,
            address_id=address_id,
            receiver_name=address.name,
            receiver_phone=address.phone,
            receiver_address=address.address,
            total_price=total_price,
            create_time=datetime.datetime.now(),
            status='unpaid'  # 未支付
        )

        # 创建订单项表（OrderItem，关联订单主表）
        for cart in cart_items:
            # 计算单项总价（单价*数量）
            item_total = cart.price * cart.buynumber
            OrderItem.objects.create(
                order_id=new_order.id,
                car_id=cart.goodid,
                car_name=cart.goodname,
                car_image=cart.picture,
                price=cart.price,
                buynumber=cart.buynumber,
                total_price=item_total
            )

        # 清空已经创建订单的购物车
        cart_items.delete()

        # 返回支付成功结果（携带订单ID）
        return JsonResponse({
            'success': True,
            'message': '订单已暂存，可在订单列表中查看！',
        })

    except Exception as e:
        logger.error(f"订单创建/支付失败：{str(e)}")
        return JsonResponse({'success': False, 'message': f'支付失败：{str(e)}'})

# 支付成功页面（展示订单详情）
#跳转订单页面
def user_to_order_views(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    # 获取当前选中的订单状态
    status = request.GET.get('status', 'all')

    # 获取当前页码，默认为1
    page = request.GET.get('page', 1)

    # 获取当前用户的所有订单
    orders = Order.objects.filter(userid=user_id)

    if status != "all" and status in dict(Order.ORDER_STATUS):
        orders = orders.filter(status=status)

     # 按创建时间倒序排列（最新的在前）
    orders = orders.order_by('-create_time')

    # 创建分页器，每页显示5个订单
    paginator = Paginator(orders, 5)

    try:
        # 获取指定页码的订单
        order_page = paginator.page(page)
    except PageNotAnInteger:
        # 如果页码不是整数，显示第一页
        order_page = paginator.page(1)
    except EmptyPage:
        # 如果页码超出范围，显示最后一页
        order_page = paginator.page(paginator.num_pages)

    # 准备订单数据，包含订单项
    order_data = []
    for order in order_page.object_list:  # 使用分页后的数据,object_list 是分页对象
        order_items = OrderItem.objects.filter(order_id=order.id)
        order_data.append({
            'order': order,
            'items': order_items,
        })

    return render(request, "user/page/order.html", {
        'order_data': order_data,
        'status': status,
        'username': request.session.get('username', ''),
        'order_page': order_page,  # 传递分页对象到模板
    })

# 订单页面退款
def user_to_refund_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})

    #获取订单id
    order_id = request.POST.get('order_id', '')

    if not order_id:
        return JsonResponse({'success': False, 'message': '缺少必要的订单参数'})

    try:
        # 查询订单并验证归属
        order = Order.objects.get(id=order_id, userid=user_id)

        if order.status != 'paid':
            return JsonResponse({
                'success': False,
                'message': '只有已支付的订单可以申请退款'
            })

        user = User.objects.get(id=user_id)
        #退款
        user.money += order.total_price
        user.save()
        #更新状态，已退款
        order.status = 'refunded'
        order.save()

        return JsonResponse({
            'success': True,
            'message': '退款成功'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'处理失败：{str(e)}'
        })

# 订单立即支付
def user_new_pay_order_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})

    # 获取订单id
    order_id = request.POST.get('order_id', '')

    if not order_id:
         return JsonResponse({
             "success": False,
             "message":"未找到订单ID"
         })

    order = Order.objects.get(id=order_id, userid=user_id)
    try:
        user = User.objects.get(id=user_id)
        if user.money is None:
            user.money = 0.00

        if user.money < order.total_price:
            return JsonResponse({
                'success': False,
                'message': f'余额不足！当前余额：{user.money:.2f} RMB，需支付：{order.total_price:.2f} RMB',
                'need_recharge': True
            })

        # 支付
        user.money -= order.total_price
        user.save()
        # 更新状态，已支付
        order.status = 'paid'
        order.save()

        return JsonResponse({
            'success': True,
            'message': '支付成功'
        })

    except Exception as e:
        logger.error(f"支付前数据查询失败：{str(e)}")
        return JsonResponse({'success': False, 'message': f'系统错误：{str(e)}'})

# 用户订单详情
def user_order_detail_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')

    order_id = request.GET.get("order_id", "").strip()

    if not order_id:
        return HttpResponse("参数错误：缺少或无效的订单 ID")

    order = Order.objects.get(id=order_id)
    user = User.objects.get(id=order.userid)
    order_items = OrderItem.objects.filter(order_id=order_id)
    order_date = {
        "order": order,
        "order_items": order_items,
        "user": user,
    }

    return render(request, "user/page/user-order-detail.html", order_date)

#用户设置订单为取消
def user_cancel_order_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})

    #获取订单id
    order_id = request.POST.get('order_id', '')
    if not order_id:
        return JsonResponse({'success': False, 'message': '缺少必要的订单参数'})

    order = Order.objects.get(id=order_id)
    order.status = "cancelled"
    order.save()

    return JsonResponse({
        'success': True,
        'message':"商品订单已取消"
    })

# 咨询消息模态框信息展示
def user_consult_message_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({'success': False, 'message': '请先登录'})

    try:
        user_obj = User.objects.get(id=user_id)
        consult_messages = ConsultMessage.objects.filter(user=user_obj).order_by('addtime')
        messages = [
            {
                'ask': msg.ask,
                'reply': msg.reply if msg.reply else "",
                'isreply': msg.isreply
            } for msg in consult_messages
        ]
        return JsonResponse({
            'success': True,
            'consult_messages': messages
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'获取消息失败: {str(e)}'})

# 用户发送咨询消息
def user_send_consult_message_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({
            'success': False,
            'message': '请先登录'
        })

    message_text = request.POST.get("message","").strip()
    if  not message_text:
        return JsonResponse({
            'success': False,
            'message': '消息内容不能为空'
        })

    try:
        user_obj = User.objects.get(id=user_id) # 获取 User 模型实例
        ConsultMessage.objects.create(
            user = user_obj, # 外键字段传对象
            ask  = message_text,
            isreply = 0,
        )
        return JsonResponse({
            'success': True,
            'message': '发送成功',
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'发送失败: {str(e)}'
        })





#管理员模块
#登陆:登陆功能的判断实现
def admin_login_views(request):
    uname = request.POST.get("uname","").strip()
    password = request.POST.get("upwd","").strip()

    if not uname or not password:
        return JsonResponse({
            "success": False,
            "message": "用户名和密码不能为空"
        })

    try:
        # role 不为 0 的用户作为管理员
        admin = User.objects.get(uname=uname, role=1)
    except User.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "管理员账号或密码错误"
        })

    if check_password(password, admin.password):
        request.session["user_id"] = admin.id
        request.session["username"] = admin.uname
        request.session["role"] = "admin"
        request.session.set_expiry(3600)

        return JsonResponse({
            "success": True,
            "message": "登录成功",
            "index_url": "/vehicle/admin/index/"
        })

#去管理员首页
def admin_index_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    #首页数据统计
    total_users = User.objects.count()
    total_orders = Order.objects.count()
    total_cars = CarInfo.objects.count()
    total_brands = Brand.objects.count()

    #1.用户分页逻辑
    uname = request.GET.get("uname", "").strip()  # 搜索框输入值
    users = User.objects.all().order_by('-role', '-id')  # 先按身份，再按ID倒序

    if uname:
        users = users.filter(uname__icontains=uname) # __icontains支持模糊匹配

    page_size = 8  #分页配置：每页显示8个用户
    paginator = Paginator(users, page_size)
    page = request.GET.get('page', 1)

    try:
        user_page = paginator.page(page)
    except PageNotAnInteger:
        #不是整数, 显示第1页
        user_page = paginator.page(1)
    except EmptyPage:
        # 页码超出范围 ,显示最后1页
        user_page = paginator.page(paginator.num_pages)

    # 2. 汽车信息分页逻辑
    car_name = request.GET.get("car_name", "").strip()  # 搜索框输入值
    car_info =CarInfo.objects.all()
    if car_name:
        car_info = car_info.filter(car_name__icontains=car_name) # __icontains支持模糊匹配

    car_page_size =8     # 每页显示6辆汽车
    car_paginator = Paginator(car_info, car_page_size)
    car_page_num = request.GET.get('car_page', 1)

    try:
        car_page = car_paginator.page(car_page_num)
    except PageNotAnInteger:
        car_page = car_paginator.page(1)
    except EmptyPage:    # 页码超出范围 ,显示最后1页
        car_page = car_paginator.page(paginator.num_pages)

    # 3. 颜色信息
    car_color = request.GET.get("car_color", "").strip()  # 搜索框输入值
    color = CarColor.objects.all()
    if car_color:
        color = color.filter(color__icontains=car_color)

    # 4. 类型信息
    car_type = request.GET.get("car_type", "").strip()  # 搜索框输入值
    category =Category.objects.all()
    if car_type:
        category = category.filter(category__icontains=car_type)

    # 5. 品牌信息
    car_brand = request.GET.get("car_brand", "").strip()  # 搜索框输入值
    brand = Brand.objects.all()
    if car_brand:
        brand = brand.filter(brand__icontains=car_brand)

    # 6. 用户咨询信息
    consult_user = request.GET.get("consult_user", "").strip()  # 搜索框输入值

    status2 = request.GET.get('status2', 'all')
    if status2 == 'unreplied':
        consults = ConsultMessage.objects.filter(isreply=0).order_by('-addtime')
    elif status2 == 'replied':
        consults = ConsultMessage.objects.filter(isreply=1).order_by('-addtime')
    else:
        consults = ConsultMessage.objects.all().order_by('isreply', '-addtime')

    # 添加用户搜索过滤
    if consult_user:
        consults = consults.filter(user__uname__icontains=consult_user)

    consult_page_size = 8
    consult_paginator = Paginator(consults, consult_page_size)
    #获取当前页数
    consult_page_num = request.GET.get('consult_page', 1)

    try:
        consult_page = consult_paginator.page(consult_page_num)
    except PageNotAnInteger:
        consult_page = consult_paginator.page(1)
    except EmptyPage:
        consult_page = consult_paginator.page(consult_paginator.num_pages)

    # 7. 订单信息
    # 获取当前选中的订单状态
    status = request.GET.get('status', 'all')
    order_no = request.GET.get('order_no', '').strip()# 搜索框输入值

    order_date =[]
    orders = Order.objects.all()
    if order_no:
        orders = orders.filter(order_no__icontains=order_no)
    #获取对应状态订单
    if status !='all' and status in dict(Order.ORDER_STATUS):
        orders = orders.filter(status=status)
    #订单信息分页逻辑
    order_page_size =6
    order_paginator = Paginator(orders, order_page_size)
    order_page_num = request.GET.get('order_page', 1)

    try:
        order_page = order_paginator.page(order_page_num)
    except PageNotAnInteger:
        order_page = order_paginator.page(1)
    except EmptyPage:    # 页码超出范围 ,显示最后1页
        order_page = order_paginator.page(paginator.num_pages)


    for order in  order_page.object_list:  # 使用分页后的数据,object_list 是分页对象:
        order_items = OrderItem.objects.filter(order_id=order.id)
        order_date.append({
            'order': order,
            'items': order_items,
        })

    context = {
        "users": user_page,
        "role": role,
        "car_info": car_page,
        "color": color,
        "category": category,
        "brand": brand,
        "order_date": order_date,
        'order_page': order_page,  # 传递分页对象到模板
        "status": status, #订单信息状态
        "status2": status2, #咨询信息状态
        'consult_messages': consult_page,

        #数据统计
        'total_users': total_users,
        'total_orders': total_orders,
        'total_cars': total_cars,
        'total_brands': total_brands,

        #传递搜索关键词到模板用于回显
        'search_uname': uname,
        'search_car_uname':car_name,
        'search_car_color':car_color,
        'search_car_brand': car_brand,
        'search_car_type': car_type,
        'search_order_no': order_no,
        'search_consult_user': consult_user,
    }
    return render(request,"admin/page/index.html", context)

#管理员首页订单图
def admin_chart_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置支持中文的字体
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号乱码

    # 统计数据
    status_counts = {
        '未支付': Order.objects.filter(status='unpaid').count(),
        '已支付': Order.objects.filter(status='paid').count(),
        '已完成': Order.objects.filter(status='completed').count(),
        '已取消': Order.objects.filter(status='cancelled').count(),
        '已退款': Order.objects.filter(status='refunded').count()
    }

    # 2. 绘制饼图
    fig, ax = plt.subplots()  #创建一个图表和坐标轴对象
    #绘制饼图（饼图各部分的数值，各部分的标签，显示百分比，保留一位小数）
    ax.pie(status_counts.values(), labels=status_counts.keys(), autopct='%1.1f%%')

    # 3. 输出为 PNG
    buf = BytesIO() #创建一个内存缓冲区
    plt.savefig(buf, format='png') #将图表保存到内存缓冲区，格式为 PNG
    plt.close(fig) #关闭图表，释放资源
    buf.seek(0)  #将缓冲区指针移到开始位置

    #返回包含图像数据的 HTTP 响应，指定内容类型为 PNG 图像
    return HttpResponse(buf.read(), content_type='image/png') #buf.read() 会读取缓冲区中的图片所有二进制数据

#管理员添加/编辑用户
def admin_update_user_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    userId = request.POST.get("userId", "").strip()
    username = request.POST.get("username","").strip()
    email  = request.POST.get("email","").strip()
    password = request.POST.get("password","").strip()
    gender = request.POST.get("gender","")
    user_role = request.POST.get("role","0")
    if not all([username, email, password, gender]):
        return JsonResponse({"success": False,"message": "请填写完整的信息"} )

    try:
        # 判断是添加还是编辑
        if userId:
            user = User.objects.get(id=userId)
            user.uname = username
            user.email = email
            user.password = password
            user.gender = gender
            user.role = int(user_role)
            user.save()
            return JsonResponse({
                'success': True,
                'message': '用户更新成功'
            })
        else:
            if User.objects.filter(uname=username).exists():
                 return JsonResponse({"success":False,"message":"用户名已经存在"})

            user = User(
                uname=username,
                email=email,
                password=password,
                gender=gender,
                role=int(user_role),
                addtime = datetime.datetime.now()
            )
            user.save()
            return JsonResponse({
                'success': True,
                'message': '用户添加成功'
            })
    except User.DoesNotExist:
        return JsonResponse({"success": False, "message": "用户不存在"})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})

#管理员删除用户
def admin_delete_user_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    userID = request.POST.get("userID","")

    try:
        user = User.objects.get(id=userID)

        if user == User.objects.get(id=user_id):
            return JsonResponse({
                'success': False,
                'message':'不能删除自己'
            })

        user.delete()
        return JsonResponse({
            'success': True,
            'message':f'删除{user.uname}成功'
        })

        # 通用异常捕获
    except Exception as e:
        return JsonResponse({'success': False,'message': f'删除失败: {str(e)}' })

#管理员获取用户信息（用于编辑）
def admin_get_user_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    userId = request.POST.get("userID", "")

    try:
        user = User.objects.get(id=userId)

        userDate={
            "id":user.id,
            "uname":user.uname,
            "email":user.email,
            "password":user.password,
            "gender":user.gender,
            "role": user.role,
        }
        return JsonResponse({
            "success": True,
            "userDate":userDate
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'获取地址失败: {str(e)}'
        })

#管理员用户咨询
def admin_reply_consult_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    consult_id = request.POST.get("consultId","")
    reply_content = request.POST.get("replyContent","")
    if not reply_content:
        return JsonResponse({'success': False, 'message': '回复内容不能为空'})
    try:
        user_obj = User.objects.get(id=user_id)  # 获取 User 模型实例
        consult  = ConsultMessage.objects.get(id=consult_id)
        consult.admin=user_obj
        consult.reply = reply_content
        consult.isreply = 1
        consult.save()
        return JsonResponse({'success': True, 'message': '回复成功'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'回复失败: {str(e)}'})

#管理员删除用户咨询
def admin_consult_message_delete_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    consult_id = request.POST.get("consultId","")
    try:
        consult = ConsultMessage.objects.get(id=consult_id)
        consult.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'删除失败: {str(e)}'})

#响应：管理员添加汽车信息页面(编辑)
def admin_to_add_car_info_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    try:
        category = Category.objects.all()
        brands = Brand.objects.all()
        colors = CarColor.objects.all()

        # 获取汽车ID参数（判断是否编辑）
        car_id = request.GET.get("car_id","")
        car_info = None
        if car_id:
            car_info = CarInfo.objects.get(id=car_id)

        context = {
                "category":category,
                "brands":brands,
                "colors":colors,
                "car_info":car_info,   # 编辑时传递汽车信息
        }

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'获取用户信息失败: {str(e)}'
        })

    return render(request,"admin/page/add-car-Info.html", context)

#管理员进行添加汽车
def admin_add_car_info_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    car_name = request.POST.get("car_name","").strip()
    engineType= request.POST.get("engineType","").strip()
    releaseYear= request.POST.get("releaseYear","")
    category= request.POST.get("category","")
    carColor= request.POST.get("carColor","")
    brand= request.POST.get("brand","")
    transmission_type= request.POST.get("transmission_type","")
    description=request.POST.get("description","").strip()
    seat = request.POST.get("seat", "").strip()

    #转换字符类型
    price_str = request.POST.get("price", "").strip()
    price = float(price_str) if price_str else None
    breaking100_seconds_str = request.POST.get("breaking100_seconds", "").strip()
    breaking100_seconds = float(breaking100_seconds_str) if breaking100_seconds_str else None
    car_image = request.FILES.get('carImage')  # 获取图片文件
    image_path = None  # 初始化图片路径

    if car_image:
        # 构建文件保存路径和文件名,防止文件名重复，加上UUID
        name_extension = os.path.splitext(car_image.name)[1].lower()  # 获取原始扩展名并转换为小写
        # 检查文件扩展名是否合法
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif']
        if name_extension not in allowed_extensions:
            file_extension = '.jpg'  # .jpg作为默认
        else:
            file_extension = name_extension

        image_filename = f'25000{uuid4()}{file_extension}'

        base_dir_path = "static/admin/img/"
        # 构建完整的服务器文件系统路径来保存文件
        full_file_system_path = os.path.join(settings.MEDIA_ROOT, base_dir_path)

        # 确保目录存在，如果不存在则创建
        os.makedirs(full_file_system_path, exist_ok=True)

        # 完整的图片文件保存路径
        full_file_path = os.path.join(full_file_system_path, image_filename)
        # 保存文件
        with open(full_file_path, 'wb') as destination:  # with结束时自动关闭文件，打开后的文件对象
            for chunk in car_image.chunks():  # 把文件分块（chunk）读取
                destination.write(chunk)  # 把当数据块写入硬盘上

        # 使用 request.scheme 和 request.get_host() 来动态获取当前站点的协议和域名
        image_path = f"{request.scheme}://{request.get_host()}/{base_dir_path}/{image_filename}"

    if CarInfo.objects.filter(car_name=car_name).exists():
        return JsonResponse({"success": False, "message": "车辆名已经存在"})

    car_info = CarInfo(
        car_name=car_name,
        category=category,
        brand=brand,
        image=image_path,
        color=carColor,
        seat=seat,
        transmission_type=transmission_type,
        engine_displacement=engineType,
        release_year=releaseYear,
        car_details=description,
        price=price,
        breaking100_seconds=breaking100_seconds,
        created_at = datetime.datetime.now()
    )

    car_info.save()
    return JsonResponse({
        'success': True,
        'message': '汽车信息添加成功'
    })

#管理员删除汽车信息
def admin_delete_car_info_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    car_id = request.POST.get("carID","")

    if not car_id:
        return JsonResponse({'success': False, 'message': '汽车ID不能为空'})

    try:
        car_info = CarInfo.objects.get(id=car_id)
        # 在删除数前，先获取图片路径
        img_path = car_info.image
        # 删除数据库记录
        car_info.delete()

        # 删除服务器上的图片文件
        if img_path:
            parsed_url = urlparse(img_path)   # 解析URL，提取相对路径
            relative_path = parsed_url.path.lstrip('/')  #提取URL中的路径部分,移除开头的斜杠

            # 使用 os.path.join 自动处理路径分隔符
            full_path = os.path.join(settings.MEDIA_ROOT, relative_path)

            # 规范化路径（统一斜杠）
            full_path = os.path.normpath(full_path)

            # 检查文件是否存在并删除
            if os.path.exists(full_path):
                os.remove(full_path)
                logger.info(f"已删除图片文件: {full_path}")

        return JsonResponse({
            'success': True,
            'message': f'删除{car_info.car_name}成功'
        })
    except Exception as e:
        logger.error(f"删除汽车失败: {str(e)}")
        return JsonResponse({'success': False, 'message': f'删除失败: {str(e)}'})

#管理员编辑汽车信息
def admin_edit_car_info_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect('/vehicle/user/to_login/')
    if role != "admin":
        return HttpResponse("账户不是管理员")

    car_name = request.POST.get("car_name","").strip()
    engineType= request.POST.get("engineType","").strip()
    releaseYear= request.POST.get("releaseYear","")
    category= request.POST.get("category","")
    carColor= request.POST.get("carColor","")
    brand= request.POST.get("brand","")
    transmission_type= request.POST.get("transmission_type","")
    description=request.POST.get("description","").strip()
    seat = request.POST.get("seat", "").strip()

    #转换字符类型
    price_str = request.POST.get("price", "").strip()
    price = float(price_str) if price_str else None

    breaking100_seconds_str = request.POST.get("breaking100_seconds", "").strip()
    breaking100_seconds = float(breaking100_seconds_str) if breaking100_seconds_str else None

    car_image = request.FILES.get('carImage')  # 获取图片文件
    image_path = None  # 初始化图片路径

    #获取车辆id
    car_id = request.POST.get("car_id","")

    if not car_id:
        return JsonResponse({'success': False, 'message': '汽车ID不能为空'})

    try:
        # 编辑操作
        car_info = CarInfo.objects.get(id=car_id)
        car_info.car_name = car_name
        car_info.engine_displacement = engineType
        car_info.breaking100_seconds = breaking100_seconds
        car_info.release_year = releaseYear
        car_info.category = category
        car_info.color = carColor
        car_info.brand = brand
        car_info.transmission_type = transmission_type
        car_info.car_details = description
        car_info.seat = seat
        car_info.price = price

        # 如果上传了新图片，则更新图片
        if car_image:
            old_img_path = car_info.image.replace(request.scheme + "://" + request.get_host(), "")
            full_old_path = os.path.join(settings.MEDIA_ROOT, old_img_path.lstrip("/"))

            # 规范化路径（统一斜杠）
            full_old_path = os.path.normpath(full_old_path)
            if os.path.exists(full_old_path):
                os.remove(full_old_path)    # 删除旧图片

            # 构建文件保存路径和文件名,防止文件名重复，加上UUID
            name_extension = os.path.splitext(car_image.name)[1].lower()  # 获取原始扩展名并转换为小写

            # 检查文件扩展名是否合法
            allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif']
            if name_extension not in allowed_extensions:
                file_extension = '.jpg'  # .jpg作为默认
            else:
                file_extension = name_extension

            image_filename = f'25000{uuid4()}{file_extension}'

            base_dir_path = "static/admin/img/"
            # 构建完整的服务器文件系统路径来保存文件
            full_file_system_path = os.path.join(settings.MEDIA_ROOT, base_dir_path)

            # 确保目录存在，如果不存在则创建
            os.makedirs(full_file_system_path, exist_ok=True)

            # 完整的图片文件保存路径
            full_file_path = os.path.join(full_file_system_path, image_filename)
            # 保存文件
            with open(full_file_path, 'wb') as destination:  # with结束时自动关闭文件，打开后的文件对象
                for chunk in car_image.chunks():  # 把文件分块（chunk）读取
                    destination.write(chunk)  # 把当数据块写入硬盘上

            # 使用 request.scheme 和 request.get_host() 来动态获取当前站点的协议和域名
            image_path = f"{request.scheme}://{request.get_host()}/{base_dir_path}/{image_filename}"
            car_info.image = image_path

        car_info.created_at = datetime.datetime.now()
        car_info.save()
        return JsonResponse({
            'success': True,
            'message': '汽车信息编辑成功'
        })
    except Exception as e:
        # 捕获保存时的异常，提供更详细的错误信息
        logger.error(f"编辑汽车信息失败: {e}")
        return JsonResponse({
            'success': False,
            'message': f'编辑汽车信息失败: {str(e)}'
        })

#管理员添加/编辑颜色
def admin_update_color_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    color_id = request.POST.get("colorId","")
    color_name = request.POST.get("colorName","").strip()

    try:
        # 判断是添加还是编辑
        if not color_id:
            if CarColor.objects.filter(color=color_name).exists():
                return JsonResponse({"success": False, "message": "颜色已经存在"})

            CarColor.objects.create(
                color=color_name,
            )
            return JsonResponse({
                'success': True,
                'message': '颜色添加成功'
            })
        else:
            color = CarColor.objects.get(id=color_id)
            color.color = color_name
            color.save()
            return JsonResponse({
                'success': True,
                'message': '颜色更新成功'
            })
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})

#管理员删除颜色
def admin_delete_color_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    color_id = request.POST.get("colorId","")
    color = CarColor.objects.get(id=color_id)
    color.delete()
    return JsonResponse({
        'success': True,
        'message':'删除颜色成功'
    })

#管理员添加/编辑类型
def admin_update_category_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    category_id = request.POST.get("categoryId","")
    category_name = request.POST.get("categoryName","").strip()

    try:
        # 判断是添加还是编辑
        if not  category_id:
            if Category.objects.filter(category=category_name).exists():
                return JsonResponse({"success": False, "message": "类型已经存在"})

            Category.objects.create(
                category=category_name,
            )
            return JsonResponse({
                'success': True,
                'message': '新类型添加成功'
            })
        else:
            category= Category.objects.get(id=category_id)
            category.category = category_name
            category.save()
            return JsonResponse({
                'success': True,
                'message': '类型更新成功'
            })
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})

#管理员删除类型
def admin_delete_category_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    category_id = request.POST.get("categoryId","")
    category = Category.objects.get(id=category_id)
    category.delete()
    return JsonResponse({
        'success': True,
        'message':'删除类型成功'
    })

#管理员添加/编辑品牌
def admin_update_brand_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    brand_id = request.POST.get("brandId","")
    brand_name = request.POST.get("brandName","").strip()

    try:
        # 判断是添加还是编辑
        if not  brand_id:
            if Brand.objects.filter(brand=brand_name).exists():
                return JsonResponse({"success": False, "message": "类型已经存在"})

            Brand.objects.create(
               brand=brand_name,
            )
            return JsonResponse({
                'success': True,
                'message': '新品牌添加成功'
            })
        else:
            brand = Brand.objects.get(id=brand_id)
            brand.brand = brand_name
            brand.save()

            return JsonResponse({
                'success': True,
                'message': '品牌更新成功'
            })
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})

#管理员删除品牌
def admin_delete_brand_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    brand_id = request.POST.get("brandId","")
    brand = Brand.objects.get(id=brand_id)
    brand.delete()
    return JsonResponse({
        'success': True,
        'message':'删除品牌成功'
    })

#管理员订单详情
def admin_order_detail_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return HttpResponseRedirect("/vehicle/user/to_login/")
    if role != "admin":
        return HttpResponse("不是管理员用户")

    order_id = request.GET.get("order_id","").strip()

    if not order_id:
        return HttpResponse("参数错误：缺少或无效的订单 ID")

    order = Order.objects.get(id=order_id)
    user = User.objects.get(id=order.userid)
    order_items = OrderItem.objects.filter(order_id=order_id)
    order_date ={
        "order":order,
        "order_items":order_items,
        "user":user,
    }
    return render(request,"admin/page/order-detail.html",order_date)

#管理员设置订单为完成
def admin_set_complete_order_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    order_id = request.POST.get("order_id","")
    order = Order.objects.get(id=order_id)
    order.status = "completed"
    order.save()

    return JsonResponse({
        'success': True,
        'message':"商品订单已完成"
    })

#管理员进行订单退款
def admin_set_refund_order_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    order_id = request.POST.get("order_id", "").strip()

    if order_id != "":
        order = Order.objects.get(id=order_id)

        if order.status != 'paid':
            return JsonResponse({
                'success': False,
                'message': '只有已支付的订单可以申请退款'
            })

        #退款
        user = User.objects.get(id=order.userid)
        user.money+=order.total_price
        user.save()
        # 更新状态，已退款
        order.status = "refunded"
        order.save()
        return JsonResponse({
            'success': True,
            'message':"退款成功"
        })
    else:
        order_id = request.GET.get("order_id", "").strip()
        order = Order.objects.get(id=order_id)
        #退款
        user = User.objects.get(id=order.userid)
        user.money+=order.total_price
        user.save()
        # 更新状态，已退款
        order.status = "refunded"
        order.save()
        return HttpResponseRedirect("/vehicle/admin/index/?target=order-management")

#管理员设置订单为取消
def admin_set_cancel_order_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })

    order_id = request.POST.get("order_id","").strip()
    order = Order.objects.get(id=order_id)
    order.status = "cancelled"
    order.save()

    return JsonResponse({
        'success': True,
        'message':"商品订单已取消"
    })

#管理员删除订单
def admin_order_delete_views(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id:
        return JsonResponse({'success': False, 'message': '用户未登录，请重新登录'})
    if role != "admin":
        return JsonResponse({ "success": False, "message":"不是管理员用户" })
    # 删除订单表
    order_id = request.POST.get("order_id","").strip()
    order = Order.objects.get(id=order_id)
    order.delete()
    #删除订单附属表
    order_items = OrderItem.objects.filter(order_id=order_id)
    order_items.delete()
    return JsonResponse({
        'success': True,
        'message':'删除订单成功'
    })

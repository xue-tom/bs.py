from django.db import models
from django.utils import timezone # 创建时间

#用户表名
class User(models.Model):
    id = models.BigAutoField(primary_key=True)  # 对应bigint类型的主键
    uname = models.CharField(max_length=255, null=False)  # 用户名，非空，长度255
    email = models.CharField(max_length=255, null=False)  # 邮箱，非空，长度255
    password = models.CharField(max_length=255, null=False)  # 密码，非空，长度255
    gender = models.CharField(max_length=255, null=True, blank=True)  # 新增性别字段（可选）
    money = models.FloatField(null=True, blank=True)  # 新增余额字段（可选）
    role = models.IntegerField(default=0)  # 角色，默认0
    addtime = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    class Meta:
        db_table = 'user'  # 数据库用户表名

#汽车信息表
class CarInfo(models.Model):
    id = models.BigAutoField(primary_key=True)
    created_at = models.DateTimeField(null=True, blank=True)
    car_name = models.CharField(max_length=255, null=True, blank=True) #blank=True 表示在表单/模型验证时允许该字段留空，不强制填写
    category = models.CharField(max_length=255, null=True, blank=True)
    brand = models.CharField(max_length=255, null=True, blank=True)
    color = models.CharField(max_length=255, null=True, blank=True)
    image = models.CharField(max_length=255, null=True, blank=True)  # 图片路径或 URL
    seat = models.CharField(max_length=255, null=True, blank=True)
    transmission_type = models.CharField(max_length=255, null=True, blank=True)
    engine_displacement = models.CharField(max_length=255, null=True, blank=True)
    release_year = models.CharField(max_length=4, null=True, blank=True)
    car_details = models.TextField(null=True, blank=True)
    price = models.FloatField(null=True, blank=True)
    breaking100_seconds = models.FloatField(null=True, blank=True)
    class Meta:
        db_table = 'car_info'
        verbose_name = '汽车信息'   #模型在管理后台和其他“人类可读”界面中显示的单数名称
        verbose_name_plural = '汽车信息'  #显示的复数数名称

#车辆分类表
class Category(models.Model):
    id = models.BigAutoField(primary_key=True)
    addtime = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    category = models.CharField(max_length=255, null=True, blank=True)
    class Meta:
        db_table = 'category'  # 指定数据库表名
        verbose_name = '车辆分类'  # 单数形式显示名称
        verbose_name_plural = '车辆分类'  # 复数形式显示名称

#汽车品牌表
class Brand(models.Model):
    id = models.BigAutoField(primary_key=True)
    addtime = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    brand = models.CharField(max_length=255, null=True, blank=True)
    class Meta:
        db_table = 'brand'  # 指定数据库表名
        verbose_name = '汽车品牌'  # 单数形式显示名称
        verbose_name_plural = '汽车品牌'  # 复数形式显示名称

#汽车颜色表
class CarColor(models.Model):
    id = models.BigAutoField(primary_key=True)
    addtime = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    color = models.CharField(max_length=255, null=True, blank=True)
    class Meta:
        db_table = 'car_color'  # 指定数据库表名
        verbose_name = '汽车颜色'  # 单数形式显示名称
        verbose_name_plural = '汽车颜色'  # 复数形式显示名称

#用户收货地址表
class Address(models.Model):
    id = models.BigAutoField(primary_key=True)  # 主键，自增长bigint
    addtime = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    userid = models.BigIntegerField(verbose_name="用户ID")
    address = models.CharField(max_length=255, verbose_name="地址")
    name = models.CharField(max_length=255, verbose_name="收货人")
    phone = models.CharField(max_length=255, verbose_name="电话")
    isdefault = models.BooleanField(default=False, verbose_name="是否默认地址")  # 映射到数据库tinyint(0)
    class Meta:
        db_table = 'address'
        verbose_name = "用户收货地址"
        verbose_name_plural = "用户收货地址"

#购物车表
class MyCart(models.Model):
    id = models.BigAutoField(primary_key=True)
    addtime = models.DateTimeField(null=False)
    userid = models.BigIntegerField(null=False)
    goodid = models.BigIntegerField(null=False)
    goodname = models.CharField(max_length=255, null=True, blank=True)
    picture = models.CharField(max_length=255, null=True, blank=True)
    buynumber = models.IntegerField(null=False)
    price = models.FloatField(null=True, blank=True)
    class Meta:
        db_table = 'my_cart'  # 指定数据库表名
        verbose_name = '购物车'  # 单数形式显示名称
        verbose_name_plural = '购物车'  # 复数形式显示名称

#用户收藏表
class Favorite(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name='收藏记录ID')
    user_id = models.ForeignKey('User', on_delete=models.CASCADE, db_column='user_id', verbose_name='用户ID')  #db_column数据库里对应的列名
    car_id = models.ForeignKey('CarInfo', on_delete=models.CASCADE, db_column='car_id', verbose_name='车辆ID')
    create_time = models.DateTimeField(default=timezone.now, verbose_name='收藏时间')

    class Meta:
        db_table = 'favorite'
        verbose_name = '用户收藏表'
        verbose_name_plural = '用户收藏表'
        unique_together = (('user_id', 'car_id'),)
        indexes = [
            models.Index(fields=['car_id'], name='idx_favorite_car_id'),
        ]

#订单主表
class Order(models.Model):
    """订单主表模型，与数据库order表对应"""
    #定义状态选择字段
    ORDER_STATUS = (
        ('unpaid', '待支付'),
        ('paid', '已支付'),
        ('cancelled', '已取消'),
        ('refunded','已退款'),
        ('completed', '已完成')
    )

    id = models.BigAutoField(primary_key=True)
    order_no = models.CharField(max_length=50, unique=True, verbose_name="订单编号")
    userid = models.BigIntegerField(verbose_name="用户ID")
    address_id = models.BigIntegerField(verbose_name="地址ID")
    receiver_name = models.CharField(max_length=255, verbose_name="收货人姓名")
    receiver_phone = models.CharField(max_length=255, verbose_name="收货人电话")
    receiver_address = models.CharField(max_length=255, verbose_name="收货地址")
    total_price = models.FloatField(verbose_name="订单总金额")
    create_time = models.DateTimeField(default=timezone.now,verbose_name="创建时间")
    status = models.CharField(
        max_length=50,
        choices=ORDER_STATUS,
        default='unpaid',
        verbose_name="订单状态"
    )
    class Meta:
        db_table = 'order'  # 对应数据库表名
        verbose_name = '订单'
        verbose_name_plural = '订单'
        indexes = [
            models.Index(fields=['userid'], name='idx_userid'),
            models.Index(fields=['status'], name='idx_status'),
        ]

#订单项表
class OrderItem(models.Model):
    """订单项表模型，与数据库order_item表对应"""
    id = models.BigAutoField(primary_key=True)
    order_id = models.BigIntegerField(verbose_name="订单ID")
    car_id = models.BigIntegerField(verbose_name="车辆ID")
    car_name = models.CharField(max_length=255, verbose_name="车辆名称")
    car_image = models.CharField(max_length=255, verbose_name="车辆图片")
    price = models.FloatField(verbose_name="购买单价")
    buynumber = models.IntegerField(default=1, verbose_name="购买数量")
    total_price = models.FloatField(verbose_name="单项总价")

    class Meta:
        db_table = 'order_item'  # 对应数据库表名
        verbose_name = '订单项'
        verbose_name_plural = '订单项'
        indexes = [
            models.Index(fields=['order_id'], name='idx_order_id'),
            models.Index(fields=['car_id'], name='idx_orderitem_car_id'),
        ]

class ConsultMessage(models.Model):
    """咨询消息表"""
    id = models.BigAutoField(primary_key=True, verbose_name="主键ID")
    addtime = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    user = models.ForeignKey(
        'User',  # 关联到用户表
        related_name='consult_messages',  # 反向查询时 user.consult_messages.all()
        on_delete=models.SET_NULL,  # 用户删除时，不删除咨询记录，设为 NULL
        null=True,
        blank=True,
        db_column='user_id',
        verbose_name="用户"
    )
    admin = models.ForeignKey(
        'User',  # 关联到用户表
        related_name='admin_replies',  # 反向查询时 admin.admin_replies.all()
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='admin_id',
        verbose_name="管理员"
    )
    ask = models.TextField(null=True, blank=True, verbose_name="提问")
    reply = models.TextField(null=True, blank=True, verbose_name="回复")
    isreply = models.IntegerField(default=0, verbose_name="是否回复（0=未回复,1=已回复）")

    class Meta:
        db_table = 'consult_message'
        verbose_name = '咨询消息'
        verbose_name_plural = '咨询消息'
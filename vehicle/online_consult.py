import logging

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils import timezone

from .models import User

logger = logging.getLogger(__name__)

# 消息保存时间，默认2小时
CHAT_TTL_SECONDS = getattr(settings, "ONLINE_CONSULT_CHAT_TTL_SECONDS", 60 * 60 * 2)

# 每个用户最多保存最近100条消息
CHAT_MAX_MESSAGES = getattr(settings, "ONLINE_CONSULT_MAX_MESSAGES", 100)


def get_chat_key(user_id):
    """
    每个用户一个聊天缓存 key
    """
    return f"online_consult_chat_{user_id}"


def get_active_users_key():
    """
    保存正在咨询的用户ID列表
    """
    return "online_consult_active_users"


def save_message(user_id, sender, sender_name, content):
    """
    保存在线咨询消息到 Django 缓存中。
    本地测试时使用内存缓存；
    后期部署时可将 settings.py 中 CACHES 替换为 Redis 配置。
    """
    chat_key = get_chat_key(user_id)

    # 取出当前用户已有聊天记录
    messages = cache.get(chat_key, [])

    message = {
        "user_id": int(user_id),
        "sender": sender,  # user 或 admin
        "sender_name": sender_name,
        "content": content,
        "time": timezone.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    # 添加新消息
    messages.append(message)

    # 只保留最近 CHAT_MAX_MESSAGES 条
    messages = messages[-CHAT_MAX_MESSAGES:]

    # 保存聊天记录，设置过期时间
    cache.set(chat_key, messages, timeout=CHAT_TTL_SECONDS)

    # 保存活跃咨询用户
    active_users = cache.get(get_active_users_key(), [])
    user_id_int = int(user_id)

    if user_id_int not in active_users:
        active_users.append(user_id_int)

    cache.set(get_active_users_key(), active_users, timeout=CHAT_TTL_SECONDS)

    return message


def get_messages(user_id):
    """
    获取某个用户的聊天记录
    """
    return cache.get(get_chat_key(user_id), [])


# ==========================
# 用户端页面与接口
# ==========================

def user_online_consult_page_views(request):
    """
    用户在线咨询页面
    """
    user_id = request.session.get("user_id")

    if not user_id:
        return HttpResponseRedirect("/vehicle/user/to_login/")

    return render(request, "user/page/online-consult.html")


def user_send_online_message_views(request):
    """
    用户发送在线咨询消息
    """
    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "请使用POST方法"
        })

    user_id = request.session.get("user_id")
    username = request.session.get("username", "用户")

    if not user_id:
        return JsonResponse({
            "success": False,
            "message": "请先登录"
        })

    content = request.POST.get("content", "").strip()

    if not content:
        return JsonResponse({
            "success": False,
            "message": "消息内容不能为空"
        })

    if len(content) > 500:
        return JsonResponse({
            "success": False,
            "message": "消息内容不能超过500字"
        })

    message = save_message(
        user_id=user_id,
        sender="user",
        sender_name=username,
        content=content
    )

    return JsonResponse({
        "success": True,
        "message": "发送成功",
        "data": message
    })


def user_get_online_messages_views(request):
    """
    用户获取自己的在线咨询记录
    """
    user_id = request.session.get("user_id")

    if not user_id:
        return JsonResponse({
            "success": False,
            "message": "请先登录"
        })

    messages = get_messages(user_id)

    return JsonResponse({
        "success": True,
        "messages": messages
    })


# ==========================
# 管理员端页面与接口
# ==========================

def admin_online_consult_page_views(request):
    """
    管理员在线咨询管理页面
    """
    role = request.session.get("role")

    if role != "admin":
        return HttpResponseRedirect("/vehicle/admin/login/")

    return render(request, "admin/page/online-consult.html")


def admin_get_online_users_views(request):
    """
    管理员获取当前正在咨询的用户列表
    """
    role = request.session.get("role")

    if role != "admin":
        return JsonResponse({
            "success": False,
            "message": "无权限访问"
        })

    active_users = cache.get(get_active_users_key(), [])
    users = []

    for user_id in active_users:
        messages = get_messages(user_id)

        # 如果消息已经过期或为空，就不显示该用户
        if not messages:
            continue

        try:
            user = User.objects.get(id=user_id)
            users.append({
                "user_id": user.id,
                "username": user.uname,
                "last_message": messages[-1]["content"] if messages else ""
            })
        except User.DoesNotExist:
            continue

    return JsonResponse({
        "success": True,
        "users": users
    })


def admin_get_user_online_messages_views(request):
    """
    管理员获取某个用户的聊天记录
    """
    role = request.session.get("role")

    if role != "admin":
        return JsonResponse({
            "success": False,
            "message": "无权限访问"
        })

    user_id = request.GET.get("user_id", "").strip()

    if not user_id:
        return JsonResponse({
            "success": False,
            "message": "缺少用户ID"
        })

    messages = get_messages(user_id)

    return JsonResponse({
        "success": True,
        "messages": messages
    })


def admin_send_online_message_views(request):
    """
    管理员回复用户消息
    """
    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "请使用POST方法"
        })

    role = request.session.get("role")

    if role != "admin":
        return JsonResponse({
            "success": False,
            "message": "无权限访问"
        })

    user_id = request.POST.get("user_id", "").strip()
    content = request.POST.get("content", "").strip()

    if not user_id or not content:
        return JsonResponse({
            "success": False,
            "message": "用户ID和回复内容不能为空"
        })

    if len(content) > 500:
        return JsonResponse({
            "success": False,
            "message": "消息内容不能超过500字"
        })

    message = save_message(
        user_id=user_id,
        sender="admin",
        sender_name="管理员",
        content=content
    )

    return JsonResponse({
        "success": True,
        "message": "回复成功",
        "data": message
    })


def admin_clear_user_online_messages_views(request):
    """
    管理员清空某个用户的在线咨询记录
    """
    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "请使用POST方法"
        })

    role = request.session.get("role")

    if role != "admin":
        return JsonResponse({
            "success": False,
            "message": "无权限访问"
        })

    user_id = request.POST.get("user_id", "").strip()

    if not user_id:
        return JsonResponse({
            "success": False,
            "message": "缺少用户ID"
        })

    # 删除该用户聊天缓存
    cache.delete(get_chat_key(user_id))

    # 从活跃用户列表中移除
    active_users = cache.get(get_active_users_key(), [])

    try:
        user_id_int = int(user_id)
        if user_id_int in active_users:
            active_users.remove(user_id_int)
    except ValueError:
        pass

    cache.set(get_active_users_key(), active_users, timeout=CHAT_TTL_SECONDS)

    return JsonResponse({
        "success": True,
        "message": "该用户在线咨询记录已清除"
    })
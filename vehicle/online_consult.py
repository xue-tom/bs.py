import json
import logging

from django.conf import settings
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils import timezone
from django_redis import get_redis_connection

from .models import User

logger = logging.getLogger(__name__)

CHAT_TTL_SECONDS = getattr(settings, "ONLINE_CONSULT_CHAT_TTL_SECONDS", 60 * 60 * 2)
CHAT_MAX_MESSAGES = getattr(settings, "ONLINE_CONSULT_MAX_MESSAGES", 100)


def _chat_key(user_id):
    return f"online_consult:chat:{user_id}"


def _active_users_key():
    return "online_consult:active_users"


def _get_redis_connection():
    return get_redis_connection("default")


def _save_message(user_id, sender, sender_name, content):
    """Save one online consult message into Redis with TTL.

    The message is temporary. Redis automatically clears it after
    CHAT_TTL_SECONDS if no new message refreshes the key.
    """
    redis_conn = _get_redis_connection()
    chat_key = _chat_key(user_id)
    active_users_key = _active_users_key()

    message = {
        "user_id": int(user_id),
        "sender": sender,
        "sender_name": sender_name or sender,
        "content": content,
        "time": timezone.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    redis_conn.rpush(chat_key, json.dumps(message, ensure_ascii=False))
    redis_conn.ltrim(chat_key, -CHAT_MAX_MESSAGES, -1)
    redis_conn.expire(chat_key, CHAT_TTL_SECONDS)

    redis_conn.sadd(active_users_key, int(user_id))
    redis_conn.expire(active_users_key, CHAT_TTL_SECONDS)

    return message


def _get_messages(user_id):
    redis_conn = _get_redis_connection()
    raw_messages = redis_conn.lrange(_chat_key(user_id), 0, -1)

    messages = []
    for item in raw_messages:
        if isinstance(item, bytes):
            item = item.decode("utf-8")
        messages.append(json.loads(item))
    return messages


def _json_redis_error(exc):
    logger.exception("Redis online consult error: %s", exc)
    return JsonResponse({
        "success": False,
        "message": "在线咨询服务暂时不可用，请确认Redis已经启动"
    })


def user_online_consult_page_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponseRedirect("/vehicle/user/to_login/")
    return render(request, "user/page/online-consult.html")


def user_send_online_message_views(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "请使用POST方法"})

    user_id = request.session.get("user_id")
    username = request.session.get("username", "用户")
    if not user_id:
        return JsonResponse({"success": False, "message": "请先登录"})

    content = request.POST.get("content", "").strip()
    if not content:
        return JsonResponse({"success": False, "message": "消息内容不能为空"})
    if len(content) > 500:
        return JsonResponse({"success": False, "message": "消息内容不能超过500字"})

    try:
        message = _save_message(user_id, "user", username, content)
    except Exception as exc:
        return _json_redis_error(exc)

    return JsonResponse({"success": True, "message": "发送成功", "data": message})


def user_get_online_messages_views(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({"success": False, "message": "请先登录"})

    try:
        messages = _get_messages(user_id)
    except Exception as exc:
        return _json_redis_error(exc)

    return JsonResponse({"success": True, "messages": messages})


def admin_online_consult_page_views(request):
    if request.session.get("role") != "admin":
        return HttpResponseRedirect("/vehicle/admin/login/")
    return render(request, "admin/page/online-consult.html")


def admin_get_online_users_views(request):
    if request.session.get("role") != "admin":
        return JsonResponse({"success": False, "message": "无权限访问"})

    try:
        redis_conn = _get_redis_connection()
        raw_user_ids = redis_conn.smembers(_active_users_key())
        users = []

        for raw_id in raw_user_ids:
            user_id = raw_id.decode("utf-8") if isinstance(raw_id, bytes) else str(raw_id)

            # The active user set may contain expired users. Filter them here.
            if not redis_conn.exists(_chat_key(user_id)):
                continue

            try:
                user = User.objects.get(id=user_id)
                messages = _get_messages(user_id)
                last_message = messages[-1]["content"] if messages else ""
                users.append({
                    "user_id": user.id,
                    "username": user.uname,
                    "last_message": last_message,
                })
            except User.DoesNotExist:
                continue
    except Exception as exc:
        return _json_redis_error(exc)

    return JsonResponse({"success": True, "users": users})


def admin_get_user_online_messages_views(request):
    if request.session.get("role") != "admin":
        return JsonResponse({"success": False, "message": "无权限访问"})

    user_id = request.GET.get("user_id", "").strip()
    if not user_id:
        return JsonResponse({"success": False, "message": "缺少用户ID"})

    try:
        messages = _get_messages(user_id)
    except Exception as exc:
        return _json_redis_error(exc)

    return JsonResponse({"success": True, "messages": messages})


def admin_send_online_message_views(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "请使用POST方法"})
    if request.session.get("role") != "admin":
        return JsonResponse({"success": False, "message": "无权限访问"})

    user_id = request.POST.get("user_id", "").strip()
    content = request.POST.get("content", "").strip()

    if not user_id or not content:
        return JsonResponse({"success": False, "message": "用户ID和回复内容不能为空"})
    if len(content) > 500:
        return JsonResponse({"success": False, "message": "消息内容不能超过500字"})

    try:
        message = _save_message(user_id, "admin", "管理员", content)
    except Exception as exc:
        return _json_redis_error(exc)

    return JsonResponse({"success": True, "message": "回复成功", "data": message})


def admin_clear_user_online_messages_views(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "请使用POST方法"})
    if request.session.get("role") != "admin":
        return JsonResponse({"success": False, "message": "无权限访问"})

    user_id = request.POST.get("user_id", "").strip()
    if not user_id:
        return JsonResponse({"success": False, "message": "缺少用户ID"})

    try:
        redis_conn = _get_redis_connection()
        redis_conn.delete(_chat_key(user_id))
        redis_conn.srem(_active_users_key(), user_id)
    except Exception as exc:
        return _json_redis_error(exc)

    return JsonResponse({"success": True, "message": "该用户在线咨询记录已清除"})

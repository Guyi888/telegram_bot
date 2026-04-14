# -*- coding: utf-8 -*-
import requests
import threading
import sqlite3 as _sqlite3
import json as _json
from config import TELEGRAM_TOKEN, SUPER_ADMIN_ID
from telegram_api import send_message, get_chat_member
from database import get_group, save_group, update_group, is_admin, add_admin, remove_admin, update_group_stats, save_user, get_user
from handlers.admin import handle_admin
from plugins.checkin import do_checkin, get_checkin_rank, get_my_points
from plugins.stats import get_stats_rank
from plugins.weather_query import query_weather
from plugins.exchange import get_exchange_rates
from plugins.news import get_all_news

BASE_URL = "https://api.telegram.org/bot" + TELEGRAM_TOKEN
_STATE_DB = "/www/wwwroot/telegrambot/bot.db"

def _get_state(user_id):
    try:
        conn = _sqlite3.connect(_STATE_DB, timeout=10)
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS user_states (user_id TEXT PRIMARY KEY, state TEXT)")
        c.execute("SELECT state FROM user_states WHERE user_id=?", (str(user_id),))
        row = c.fetchone()
        conn.close()
        return _json.loads(row[0]) if row else None
    except:
        return None

def _set_state(user_id, state):
    try:
        conn = _sqlite3.connect(_STATE_DB, timeout=10)
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS user_states (user_id TEXT PRIMARY KEY, state TEXT)")
        c.execute("INSERT OR REPLACE INTO user_states (user_id, state) VALUES (?,?)", (str(user_id), _json.dumps(state)))
        conn.commit()
        conn.close()
    except:
        pass

def _del_state(user_id):
    try:
        conn = _sqlite3.connect(_STATE_DB, timeout=10)
        c = conn.cursor()
        c.execute("DELETE FROM user_states WHERE user_id=?", (str(user_id),))
        conn.commit()
        conn.close()
    except:
        pass

user_states = {}

KEYWORDS = {
    "签到": "/checkin",
    "每日签到": "/checkin",
    "积分": "/mypoints",
    "我的积分": "/mypoints",
    "排行": "/rank",
    "排行榜": "/rank",
    "汇率": "/exchange",
    "今日汇率": "/exchange",
    "新闻": "/news",
    "今日新闻": "/news",
    "天气": "/weather_prompt",
    "菜单": "/start",
    "帮助": "/start",
    "会员": "/member",
    "开始": "/start",
}

MAIN_KEYBOARD = {
    "keyboard": [
        [{"text": "✅ 签到"}, {"text": "💎 我的积分"}, {"text": "🏆 排行榜"}],
        [{"text": "💱 汇率"}, {"text": "📰 新闻"}, {"text": "🌤 天气"}],
        [{"text": "👑 会员"}, {"text": "⚙️ 群组设置"}, {"text": "🔧 管理后台"}],
    ],
    "resize_keyboard": True,
    "persistent": True
}

KEYWORDS_KEYBOARD = {
    "✅ 签到": "/checkin",
    "💎 我的积分": "/mypoints",
    "🏆 排行榜": "/rank",
    "💱 汇率": "/exchange",
    "📰 新闻": "/news",
    "🌤 天气": "/weather_prompt",
    "👑 会员": "/member",
    "⚙️ 群组设置": "/settings",
    "🔧 管理后台": "/admin",
}

def async_run(func, *args):
    t = threading.Thread(target=func, args=args)
    t.daemon = True
    t.start()

def handle_settings(chat_id, user_id, chat_type):
    if chat_type == "private":
        if not is_admin(user_id) and str(user_id) != SUPER_ADMIN_ID:
            send_message(chat_id, "❌ 你没有管理员权限")
            return
        handle_admin(chat_id, user_id)
        return
    member = get_chat_member(chat_id, user_id)
    if member.get("status") not in ["administrator", "creator"]:
        send_message(chat_id, "❌ 只有群管理员可以设置")
        return
    group = get_group(chat_id)
    if not group:
        save_group(chat_id)
        group = get_group(chat_id)
    reply_markup = {"inline_keyboard": [
        [{"text": "🌤 天气设置", "callback_data": "set_weather_" + str(chat_id)}],
        [{"text": "💱 汇率推送：" + ("已开启" if group[8] else "已关闭") + " | ⏰ " + str(group[9]), "callback_data": "menu_exchange_" + str(chat_id)}],
        [{"text": "📰 新闻推送：" + ("已开启" if group[10] else "已关闭") + " | ⏰ " + str(group[11]), "callback_data": "menu_news_" + str(chat_id)}],
        [{"text": "📢 广告设置", "callback_data": "set_ad_" + str(chat_id)}],
        [{"text": "📊 查看活跃排行", "callback_data": "show_stats_" + str(chat_id)}],
    ]}
    send_message(chat_id,
        "⚙️ <b>群组设置</b>\n"
        "━━━━━━━━━━━━━━\n"
        "🌤 天气推送：" + ("已开启" if group[3] else "已关闭") + " (" + str(group[2]) + ")\n"
        "💱 汇率推送：" + ("已开启" if group[8] else "已关闭") + " (" + str(group[9]) + ")\n"
        "📰 新闻推送：" + ("已开启" if group[10] else "已关闭") + " (" + str(group[11]) + ")\n"
        "━━━━━━━━━━━━━━",
        reply_markup
    )

def send_exchange(chat_id):
    sent = requests.post(BASE_URL + "/sendMessage", json={"chat_id": chat_id, "text": "⏳ 正在获取汇率..."}).json()
    msg_id = sent.get("result", {}).get("message_id")
    def fetch():
        result = get_exchange_rates()
        send_message(chat_id, result)
        if msg_id:
            requests.post(BASE_URL + "/deleteMessage", json={"chat_id": chat_id, "message_id": msg_id})
    async_run(fetch)

def send_news(chat_id):
    sent = requests.post(BASE_URL + "/sendMessage", json={"chat_id": chat_id, "text": "⏳ 正在获取新闻..."}).json()
    msg_id = sent.get("result", {}).get("message_id")
    def fetch():
        result, error = get_all_news()
        send_message(chat_id, error if error else result)
        if msg_id:
            requests.post(BASE_URL + "/deleteMessage", json={"chat_id": chat_id, "message_id": msg_id})
    async_run(fetch)

def handle_message(msg):
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"]["type"]
    user_id = msg["from"]["id"]
    username = msg["from"].get("username", "")
    full_name = (msg["from"].get("first_name", "") + " " + msg["from"].get("last_name", "")).strip()
    text = msg.get("text", "")

    if "new_chat_members" in msg:
        for member in msg["new_chat_members"]:
            if member.get("is_bot"):
                save_group(chat_id)
                send_message(chat_id, "✅ 我已加入！请将我设为管理员后使用 /settings 配置。")
        return

    if chat_type in ["group", "supergroup"] and text:
        async_run(update_group_stats, chat_id, user_id, username, full_name)

    if text:
        async_run(save_user, user_id, username, full_name)

    if text in KEYWORDS_KEYBOARD:
        text = KEYWORDS_KEYBOARD[text]
    if text in KEYWORDS:
        text = KEYWORDS[text]

    if text.startswith("/start"):
        send_message(chat_id,
            "👋 <b>你好 " + (full_name or "朋友") + "！</b>\n\n"
            "我是全能助手机器人！\n"
            "请使用下方按钮操作 👇",
            MAIN_KEYBOARD
        )
        return

    if text.startswith("/settings"):
        async_run(handle_settings, chat_id, user_id, chat_type)
        return

    if text.startswith("/admin"):
        async_run(handle_admin, chat_id, user_id)
        return

    if text.startswith("/checkin"):
        send_message(chat_id, "⏳ 签到中...")
        def do_checkin_async():
            points, result_msg = do_checkin(user_id, username, full_name)
            send_message(chat_id, result_msg)
        async_run(do_checkin_async)
        return

    if text.startswith("/rank"):
        send_message(chat_id, "⏳ 获取排行榜...")
        def rank_async():
            send_message(chat_id, get_checkin_rank())
        async_run(rank_async)
        return

    if text.startswith("/mypoints"):
        send_message(chat_id, "⏳ 查询中...")
        def points_async():
            send_message(chat_id, get_my_points(user_id))
        async_run(points_async)
        return

    if text.startswith("/stats"):
        if chat_type in ["group", "supergroup"]:
            send_message(chat_id, "⏳ 统计中...")
            def stats_async():
                send_message(chat_id, get_stats_rank(chat_id))
            async_run(stats_async)
        else:
            send_message(chat_id, "❌ 此命令只能在群组中使用")
        return

    if text.startswith("/weather_prompt"):
        _set_state(user_id, {"field": "weather_query", "chat_id": chat_id})
        send_message(chat_id, "🌤 请发送城市名称\n支持英文：Kuala Lumpur\n支持中文：吉隆坡、北京、新加坡")
        return

    if text.startswith("/weather"):
        parts = text.split(" ", 1)
        if len(parts) < 2:
            _set_state(user_id, {"field": "weather_query", "chat_id": chat_id})
            send_message(chat_id, "🌤 请发送城市名称")
            return
        city = parts[1].strip()
        send_message(chat_id, "⏳ 查询天气中...")
        def weather_async():
            send_message(chat_id, query_weather(city))
        async_run(weather_async)
        return

    if text.startswith("/exchange"):
        send_exchange(chat_id)
        return

    if text.startswith("/news"):
        send_news(chat_id)
        return

    if text.startswith("/member"):
        send_message(chat_id, "⏳ 加载中...")
        def member_async():
            from plugins.member import get_member_menu
            text_msg, reply_markup = get_member_menu(user_id)
            send_message(chat_id, text_msg, reply_markup)
        async_run(member_async)
        return

    state = _get_state(user_id)
    if state:
        field = state["field"]
        target_chat = state["chat_id"]

        if field == "weather_query":
            _del_state(user_id)
            send_message(chat_id, "⏳ 查询天气中...")
            def weather_query_async():
                send_message(chat_id, query_weather(text))
            async_run(weather_query_async)
            return

        if field == "exchange_time":
            update_group(target_chat, "exchange_time", text)
            send_message(chat_id, "✅ 汇率推送时间已设置为：" + text)
            _del_state(user_id)
            return

        if field == "news_time":
            update_group(target_chat, "news_time", text)
            send_message(chat_id, "✅ 新闻推送时间已设置为：" + text)
            _del_state(user_id)
            return

        if field == "activation_code":
            from plugins.activation import use_code
            from plugins.member import activate_member
            success, result = use_code(text, user_id)
            if success:
                days = result
                expire, icon, title = activate_member(user_id, days)
                send_message(chat_id,
                    "🎉 <b>激活成功！</b>\n"
                    "━━━━━━━━━━━━━━\n"
                    + icon + " 获得：<b>" + title + "</b>\n"
                    "有效期：" + str(days) + " 天\n"
                    "到期时间：" + expire + "\n"
                    "━━━━━━━━━━━━━━\n"
                    "尽情享受会员特权 🎊"
                )
            else:
                send_message(chat_id, "❌ 激活失败：" + result)
            _del_state(user_id)
            return

        if field == "admin_activate_id":
            _set_state(user_id, {"field": "admin_activate_days", "chat_id": target_chat, "target_id": text})
            send_message(chat_id, "请发送激活天数\n（1/7/30/90/365/36500=永久）：")
            return

        if field == "admin_activate_days":
            from plugins.member import activate_member
            target_id = state.get("target_id", "")
            try:
                days = int(text)
                expire, icon, title = activate_member(target_id, days)
                send_message(chat_id, "✅ 已激活用户 " + target_id + "\n身份：" + icon + " " + title + "\n到期：" + expire)
                send_message(int(target_id),
                    "🎉 <b>管理员已为你开通会员！</b>\n"
                    "━━━━━━━━━━━━━━\n"
                    + icon + " 获得：<b>" + title + "</b>\n"
                    "到期时间：" + expire + "\n"
                    "━━━━━━━━━━━━━━\n"
                    "感谢支持，尽情享受会员特权 🎊"
                )
            except Exception as e:
                send_message(chat_id, "❌ 激活失败：" + str(e))
            _del_state(user_id)
            return

        if field == "add_admin":
            add_admin(text)
            send_message(chat_id, "✅ 已添加管理员：" + text)
        elif field == "rm_admin":
            remove_admin(text)
            send_message(chat_id, "✅ 已删除管理员：" + text)
        elif field == "btn":
            parts = text.split(" ", 1)
            if len(parts) == 2:
                update_group(target_chat, "ad_button_text", parts[0])
                update_group(target_chat, "ad_button_url", parts[1])
                send_message(chat_id, "✅ 广告按钮已设置")
            else:
                send_message(chat_id, "❌ 格式错误，请用空格分隔文字和链接")
        else:
            value = "" if text == "/clear" else text
            update_group(target_chat, field, value)
            send_message(chat_id, "✅ 已更新")
        _del_state(user_id)

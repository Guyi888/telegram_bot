# -*- coding: utf-8 -*-
import requests
import threading
from telegram_api import answer_callback, edit_message, send_message
from database import get_group, update_group
from handlers.admin import handle_admin_callback
from config import TELEGRAM_TOKEN

BASE_URL = "https://api.telegram.org/bot" + TELEGRAM_TOKEN

def get_user_states():
    from handlers.commands import user_states
    return user_states

def show_main_settings(chat_id, message_id, group):
    reply_markup = {"inline_keyboard": [
        [{"text": "🌤 天气设置", "callback_data": "set_weather_" + str(group[0])}],
        [{"text": "💱 汇率推送：" + ("✅" if group[8] else "❌") + " | ⏰ " + str(group[9]), "callback_data": "menu_exchange_" + str(group[0])}],
        [{"text": "📰 新闻推送：" + ("✅" if group[10] else "❌") + " | ⏰ " + str(group[11]), "callback_data": "menu_news_" + str(group[0])}],
        [{"text": "📢 广告设置", "callback_data": "set_ad_" + str(group[0])}],
        [{"text": "📊 查看活跃排行", "callback_data": "show_stats_" + str(group[0])}],
    ]}
    edit_message(chat_id, message_id,
        "⚙️ <b>群组设置</b>\n"
        "━━━━━━━━━━━━━━\n"
        "🌤 天气推送：" + ("已开启" if group[3] else "已关闭") + " (" + str(group[2]) + ")\n"
        "💱 汇率推送：" + ("已开启" if group[8] else "已关闭") + " (" + str(group[9]) + ")\n"
        "📰 新闻推送：" + ("已开启" if group[10] else "已关闭") + " (" + str(group[11]) + ")\n"
        "━━━━━━━━━━━━━━"
    )

def handle_callback(cq):
    cq_id = cq["id"]
    cq_data = cq["data"]
    chat_id = cq["message"]["chat"]["id"]
    message_id = cq["message"]["message_id"]
    user_id = cq["from"]["id"]
    username = cq["from"].get("username", "")
    full_name = (cq["from"].get("first_name", "") + " " + cq["from"].get("last_name", "")).strip()
    chat_type = cq["message"]["chat"]["type"]

    answer_callback(cq_id)
    user_states = get_user_states()

    if cq_data.startswith("admin_") or cq_data.startswith("gencode_"):
        handle_admin_callback(cq_data, chat_id, message_id, user_id, user_states)
        return

    if cq_data == "member_back":
        from plugins.member import get_member_menu
        text, reply_markup = get_member_menu(user_id)
        send_message(chat_id, text, reply_markup)
        return

    if cq_data == "member_points":
        from plugins.member import get_plans_keyboard
        send_message(chat_id, "💎 积分兑换套餐，选择你想要的：", get_plans_keyboard("points"))
        return

    if cq_data == "member_usdt":
        from plugins.member import get_plans_keyboard
        send_message(chat_id, "🪙 USDT购买套餐，选择你想要的：", get_plans_keyboard("usdt"))
        return

    if cq_data == "member_stars":
        from plugins.member import get_plans_keyboard
        send_message(chat_id, "⭐ Stars购买套餐，选择你想要的：", get_plans_keyboard("stars"))
        return

    if cq_data == "member_code":
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "activation_code", "chat_id": chat_id})
        send_message(chat_id, "🎟 请发送激活码：")
        return

    if cq_data.startswith("plan_points_"):
        plan_key = cq_data.split("_")[2]
        from plugins.member import redeem_points, PLANS
        plan = PLANS.get(plan_key)
        success, result, icon, title = redeem_points(user_id, plan_key)
        if success:
            send_message(chat_id,
                "🎉 兑换成功！\n"
                "━━━━━━━━━━━━━━\n"
                + icon + " 获得：" + title + "\n"
                "套餐：" + plan["name"] + "\n"
                "到期时间：" + result + "\n"
                "━━━━━━━━━━━━━━\n"
                "感谢你的支持！尽情享受会员特权 🎊"
            )
        else:
            send_message(chat_id, "❌ 兑换失败：" + result)
        return

    if cq_data.startswith("plan_usdt_"):
        plan_key = cq_data.split("_")[2]
        from plugins.member import PLANS, USDT_WALLET, USDT_NETWORK
        plan = PLANS.get(plan_key)
        caption = (
            "🪙 USDT支付详情\n"
            "━━━━━━━━━━━━━━\n"
            "套餐：" + plan["name"] + "\n"
            "金额：" + plan["usdt"] + " USDT\n"
            "网络：" + USDT_NETWORK + "\n"
            "━━━━━━━━━━━━━━\n"
            "收款地址（点击复制）：\n"
            "<code>" + USDT_WALLET + "</code>\n"
            "━━━━━━━━━━━━━━\n"
            "⚠️ 请认准上方官方地址，谨防诈骗！\n"
            "付款后请截图发给管理员确认\n"
            "💡 即将支持自动到账，敬请期待！"
        )
        try:
            with open("/www/wwwroot/telegrambot/usdt_address.jpg", "rb") as f:
                requests.post(
                    BASE_URL + "/sendPhoto",
                    data={"chat_id": chat_id, "caption": caption, "parse_mode": "HTML"},
                    files={"photo": f}
                )
        except Exception as e:
            send_message(chat_id, caption)
        return

    if cq_data.startswith("plan_stars_"):
        plan_key = cq_data.split("_")[2]
        from plugins.member import PLANS
        plan = PLANS.get(plan_key)
        send_message(chat_id,
            "⭐ Telegram Stars支付\n"
            "━━━━━━━━━━━━━━\n"
            "套餐：" + plan["name"] + "\n"
            "金额：" + str(plan["stars"]) + " Stars\n"
            "━━━━━━━━━━━━━━\n"
            "Stars支付即将上线，敬请期待！"
        )
        return

    if cq_data.startswith("back_settings_"):
        target = cq_data.split("_")[2]
        group = get_group(target)
        show_main_settings(chat_id, message_id, group)
        return

    if cq_data.startswith("set_weather_"):
        target = cq_data.split("_")[2]
        group = get_group(target)
        reply_markup = {"inline_keyboard": [
            [{"text": "🏙 设置城市", "callback_data": "set_city_" + target}],
            [{"text": "⏰ 设置推送时间", "callback_data": "set_time_" + target}],
            [{"text": "🔴 关闭天气推送" if group[3] else "🟢 开启天气推送", "callback_data": "toggle_" + target}],
            [{"text": "🔙 返回", "callback_data": "back_settings_" + target}],
        ]}
        send_message(chat_id, "🌤 天气推送设置\n请选择操作：", reply_markup)
        return

    if cq_data.startswith("menu_exchange_"):
        target = cq_data.split("_")[2]
        group = get_group(target)
        reply_markup = {"inline_keyboard": [
            [{"text": "🔴 关闭" if group[8] else "🟢 开启", "callback_data": "toggle_exchange_" + target}],
            [{"text": "⏰ 设置推送时间", "callback_data": "set_exchange_time_" + target}],
            [{"text": "🔙 返回", "callback_data": "back_settings_" + target}],
        ]}
        send_message(chat_id,
            "💱 汇率推送设置\n"
            "━━━━━━━━━━━━━━\n"
            "状态：" + ("已开启" if group[8] else "已关闭") + "\n"
            "推送时间：" + str(group[9]) + "\n"
            "━━━━━━━━━━━━━━",
            reply_markup
        )
        return

    if cq_data.startswith("menu_news_"):
        target = cq_data.split("_")[2]
        group = get_group(target)
        reply_markup = {"inline_keyboard": [
            [{"text": "🔴 关闭" if group[10] else "🟢 开启", "callback_data": "toggle_news_" + target}],
            [{"text": "⏰ 设置推送时间", "callback_data": "set_news_time_" + target}],
            [{"text": "🔙 返回", "callback_data": "back_settings_" + target}],
        ]}
        send_message(chat_id,
            "📰 新闻推送设置\n"
            "━━━━━━━━━━━━━━\n"
            "状态：" + ("已开启" if group[10] else "已关闭") + "\n"
            "推送时间：" + str(group[11]) + "\n"
            "━━━━━━━━━━━━━━",
            reply_markup
        )
        return

    if cq_data.startswith("set_exchange_time_"):
        target = cq_data.split("_")[3]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "exchange_time", "chat_id": target})
        send_message(user_id, "请私聊发送汇率推送时间（格式：HH:MM，如：08:00）：")
        send_message(chat_id, "✅ 请私聊机器人发送时间！")
        return

    if cq_data.startswith("set_news_time_"):
        target = cq_data.split("_")[3]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "news_time", "chat_id": target})
        send_message(user_id, "请私聊发送新闻推送时间（格式：HH:MM，如：08:30）：")
        send_message(chat_id, "✅ 请私聊机器人发送时间！")
        return

    if cq_data.startswith("set_ad_"):
        target = cq_data.split("_")[2]
        reply_markup = {"inline_keyboard": [
            [{"text": "📝 设置广告文字", "callback_data": "set_adtext_" + target}],
            [{"text": "🖼 设置广告图片URL", "callback_data": "set_adimg_" + target}],
            [{"text": "🔘 设置广告按钮", "callback_data": "set_adbtn_" + target}],
            [{"text": "🔙 返回", "callback_data": "back_settings_" + target}],
        ]}
        send_message(chat_id, "📢 广告设置", reply_markup)
        return

    if cq_data.startswith("toggle_exchange_"):
        target = cq_data.split("_")[2]
        group = get_group(target)
        new_val = 0 if group[8] else 1
        update_group(target, "exchange_enabled", new_val)
        edit_message(chat_id, message_id, "💱 汇率推送已" + ("开启" if new_val else "关闭"))
        return

    if cq_data.startswith("toggle_news_"):
        target = cq_data.split("_")[2]
        group = get_group(target)
        new_val = 0 if group[10] else 1
        update_group(target, "news_enabled", new_val)
        edit_message(chat_id, message_id, "📰 新闻推送已" + ("开启" if new_val else "关闭"))
        return

    if cq_data.startswith("show_stats_"):
        target = cq_data.split("_")[2]
        from plugins.stats import get_stats_rank
        edit_message(chat_id, message_id, get_stats_rank(target))
        return

    if cq_data.startswith("toggle_"):
        target = cq_data.split("_")[1]
        group = get_group(target)
        new_val = 0 if group[3] else 1
        update_group(target, "enabled", new_val)
        edit_message(chat_id, message_id, "🌤 天气推送已" + ("开启" if new_val else "关闭"))

    elif cq_data.startswith("set_city_"):
        target = cq_data.split("_")[2]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "city", "chat_id": target})
        edit_message(chat_id, message_id, "✅ 请私聊机器人发送城市名称！")
        send_message(user_id, "请私聊发送城市名称（中文或英文）\n例如：吉隆坡 或 Kuala Lumpur")

    elif cq_data.startswith("set_time_"):
        target = cq_data.split("_")[2]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "send_time", "chat_id": target})
        edit_message(chat_id, message_id, "✅ 请私聊机器人发送推送时间！")
        send_message(user_id, "请私聊发送天气推送时间（格式：HH:MM，如：07:30）：")

    elif cq_data.startswith("set_adtext_"):
        target = cq_data.split("_")[2]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "ad_text", "chat_id": target})
        edit_message(chat_id, message_id, "✅ 请私聊机器人发送广告内容！")
        send_message(user_id, "请私聊发送广告文字（发送 /clear 清除）：")

    elif cq_data.startswith("set_adimg_"):
        target = cq_data.split("_")[2]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "ad_image_url", "chat_id": target})
        edit_message(chat_id, message_id, "✅ 请私聊机器人发送图片URL！")
        send_message(user_id, "请私聊发送广告图片URL（发送 /clear 清除）：")

    elif cq_data.startswith("set_adbtn_"):
        target = cq_data.split("_")[2]
        from handlers.commands import _set_state
        _set_state(user_id, {"field": "btn", "chat_id": target})
        edit_message(chat_id, message_id, "✅ 请私聊机器人发送按钮信息！")
        send_message(user_id, "请私聊发送按钮文字和链接，空格分隔\n例如：立即查看 https://example.com")

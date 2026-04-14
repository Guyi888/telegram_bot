from telegram_api import send_message, edit_message
from database import get_all_groups, get_all_admins, add_admin, remove_admin, is_admin
from config import SUPER_ADMIN_ID

def handle_admin(chat_id, user_id):
    if str(user_id) != SUPER_ADMIN_ID and not is_admin(user_id):
        send_message(chat_id, "❌ 无权限")
        return

    reply_markup = {"inline_keyboard": [
        [{"text": "👥 查看所有群组", "callback_data": "admin_groups"}],
        [{"text": "➕ 添加管理员", "callback_data": "admin_addadmin"},
         {"text": "➖ 删除管理员", "callback_data": "admin_rmadmin"}],
        [{"text": "📋 管理员列表", "callback_data": "admin_listadmin"}],
        [{"text": "🎟 生成激活码", "callback_data": "admin_gencode"}],
        [{"text": "👑 手动激活会员", "callback_data": "admin_activate"}],
        [{"text": "📊 查看激活码", "callback_data": "admin_listcodes"}],
    ]}
    send_message(chat_id, "🔧 <b>管理员后台</b>", reply_markup)

def handle_admin_callback(cq_data, chat_id, message_id, user_id, user_states):
    if str(user_id) != SUPER_ADMIN_ID and not is_admin(user_id):
        return

    from handlers.commands import _set_state

    if cq_data == "admin_groups":
        groups = get_all_groups()
        if groups:
            msg = "📋 <b>已注册群组：</b>\n" + "\n".join(["• " + str(g[0]) + " | " + str(g[1]) + " | " + str(g[2]) for g in groups])
        else:
            msg = "暂无群组"
        edit_message(chat_id, message_id, msg)

    elif cq_data == "admin_addadmin":
        _set_state(user_id, {"field": "add_admin", "chat_id": chat_id})
        edit_message(chat_id, message_id, "请发送要添加的管理员 Telegram ID：")

    elif cq_data == "admin_rmadmin":
        _set_state(user_id, {"field": "rm_admin", "chat_id": chat_id})
        edit_message(chat_id, message_id, "请发送要删除的管理员 Telegram ID：")

    elif cq_data == "admin_listadmin":
        admins = get_all_admins()
        if admins:
            msg = "👥 <b>管理员列表：</b>\n" + "\n".join(["• " + str(a) for a in admins])
        else:
            msg = "暂无管理员"
        edit_message(chat_id, message_id, msg)

    elif cq_data == "admin_gencode":
        reply_markup = {"inline_keyboard": [
            [{"text": "1天", "callback_data": "gencode_1"},
             {"text": "7天", "callback_data": "gencode_7"}],
            [{"text": "30天", "callback_data": "gencode_30"},
             {"text": "90天", "callback_data": "gencode_90"}],
            [{"text": "365天", "callback_data": "gencode_365"},
             {"text": "永久", "callback_data": "gencode_36500"}],
        ]}
        send_message(chat_id, "🎟 选择激活码有效期：", reply_markup)

    elif cq_data.startswith("gencode_"):
        days = int(cq_data.split("_")[1])
        from plugins.activation import generate_code
        codes = generate_code(days, count=1)
        send_message(chat_id,
            "🎟 <b>激活码生成成功</b>\n"
            "━━━━━━━━━━━━━━\n"
            "有效期：" + str(days) + " 天\n"
            "激活码：\n<code>" + codes[0] + "</code>\n"
            "━━━━━━━━━━━━━━\n"
            "发给用户使用 /member 激活"
        )

    elif cq_data == "admin_activate":
        _set_state(user_id, {"field": "admin_activate_id", "chat_id": chat_id})
        edit_message(chat_id, message_id, "请发送要激活的用户 Telegram ID：")

    elif cq_data == "admin_listcodes":
        from plugins.activation import get_unused_codes
        codes = get_unused_codes()
        if codes:
            msg = "🎟 <b>未使用激活码：</b>\n" + "\n".join(["<code>" + c[0] + "</code> | " + str(c[1]) + "天" for c in codes[:20]])
        else:
            msg = "暂无未使用激活码"
        send_message(chat_id, msg)

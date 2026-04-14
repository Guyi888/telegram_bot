import datetime
from database import get_user, save_user, update_user, add_points

PLANS = {
    "1": {"name": "1天体验", "days": 1, "points": 20, "usdt": "0.5", "stars": 15},
    "7": {"name": "7天新星", "days": 7, "points": 100, "usdt": "1.5", "stars": 50},
    "30": {"name": "30天钻石", "days": 30, "points": 300, "usdt": "3", "stars": 100},
    "90": {"name": "90天至尊", "days": 90, "points": 800, "usdt": "8", "stars": 250},
    "365": {"name": "365天王者", "days": 365, "points": 2500, "usdt": "20", "stars": 800},
    "0": {"name": "永久传奇", "days": 36500, "points": 5000, "usdt": "50", "stars": 1500},
}

USDT_WALLET = "TTGuCY3FideKAACAdo4fvyQbL8AAAAAAAA"
USDT_NETWORK = "TRC20"
USDT_AUTO_CONFIRM = False

def get_member_title(days):
    if days >= 36500:
        return "🏆✨", "传奇永久会员"
    elif days >= 365:
        return "👑", "王者会员"
    elif days >= 90:
        return "🔥", "至尊会员"
    elif days >= 30:
        return "💎", "钻石会员"
    else:
        return "🌟", "新星会员"

def get_member_badge(user_id):
    user = get_user(user_id)
    if not user or not user[7]:
        return "", ""
    expire = user[8]
    if expire == "永久":
        return "🏆✨", "传奇永久会员"
    try:
        expire_date = datetime.datetime.strptime(expire, "%Y-%m-%d")
        remaining = (expire_date - datetime.datetime.now()).days
        if remaining <= 0:
            return "", ""
        if remaining >= 365:
            return "👑", "王者会员"
        elif remaining >= 90:
            return "🔥", "至尊会员"
        elif remaining >= 30:
            return "💎", "钻石会员"
        else:
            return "🌟", "新星会员"
    except:
        return "", ""

def get_member_status(user_id):
    user = get_user(user_id)
    if not user or not user[7]:
        return False, "", 0
    expire = user[8]
    if expire == "永久":
        return True, "永久", 36500
    try:
        expire_date = datetime.datetime.strptime(expire, "%Y-%m-%d")
        remaining = (expire_date - datetime.datetime.now()).days
        if remaining > 0:
            return True, expire, remaining
        else:
            update_user(user_id, "is_member", 0)
            return False, "", 0
    except:
        return False, "", 0

def activate_member(user_id, days):
    is_member, expire, remaining = get_member_status(user_id)
    if days >= 36500:
        new_expire = "永久"
    else:
        if is_member and expire != "永久":
            base = datetime.datetime.strptime(expire, "%Y-%m-%d")
        else:
            base = datetime.datetime.now()
        new_expire = (base + datetime.timedelta(days=days)).strftime("%Y-%m-%d")
    update_user(user_id, "is_member", 1)
    update_user(user_id, "member_expire", new_expire)
    icon, title = get_member_title(days)
    update_user(user_id, "member_type", title)
    return new_expire, icon, title

def redeem_points(user_id, plan_key):
    plan = PLANS.get(plan_key)
    if not plan:
        return False, "无效套餐", None, None
    user = get_user(user_id)
    if not user:
        return False, "用户不存在", None, None
    if user[3] < plan["points"]:
        shortage = plan["points"] - user[3]
        return False, "积分不足！还差 " + str(shortage) + " 积分\n当前积分：" + str(user[3]), None, None
    add_points(user_id, -plan["points"])
    expire, icon, title = activate_member(user_id, plan["days"])
    return True, expire, icon, title

def get_member_menu(user_id):
    is_member, expire, remaining = get_member_status(user_id)
    user = get_user(user_id)
    points = user[3] if user else 0
    icon, title = get_member_badge(user_id)

    if is_member:
        status = icon + " <b>" + title + "</b>"
        if expire == "永久":
            expire_text = "永久有效 ♾️"
        else:
            expire_text = "到期：" + expire + "（剩余" + str(remaining) + "天）"
    else:
        status = "❌ 普通用户"
        expire_text = "开通会员享受专属特权！"

    text = (
        "👑 <b>会员中心</b>\n"
        "━━━━━━━━━━━━━━\n"
        "状态：" + status + "\n"
        + expire_text + "\n"
        "💎 我的积分：<b>" + str(points) + "</b>\n"
        "━━━━━━━━━━━━━━\n"
        "🌟 <b>会员专属特权：</b>\n"
        "✅ 签到积分双倍\n"
        "✅ 专属荣耀称号标识\n"
        "✅ 天气7天详细预报\n"
        "✅ 汇率/新闻无限查询\n"
        "✅ 更多功能持续更新\n"
        "━━━━━━━━━━━━━━\n"
        "选择开通方式："
    )

    reply_markup = {"inline_keyboard": [
        [{"text": "💎 积分兑换", "callback_data": "member_points"},
         {"text": "🪙 USDT购买", "callback_data": "member_usdt"}],
        [{"text": "⭐ Telegram Stars", "callback_data": "member_stars"}],
        [{"text": "🎟 激活码兑换", "callback_data": "member_code"}],
    ]}
    return text, reply_markup

def get_plans_keyboard(pay_type):
    keyboard = []
    row = []
    for key, plan in PLANS.items():
        if pay_type == "points":
            label = plan["name"] + " | " + str(plan["points"]) + "积分"
        elif pay_type == "usdt":
            label = plan["name"] + " | " + plan["usdt"] + " USDT"
        else:
            label = plan["name"] + " | " + str(plan["stars"]) + " ⭐"
        row.append({"text": label, "callback_data": "plan_" + pay_type + "_" + key})
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([{"text": "🔙 返回", "callback_data": "member_back"}])
    return {"inline_keyboard": keyboard}

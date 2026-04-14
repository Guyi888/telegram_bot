import datetime
from database import get_user, save_user, update_user, add_points, get_top_users_by_points

BASE_POINTS = 10
MEMBER_POINTS = 20
STREAK_BONUS = 5
MAX_STREAK_BONUS = 50

def do_checkin(user_id, username="", full_name=""):
    save_user(user_id, username, full_name)
    user = get_user(user_id)

    today = datetime.date.today().strftime("%Y-%m-%d")
    last_checkin = user[5] if user else ""
    streak = user[6] if user else 0
    is_member = user[7] if user else 0

    if last_checkin == today:
        return None, "⚠️ <b>今天已经签到过了！</b>\n\n明天再来吧 😊"

    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    if last_checkin == yesterday:
        streak += 1
    else:
        streak = 1

    base = MEMBER_POINTS if is_member else BASE_POINTS
    streak_bonus = min((streak - 1) * STREAK_BONUS, MAX_STREAK_BONUS)
    points_earned = base + streak_bonus

    update_user(user_id, "last_checkin", today)
    update_user(user_id, "streak", streak)
    update_user(user_id, "total_checkin", (user[4] if user else 0) + 1)
    add_points(user_id, points_earned)

    user = get_user(user_id)
    total_points = user[3] if user else points_earned

    if streak >= 30:
        streak_icon = "🏆"
    elif streak >= 14:
        streak_icon = "🔥"
    elif streak >= 7:
        streak_icon = "⚡"
    else:
        streak_icon = "✅"

    from plugins.member import get_member_badge
    badge_icon, badge_title = get_member_badge(user_id)

    if is_member:
        header = badge_icon + " <b>" + badge_title + "专属签到</b> " + badge_icon
        double_tip = "\n🎁 会员双倍积分！"
    else:
        header = "✅ <b>签到成功！</b>"
        double_tip = ""

    msg = (
        header + "\n"
        "━━━━━━━━━━━━━━\n"
        + (badge_icon + " [" + badge_title + "] " if is_member else "👤 ") +
        (full_name or username or str(user_id)) + "\n"
        "💰 获得积分：<b>+" + str(points_earned) + "</b>" +
        double_tip +
        ("\n🎯 连签奖励：+" + str(streak_bonus) if streak_bonus > 0 else "") + "\n"
        + streak_icon + " 连签天数：<b>" + str(streak) + " 天</b>\n"
        "💎 累计积分：<b>" + str(total_points) + "</b>\n"
        "━━━━━━━━━━━━━━\n"
        "📅 每日签到获积分，积分可兑换会员！"
    )
    return points_earned, msg

def get_checkin_rank(limit=10):
    users = get_top_users_by_points(limit)
    if not users:
        return "暂无签到记录"

    from plugins.member import get_member_badge
    medals = ["🥇", "🥈", "🥉"]
    lines = ["🏆 <b>积分排行榜</b>\n━━━━━━━━━━━━━━"]
    for i, (user_id, full_name, username, points) in enumerate(users):
        rank = medals[i] if i < 3 else "  " + str(i + 1) + "."
        name = full_name or username or ("用户" + str(user_id)[:6])
        badge_icon, badge_title = get_member_badge(user_id)
        if badge_icon:
            name = badge_icon + " " + name
        lines.append(rank + " " + name + " — <b>" + str(points) + "</b> 分")
    lines.append("━━━━━━━━━━━━━━")
    lines.append("💡 每日签到积累积分，兑换专属会员！")
    return "\n".join(lines)

def get_my_points(user_id):
    user = get_user(user_id)
    if not user:
        return "你还没有签到记录！\n发送 /checkin 开始签到"

    from plugins.member import get_member_badge, get_member_status
    badge_icon, badge_title = get_member_badge(user_id)
    is_member, expire, remaining = get_member_status(user_id)

    if is_member:
        member_text = badge_icon + " <b>" + badge_title + "</b>"
        if expire == "永久":
            expire_text = "（永久有效 ♾️）"
        else:
            expire_text = "（到期：" + expire + "，剩余" + str(remaining) + "天）"
    else:
        member_text = "普通用户"
        expire_text = ""

    return (
        "💎 <b>我的资料</b>\n"
        "━━━━━━━━━━━━━━\n"
        "👤 " + (user[2] or user[1] or str(user_id)) + "\n"
        "👑 身份：" + member_text + expire_text + "\n"
        "💰 累计积分：<b>" + str(user[3]) + "</b>\n"
        "📅 累计签到：<b>" + str(user[4]) + "</b> 天\n"
        "🔥 连签天数：<b>" + str(user[6]) + "</b> 天\n"
        "━━━━━━━━━━━━━━\n"
        "📊 /rank 查看排行榜\n"
        "👑 /member 会员中心"
    )

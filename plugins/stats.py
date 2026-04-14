from database import get_top_active_users, reset_group_stats

def get_stats_rank(chat_id, limit=10):
    users = get_top_active_users(chat_id, limit)
    if not users:
        return "本群暂无活跃记录"

    medals = ["🥇", "🥈", "🥉"]
    lines = ["📊 <b>本群活跃排行榜</b>\n━━━━━━━━━━━━━━"]
    for i, (user_id, full_name, username, count) in enumerate(users):
        rank = medals[i] if i < 3 else "  " + str(i + 1) + "."
        name = full_name or username or ("用户" + str(user_id)[:6])
        lines.append(rank + " " + name + " — <b>" + str(count) + "</b> 条消息")
    lines.append("━━━━━━━━━━━━━━")
    lines.append("多发言多上榜！")
    return "\n".join(lines)

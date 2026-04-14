import requests
import datetime

NEWS_SOURCES = [
    {
        "name": "马来西亚中文新闻",
        "emoji": "🇲🇾",
        "url": "https://news.google.com/rss/search?q=马来西亚&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    },
    {
        "name": "马来西亚财经",
        "emoji": "💰",
        "url": "https://news.google.com/rss/search?q=马来西亚经济&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    },
    {
        "name": "Free Malaysia Today",
        "emoji": "📰",
        "url": "https://www.freemalaysiatoday.com/feed/",
    }
]

def parse_rss(url, limit=4):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, timeout=10, headers=headers)
        content = r.text
        items = []
        parts = content.split("<item>")
        for part in parts[1:limit+1]:
            title = ""
            link = ""
            if "<title>" in part:
                t = part.split("<title>")[1].split("</title>")[0]
                title = t.replace("<![CDATA[", "").replace("]]>", "").strip()
            if "<link>" in part:
                try:
                    l = part.split("<link>")[1].split("</link>")[0]
                    link = l.strip()
                except:
                    pass
            if title:
                items.append((title, link))
        return items
    except Exception as e:
        return []

def get_all_news(limit=4):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    msg_parts = []
    for source in NEWS_SOURCES:
        items = parse_rss(source["url"], limit)
        if items:
            lines = [source["emoji"] + " <b>" + source["name"] + "</b>"]
            for i, (title, link) in enumerate(items):
                if link:
                    lines.append(str(i+1) + ". <a href='" + link + "'>" + title[:80] + "</a>")
                else:
                    lines.append(str(i+1) + ". " + title[:80])
            msg_parts.append("\n".join(lines))

    if not msg_parts:
        return None, "暂时无法获取新闻，请稍后再试"

    msg = (
        "📢 <b>今日新闻摘要</b>\n"
        "🕐 " + now + "\n"
        "━━━━━━━━━━━━━━\n\n" +
        "\n\n".join(msg_parts) +
        "\n\n━━━━━━━━━━━━━━\n"
        "💡 点击标题查看全文"
    )
    return msg, None

import requests
from config import WEATHER_API_KEY

CITY_MAP = {
    "吉隆坡": "Kuala Lumpur",
    "槟城": "Penang",
    "新山": "Johor Bahru",
    "亚庇": "Kota Kinabalu",
    "古晋": "Kuching",
    "怡保": "Ipoh",
    "马六甲": "Melaka",
    "哥打巴鲁": "Kota Bharu",
    "芙蓉": "Seremban",
    "八打灵": "Petaling Jaya",
    "莎阿南": "Shah Alam",
    "蒲种": "Puchong",
    "万挠": "Rawang",
    "新加坡": "Singapore",
    "北京": "Beijing",
    "上海": "Shanghai",
    "广州": "Guangzhou",
    "深圳": "Shenzhen",
    "香港": "Hong Kong",
    "曼谷": "Bangkok",
    "雅加达": "Jakarta",
    "东京": "Tokyo",
    "首尔": "Seoul",
    "台北": "Taipei",
    "澳门": "Macao",
    "成都": "Chengdu",
    "重庆": "Chongqing",
    "西安": "Xian",
    "武汉": "Wuhan",
    "杭州": "Hangzhou",
    "南京": "Nanjing",
    "天津": "Tianjin",
}

def query_weather(city):
    city = CITY_MAP.get(city, city)
    try:
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": WEATHER_API_KEY, "units": "metric", "lang": "zh_cn"}
        data = requests.get(url, params=params, timeout=10).json()

        if data.get("cod") != 200:
            return (
                "找不到城市：" + city + "\n"
                "━━━━━━━━━━━━━━\n"
                "支持的中文城市：\n"
                "马来西亚：吉隆坡、槟城、新山、亚庇\n"
                "中国：北京、上海、广州、深圳\n"
                "其他：新加坡、香港、曼谷、东京\n"
                "或直接输入英文城市名"
            )

        return (
            "🌤 <b>天气查询结果</b>\n"
            "━━━━━━━━━━━━━━\n"
            "📍 城市：" + data["name"] + "\n"
            "🌡 温度：" + str(data["main"]["temp"]) + "°C（体感 " + str(data["main"]["feels_like"]) + "°C）\n"
            "🔺 最高：" + str(data["main"]["temp_max"]) + "°C  🔻 最低：" + str(data["main"]["temp_min"]) + "°C\n"
            "💧 湿度：" + str(data["main"]["humidity"]) + "%\n"
            "🌬 风速：" + str(data["wind"]["speed"]) + " m/s\n"
            "☁️ 天气：" + data["weather"][0]["description"] + "\n"
            "👁 能见度：" + str(data.get("visibility", 0) // 1000) + " km\n"
            "━━━━━━━━━━━━━━"
        )
    except Exception as e:
        return "查询失败：" + str(e)

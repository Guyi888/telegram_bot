import requests
from config import WEATHER_API_KEY
from telegram_api import send_message, send_photo

def get_weather(city):
    try:
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": WEATHER_API_KEY, "units": "metric", "lang": "zh_cn"}
        data = requests.get(url, params=params, timeout=10).json()
        return (
            "🌤 <b>每日天气播报</b>\n"
            "━━━━━━━━━━━━━━\n"
            "📍 城市：" + data["name"] + "\n"
            "🌡 温度：" + str(data["main"]["temp"]) + "°C（体感 " + str(data["main"]["feels_like"]) + "°C）\n"
            "💧 湿度：" + str(data["main"]["humidity"]) + "%\n"
            "🌬 风速：" + str(data["wind"]["speed"]) + " m/s\n"
            "☁️ 天气：" + data["weather"][0]["description"] + "\n"
            "━━━━━━━━━━━━━━"
        )
    except Exception as e:
        return "获取天气失败：" + str(e)

def send_weather_to_group(chat_id, city, ad_text, ad_image_url, ad_button_text, ad_button_url):
    weather_msg = get_weather(city)
    reply_markup = None
    if ad_button_text and ad_button_url:
        reply_markup = {"inline_keyboard": [[{"text": ad_button_text, "url": ad_button_url}]]}
    try:
        if ad_image_url:
            caption = weather_msg + ("\n\n📢 " + ad_text if ad_text else "")
            send_photo(chat_id, ad_image_url, caption, reply_markup)
        else:
            msg = weather_msg + ("\n\n📢 " + ad_text if ad_text else "")
            send_message(chat_id, msg, reply_markup)
    except Exception as e:
        print("send_weather_to_group error: " + str(e))

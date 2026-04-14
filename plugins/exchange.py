import requests
import datetime

EXCHANGE_API = "https://api.exchangerate-api.com/v4/latest/MYR"
BACKUP_API = "https://open.er-api.com/v6/latest/MYR"

def get_exchange_rates():
    try:
        r = requests.get(EXCHANGE_API, timeout=10)
        data = r.json()
        rates = data.get("rates", {})
    except Exception:
        try:
            r = requests.get(BACKUP_API, timeout=10)
            data = r.json()
            rates = data.get("rates", {})
        except Exception as e:
            return "获取汇率失败：" + str(e)

    try:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        usd = round(1 / rates["USD"], 4) if "USD" in rates else "N/A"
        cny = round(1 / rates["CNY"], 4) if "CNY" in rates else "N/A"
        sgd = round(1 / rates["SGD"], 4) if "SGD" in rates else "N/A"
        thb = round(1 / rates["THB"], 4) if "THB" in rates else "N/A"
        idr = round(1 / rates["IDR"], 2) if "IDR" in rates else "N/A"
        jpy = round(1 / rates["JPY"], 4) if "JPY" in rates else "N/A"

        return (
            "💱 <b>今日汇率播报</b>\n"
            "🕐 " + now + "\n"
            "━━━━━━━━━━━━━━\n"
            "基准货币：🇲🇾 <b>马币 MYR</b>\n\n"
            "🇺🇸 美元 USD：<b>" + str(usd) + "</b>\n"
            "🇨🇳 人民币 CNY：<b>" + str(cny) + "</b>\n"
            "🇸🇬 新币 SGD：<b>" + str(sgd) + "</b>\n"
            "🇹🇭 泰铢 THB：<b>" + str(thb) + "</b>\n"
            "🇮🇩 印尼盾 IDR：<b>" + str(idr) + "</b>\n"
            "🇯🇵 日元 JPY：<b>" + str(jpy) + "</b>\n"
            "━━━━━━━━━━━━━━\n"
            "💡 数据仅供参考，实际汇率以银行为准"
        )
    except Exception as e:
        return "汇率解析失败：" + str(e)

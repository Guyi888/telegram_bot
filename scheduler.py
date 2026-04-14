import schedule
import time
import datetime
import fcntl

from database import get_all_groups, get_group, get_groups_with_exchange, get_groups_with_news
from weather import send_weather_to_group
from telegram_api import send_message
from plugins.exchange import get_exchange_rates
from plugins.news import get_all_news

last_run = {}

def check_and_send():
    now = datetime.datetime.now().strftime("%H:%M")

    if last_run.get("time") == now:
        return
    last_run["time"] = now

    groups = get_all_groups()
    for chat_id, city, send_time, enabled in groups:
        if send_time == now:
            group = get_group(chat_id)
            send_weather_to_group(chat_id, group[1], group[4], group[5], group[6], group[7])

    exchange_groups = get_groups_with_exchange()
    for chat_id, exchange_time in exchange_groups:
        if exchange_time == now:
            send_message(chat_id, get_exchange_rates())

    news_groups = get_groups_with_news()
    for chat_id, news_time in news_groups:
        if news_time == now:
            result, error = get_all_news()
            send_message(chat_id, error if error else result)

def run_scheduler():
    lock_file = open('/tmp/telegrambot_scheduler.lock', 'w')
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except IOError:
        print("Scheduler already running")
        return
    schedule.every(30).seconds.do(check_and_send)
    while True:
        schedule.run_pending()
        time.sleep(30)

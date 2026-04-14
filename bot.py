import threading
import requests
import time
import os
from flask import Flask, request as freq
from database import init_db, add_admin
from config import SUPER_ADMIN_ID, TELEGRAM_TOKEN
from scheduler import run_scheduler
from handlers.commands import handle_message
from handlers.callbacks import handle_callback

BASE_URL = "https://api.telegram.org/bot" + TELEGRAM_TOKEN
WEBHOOK_URL = "https://154.222.27.78:8443/webhook"
SSL_CERT = "/www/wwwroot/telegrambot/ssl/cert.pem"
SSL_KEY = "/www/wwwroot/telegrambot/ssl/private.key"

app = Flask(__name__)

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = freq.json
        def process():
            try:
                if "message" in data:
                    handle_message(data["message"])
                elif "callback_query" in data:
                    handle_callback(data["callback_query"])
            except Exception as e:
                print("error: " + str(e))
        t = threading.Thread(target=process)
        t.daemon = True
        t.start()
    except Exception as e:
        print("webhook error: " + str(e))
    return "ok"

def set_webhook():
    time.sleep(3)
    try:
        with open(SSL_CERT, "rb") as f:
            cert_data = f.read()
        r = requests.post(
            BASE_URL + "/setWebhook",
            data={"url": WEBHOOK_URL},
            files={"certificate": ("cert.pem", cert_data)},
            timeout=15
        )
        print("Webhook: " + str(r.json()))
    except Exception as e:
        print("Webhook error: " + str(e))

init_db()
add_admin(SUPER_ADMIN_ID)

t1 = threading.Thread(target=run_scheduler)
t1.daemon = True
t1.start()

if not os.environ.get("GUNICORN_CHILD"):
    t2 = threading.Thread(target=set_webhook)
    t2.daemon = True
    t2.start()

os.environ["GUNICORN_CHILD"] = "1"
print("Bot started")

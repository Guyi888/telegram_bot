import requests
import json
import time

from config import TELEGRAM_TOKEN

BASE_URL = "https://api.telegram.org/bot" + TELEGRAM_TOKEN

_admin_cache = {}
_admin_cache_time = {}

def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    data = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(BASE_URL + "/sendMessage", json=data, timeout=10)
    except Exception as e:
        print("send_message error: " + str(e))

def send_photo(chat_id, photo, caption, reply_markup=None):
    data = {"chat_id": chat_id, "photo": photo, "caption": caption, "parse_mode": "HTML"}
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(BASE_URL + "/sendPhoto", json=data, timeout=10)
    except Exception as e:
        print("send_photo error: " + str(e))

def edit_message(chat_id, message_id, text):
    try:
        requests.post(BASE_URL + "/editMessageText", json={
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
            "parse_mode": "HTML"
        }, timeout=10)
    except Exception as e:
        print("edit_message error: " + str(e))

def answer_callback(callback_query_id):
    try:
        requests.post(BASE_URL + "/answerCallbackQuery",
            json={"callback_query_id": callback_query_id}, timeout=10)
    except Exception as e:
        print("answer_callback error: " + str(e))

def get_chat_member(chat_id, user_id):
    cache_key = str(chat_id) + "_" + str(user_id)
    now = time.time()
    if cache_key in _admin_cache and now - _admin_cache_time.get(cache_key, 0) < 300:
        return _admin_cache[cache_key]
    try:
        r = requests.post(BASE_URL + "/getChatMember",
            json={"chat_id": chat_id, "user_id": user_id}, timeout=10)
        result = r.json().get("result", {})
        _admin_cache[cache_key] = result
        _admin_cache_time[cache_key] = now
        return result
    except Exception as e:
        print("get_chat_member error: " + str(e))
        return {}

import sqlite3
import random
import string
import datetime

DB_PATH = "/www/wwwroot/telegrambot/bot.db"

def generate_code(days, count=1):
    conn = sqlite3.connect(DB_PATH, timeout=30)
    c = conn.cursor()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    codes = []
    for _ in range(count):
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=12))
        c.execute("INSERT INTO activation_codes (code, days, created_at) VALUES (?,?,?)",
                  (code, days, now))
        codes.append(code)
    conn.commit()
    conn.close()
    return codes

def use_code(code, user_id):
    conn = sqlite3.connect(DB_PATH, timeout=30)
    c = conn.cursor()
    c.execute("SELECT * FROM activation_codes WHERE code=?", (code.upper(),))
    row = c.fetchone()
    if not row:
        conn.close()
        return False, "激活码不存在"
    if row[2]:
        conn.close()
        return False, "激活码已被使用"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("UPDATE activation_codes SET is_used=1, used_by=?, used_at=? WHERE code=?",
              (str(user_id), now, code.upper()))
    conn.commit()
    conn.close()
    return True, row[1]

def get_unused_codes():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    c = conn.cursor()
    c.execute("SELECT code, days, created_at FROM activation_codes WHERE is_used=0")
    rows = c.fetchall()
    conn.close()
    return rows

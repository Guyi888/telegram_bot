import sqlite3

DB_PATH = "/www/wwwroot/telegrambot/bot.db"

def init_db():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS groups (
        chat_id TEXT PRIMARY KEY,
        city TEXT DEFAULT 'Kuala Lumpur',
        send_time TEXT DEFAULT '07:30',
        enabled INTEGER DEFAULT 1,
        ad_text TEXT DEFAULT '',
        ad_image_url TEXT DEFAULT '',
        ad_button_text TEXT DEFAULT '',
        ad_button_url TEXT DEFAULT '',
        exchange_enabled INTEGER DEFAULT 0,
        exchange_time TEXT DEFAULT '08:00',
        news_enabled INTEGER DEFAULT 0,
        news_time TEXT DEFAULT '08:30',
        checkin_enabled INTEGER DEFAULT 1,
        stats_enabled INTEGER DEFAULT 1
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS admins (
        user_id TEXT PRIMARY KEY
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id TEXT PRIMARY KEY,
        username TEXT DEFAULT '',
        full_name TEXT DEFAULT '',
        points INTEGER DEFAULT 0,
        total_checkin INTEGER DEFAULT 0,
        last_checkin TEXT DEFAULT '',
        streak INTEGER DEFAULT 0,
        is_member INTEGER DEFAULT 0,
        member_expire TEXT DEFAULT '',
        member_type TEXT DEFAULT ''
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS group_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id TEXT,
        user_id TEXT,
        username TEXT DEFAULT '',
        full_name TEXT DEFAULT '',
        message_count INTEGER DEFAULT 0,
        last_active TEXT DEFAULT '',
        UNIQUE(chat_id, user_id)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS ads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id TEXT,
        ad_text TEXT DEFAULT '',
        ad_image_url TEXT DEFAULT '',
        ad_button_text TEXT DEFAULT '',
        ad_button_url TEXT DEFAULT '',
        click_count INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        created_at TEXT DEFAULT ''
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        amount TEXT,
        currency TEXT,
        payment_type TEXT,
        status TEXT DEFAULT 'pending',
        tx_hash TEXT DEFAULT '',
        member_days INTEGER DEFAULT 30,
        created_at TEXT DEFAULT '',
        confirmed_at TEXT DEFAULT ''
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS activation_codes (
        code TEXT PRIMARY KEY,
        days INTEGER,
        is_used INTEGER DEFAULT 0,
        used_by TEXT DEFAULT '',
        used_at TEXT DEFAULT '',
        created_at TEXT DEFAULT ''
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS user_states (
        user_id TEXT PRIMARY KEY,
        state TEXT
    )''')

    conn.commit()
    conn.close()

def get_group(chat_id):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT * FROM groups WHERE chat_id=?", (str(chat_id),))
    row = c.fetchone()
    conn.close()
    return row

def save_group(chat_id, city="Kuala Lumpur", send_time="07:30"):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO groups (chat_id, city, send_time) VALUES (?,?,?)",
              (str(chat_id), city, send_time))
    conn.commit()
    conn.close()

def update_group(chat_id, field, value):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("UPDATE groups SET " + field + "=? WHERE chat_id=?", (value, str(chat_id)))
    conn.commit()
    conn.close()

def get_all_groups():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT chat_id, city, send_time, enabled FROM groups WHERE enabled=1")
    rows = c.fetchall()
    conn.close()
    return rows

def get_groups_with_exchange():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT chat_id, exchange_time FROM groups WHERE exchange_enabled=1")
    rows = c.fetchall()
    conn.close()
    return rows

def get_groups_with_news():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT chat_id, news_time FROM groups WHERE news_enabled=1")
    rows = c.fetchall()
    conn.close()
    return rows

def is_admin(user_id):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT * FROM admins WHERE user_id=?", (str(user_id),))
    row = c.fetchone()
    conn.close()
    return row is not None

def add_admin(user_id):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (str(user_id),))
    conn.commit()
    conn.close()

def remove_admin(user_id):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("DELETE FROM admins WHERE user_id=?", (str(user_id),))
    conn.commit()
    conn.close()

def get_all_admins():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT user_id FROM admins")
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]

def get_user(user_id):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id=?", (str(user_id),))
    row = c.fetchone()
    conn.close()
    return row

def save_user(user_id, username="", full_name=""):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (user_id, username, full_name) VALUES (?,?,?)",
              (str(user_id), username, full_name))
    conn.commit()
    conn.close()

def update_user(user_id, field, value):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("UPDATE users SET " + field + "=? WHERE user_id=?", (value, str(user_id)))
    conn.commit()
    conn.close()

def add_points(user_id, points):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("UPDATE users SET points=points+? WHERE user_id=?", (points, str(user_id)))
    conn.commit()
    conn.close()

def get_top_users_by_points(limit=10):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT user_id, full_name, username, points FROM users ORDER BY points DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return rows

def update_group_stats(chat_id, user_id, username="", full_name=""):
    import datetime
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT id FROM group_stats WHERE chat_id=? AND user_id=?",
              (str(chat_id), str(user_id)))
    row = c.fetchone()
    if row:
        c.execute("UPDATE group_stats SET message_count=message_count+1, last_active=?, username=?, full_name=? WHERE chat_id=? AND user_id=?",
                  (now, username, full_name, str(chat_id), str(user_id)))
    else:
        c.execute("INSERT INTO group_stats (chat_id, user_id, username, full_name, message_count, last_active) VALUES (?,?,?,?,1,?)",
                  (str(chat_id), str(user_id), username, full_name, now))
    conn.commit()
    conn.close()

def get_top_active_users(chat_id, limit=10):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT user_id, full_name, username, message_count FROM group_stats WHERE chat_id=? ORDER BY message_count DESC LIMIT ?",
              (str(chat_id), limit))
    rows = c.fetchall()
    conn.close()
    return rows

def reset_group_stats(chat_id):
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c = conn.cursor()
    c.execute("DELETE FROM group_stats WHERE chat_id=?", (str(chat_id),))
    conn.commit()
    conn.close()

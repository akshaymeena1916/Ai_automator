# db.py
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "tasks.db"

def dict_factory(cursor, row):
    """Convert sqlite3.Row into a real dict"""
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = dict_factory   # <-- return dicts instead of sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      task TEXT NOT NULL,
      deadline TEXT,
      priority TEXT,
      created_at TEXT,
      notified INTEGER DEFAULT 0
    )
    ''')
    conn.commit()
    conn.close()

def add_task(task, deadline_iso, priority):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO tasks (task, deadline, priority, created_at) VALUES (?, ?, ?, ?)",
              (task, deadline_iso, priority, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_tasks(order_by="deadline"):
    conn = get_conn()
    c = conn.cursor()
    q = f"SELECT * FROM tasks ORDER BY {order_by} IS NULL, {order_by}"
    rows = c.execute(q).fetchall()
    conn.close()
    return rows

def get_due_tasks(minutes_window=1440):
    conn = get_conn()
    c = conn.cursor()
    now = datetime.now()
    window_end = now + timedelta(minutes=minutes_window)
    rows = c.execute(
        "SELECT * FROM tasks WHERE notified=0 AND deadline IS NOT NULL AND deadline <= ? AND deadline >= ?",
        (window_end.isoformat(), now.isoformat())
    ).fetchall()
    conn.close()
    return rows

def mark_notified(task_ids):
    if not task_ids:
        return
    conn = get_conn()
    c = conn.cursor()
    c.executemany("UPDATE tasks SET notified=1 WHERE id=?", [(tid,) for tid in task_ids])
    conn.commit()
    conn.close()

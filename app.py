# app.py
import os
import threading
import time
from datetime import datetime
import requests
from ics import Calendar
import streamlit as st
from dotenv import load_dotenv

from db import init_db, add_task, get_tasks, get_due_tasks, mark_notified
from parser import parse_task
from email.utils import formataddr
import smtplib
from email.mime.text import MIMEText

# Load environment variables
load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")
MOODLE_ICAL_URL = os.getenv("MOODLE_ICAL_URL")

init_db()

# ---------------- Email Helper ----------------
def send_email(subject, body):
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD or not RECIPIENT_EMAIL:
        print("Email not configured, skipping.")
        return
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = formataddr(("AI Task Automator", EMAIL_ADDRESS))
        msg["To"] = RECIPIENT_EMAIL

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, RECIPIENT_EMAIL, msg.as_string())
        print("✅ Email sent successfully")
    except Exception as e:
        print("❌ Failed to send email:", e)

# ---------------- Background Worker ----------------
def reminder_worker():
    while True:
        try:
            due_tasks = get_due_tasks(minutes_window=1440)
            if due_tasks:
                ids = []
                for task in due_tasks:
                    ids.append(task["id"])
                    send_email(
                        f"REMINDER: {task['task']}",
                        f"Task: {task['task']}\nDeadline: {task['deadline']}\nPriority: {task['priority']}",
                    )
                mark_notified(ids)
        except Exception as e:
            print("Error in reminder worker:", e)
        time.sleep(60*30)

threading.Thread(target=reminder_worker, daemon=True).start()

# ---------------- Moodle Integration ----------------
def build_existing_task_set():
    existing = get_tasks()
    return {
        (r["task"].strip().lower(), r["deadline"])
        for r in existing if r["task"]
    }

def add_moodle_tasks_to_db(ical_url):
    try:
        resp = requests.get(ical_url)
        resp.raise_for_status()
        c = Calendar(resp.text)

        existing = build_existing_task_set()
        added_count = 0

        for e in c.events:
            title = (e.name or "").strip()
            deadline = e.begin.datetime if e.begin else None
            if not deadline:
                continue
            deadline_iso = deadline.isoformat()
            key = (title.lower(), deadline_iso)

            if key not in existing:
                add_task(title, deadline_iso, "medium")
                added_count += 1

        return added_count
    except Exception as e:
        print("Error while syncing Moodle calendar:", e)
        return 0

# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="AI Task Automator", layout="centered")

st.title("📌 AI Task Automator")
st.write("Automate your daily tasks, reminders, and deadlines.")

menu = st.sidebar.radio("Menu", ["Add Task", "View Tasks", "Sync with Moodle"])

if menu == "Add Task":
    st.subheader("➕ Add New Task")
    user_input = st.text_input("Enter your task (e.g., Finish assignment by tomorrow 5pm, high priority)")
    if st.button("Add Task"):
        if user_input.strip():
            parsed = parse_task(user_input)
            if parsed:
                add_task(parsed["task"], parsed["deadline"], parsed["priority"])
                st.success(f"✅ Task added: {parsed['task']} (Deadline: {parsed['deadline']})")
            else:
                st.error("⚠️ Could not parse the task.")
        else:
            st.warning("Please enter a task.")

elif menu == "View Tasks":
    st.subheader("📋 Your Tasks")
    tasks = get_tasks()
    if tasks:
        for t in tasks:
            st.write(
                f"**{t['task']}** | Deadline: {t['deadline']} | Priority: {t['priority']} | Notified: {t['notified']}"
            )
    else:
        st.info("No tasks found.")

elif menu == "Sync with Moodle":
    st.subheader("🔄 Sync Moodle Deadlines")
    if st.button("Sync Now"):
        if MOODLE_ICAL_URL:
            added = add_moodle_tasks_to_db(MOODLE_ICAL_URL)
            st.success(f"✅ Synced Moodle. {added} new tasks added.")
        else:
            st.error("⚠️ MOODLE_ICAL_URL not configured in .env")

st.markdown("---")
if st.button("🔔 Send Test Reminder Emails"):
    tasks = get_due_tasks(60*24*365)  # all upcoming within a year
    if tasks:
        ids = [t["id"] for t in tasks]
        for t in tasks:
            send_email(
                f"TEST REMINDER: {t['task']}",
                f"Task: {t['task']}\nDeadline: {t['deadline']}\nPriority: {t['priority']}"
            )
        mark_notified(ids)
        st.success("✅ Test emails sent for all unnotified tasks.")
    else:
        st.info("No unnotified tasks available.")

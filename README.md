# AI Task Automator - Assignment Reminder

# Name: Akshay  
University: Indian Institute of technology Madras
Department: Civil Engineering

## Description
The AI Task Automator is a prototype that helps students automatically keep track of their assignment deadlines.  
It fetches assignment deadlines from the college Moodle portal and sends automated email reminders to the user about upcoming deadlines.  

This project includes:  
Streamlit interface(`app.py`) for managing the tasks and sending reminders.  
Database helper(`db.py`) to store and retrieve assignments.  
Parser(`parser.py`) to extract assignment details and deadlines from Moodle pages.  
.env file to securely store email credentials.  

## Features
 Automatically fetch assignment deadlines from Moodle.  
 Send email reminders to students before deadlines.  
 Keeps a local database of assignments for tracking and history.  

## Source Code
The project includes the following files:

 `app.py` - Streamlit UI + email reminder scheduler
 `db.py` - SQLite database helper
 `parser.py` - Moodle parser to fetch assignments
 `.env.example` - Example email credentials
 `README.md` - Project documentation
 `requirements.txt` - Python dependencies



# System Design Document

## 1. Architecture Overview
The system is designed to fetch assignment deadlines from the college Moodle portal and send email reminders to users.  
It follows a simple client-server-like architecture using a local SQLite database and Streamlit UI.

Components:
Streamlit front-end (user interface)
Parser module to scrape Moodle assignments
SQLite database to store assignments
Email sender module for notifications



## Interaction Logs

Sample AI Prompts used:
1. "Write a Python script to fetch assignment deadlines from Moodle."
2. "Send email reminders to a user for upcoming assignments."
3. "Create Streamlit UI to display assignments and status."



## Demo

**Streamlit UI screenshot:**  
![UI Screenshot](demo/screenshot1.png)

**Sample email reminder:**  
![Email Screenshot](demo/screenshot2.jpg)



## Environment Variables & External URLs

The app requires your email credentials to send assignment reminders, and also connects to external URLs (Moodle).

### 1️⃣ Email Setup

Create a file named `.env` in the root of the project and add your email credentials:

```env
EMAIL_USER=your_email@example.com
EMAIL_PASS=your_email_password
MOODLE_ICAL_URL

import os
from datetime import date, datetime
from dotenv import load_dotenv
from sheets import get_contacts
from email_sender import send_email, send_summary_email

load_dotenv()

SHEET_ID = os.environ["GOOGLE_SHEET_ID"]
SENDER_EMAIL = os.environ["GMAIL_USER"]
SENDER_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]

TODAY = date.today()


def main():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    contacts = get_contacts(SHEET_ID)
    print(f"[{now}] Loaded {len(contacts)} contact(s) from sheet.")

    sent_list = []

    for contact in contacts:
        name = contact["name"]
        email = contact["email"]
        balance = contact["balance"]
        due_date_str = contact["due_date"]
        program_name = contact["program_name"]
        student_name = contact["student_name"]

        if balance <= 0:
            print(f"  SKIP {name}: balance is {balance}")
            continue

        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        except ValueError:
            print(f"  SKIP {name}: invalid due_date format '{due_date_str}'")
            continue

        days_until_due = (due_date - TODAY).days

        should_send = days_until_due in (7, 3, 0) or days_until_due < 0
        if not should_send:
            print(f"  SKIP {name}: due in {days_until_due} day(s), not a reminder day")
            continue

        print(f"  SEND {name} ({email}): ${balance:.2f} due {due_date_str} ({days_until_due} days)")

        try:
            send_email(SENDER_EMAIL, SENDER_PASSWORD, email, name, balance, due_date_str, days_until_due, program_name, student_name)
            print(f"    Email sent to {email}")
            sent_list.append({"name": name, "email": email, "program_name": program_name})
        except Exception as e:
            print(f"    Email FAILED: {e}")

    if sent_list:
        try:
            send_summary_email(SENDER_EMAIL, SENDER_PASSWORD, sent_list, now)
            print(f"[{now}] Summary email sent to board.")
        except Exception as e:
            print(f"[{now}] Summary email FAILED: {e}")
    else:
        print(f"[{now}] No reminders sent, skipping summary email.")


if __name__ == "__main__":
    main()

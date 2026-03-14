import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage

QR_CODE_PATH = os.path.join(os.path.dirname(__file__), "zeffy_qr.png")


def send_email(sender: str, password: str, recipient: str, name: str, balance: float, due_date: str, days_until_due: int, program_name: str, student_name: str):
    due_date_obj = datetime.strptime(due_date, "%Y-%m-%d")
    due_date_display = due_date_obj.strftime("%B %-d")  # e.g. "March 18"

    if days_until_due < 0:
        timing = f"<b>{abs(days_until_due)} day(s) past due</b>"
    elif days_until_due == 0:
        timing = "<b>due today</b>"
    else:
        timing = f"due in <b>{days_until_due} days</b>"

    if days_until_due < 0:
        subject = f"MVHS {program_name} Contribution Overdue {abs(days_until_due)} Days"
    else:
        subject = f"MVHS {program_name} Contribution Due {due_date_display}"

    body = f"""
<p>Dear {name}:</p>

<p><b>{program_name}</b> Update: There is a remaining <b>${balance:.2f}</b> donation for <b>{student_name}</b> {timing} ({due_date_display}). Your contributions allow us to provide an incredible experience for our students—thank you for your generosity!</p>

<p>You can either Zelle to <b>mvhsmusic123@gmail.com</b> or pay through Zeffy (QR code below).</p>

<p><i>Note: If you have already made a donation, please disregard this message. We truly appreciate your generosity and support of the program!</i></p>

<p>Best regards,<br>Monta Vista Music Boosters</p>
"""

    msg = MIMEMultipart()
    msg["To"] = recipient
    msg["From"] = sender
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    if os.path.exists(QR_CODE_PATH):
        with open(QR_CODE_PATH, "rb") as f:
            img = MIMEImage(f.read(), name="zeffy_qr.png")
        msg.attach(img)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.sendmail(sender, recipient, msg.as_string())


BOARD_EMAILS = [
    "president@mvmb.org",
    "copresident@mvmb.org",
    "treasurer@mvmb.org",
    "cotreasurer@mvmb.org",
]


def send_summary_email(sender: str, password: str, sent_list: list[dict], timestamp: str):
    count = len(sent_list)
    subject = f"{count} Payment Reminder{'s' if count != 1 else ''} Sent on {timestamp}"

    rows = "".join(
        f"<tr><td style='padding:4px 12px 4px 0'>{r['name']}</td><td style='padding:4px 12px 4px 0'>{r['email']}</td><td style='padding:4px 0'>{r['program_name']}</td></tr>"
        for r in sent_list
    )
    body = f"""
<p><b>{count} payment reminder{'s' if count != 1 else ''}</b> were sent on {timestamp}.</p>

<table>
  <thead>
    <tr>
      <th style='text-align:left;padding:4px 12px 4px 0'>Name</th>
      <th style='text-align:left;padding:4px 12px 4px 0'>Email</th>
      <th style='text-align:left;padding:4px 0'>Program</th>
    </tr>
  </thead>
  <tbody>{rows}</tbody>
</table>
"""

    msg = MIMEMultipart()
    msg["To"] = ", ".join(BOARD_EMAILS)
    msg["From"] = sender
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.sendmail(sender, BOARD_EMAILS, msg.as_string())

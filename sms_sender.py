from twilio.rest import Client


def send_sms(account_sid: str, auth_token: str, from_number: str, to_number: str, name: str, balance: float, due_date: str, days_until_due: int):
    if days_until_due < 0:
        timing = f"{abs(days_until_due)} day(s) past due"
    elif days_until_due == 0:
        timing = "due today"
    else:
        timing = f"due in {days_until_due} day(s)"

    body = (
        f"Hi {name}, reminder: you have a balance of ${balance:.2f} {timing} "
        f"(due {due_date}). Please arrange payment. Thank you."
    )

    client = Client(account_sid, auth_token)
    client.messages.create(body=body, from_=from_number, to=to_number)

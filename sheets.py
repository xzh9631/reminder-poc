import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

TOKEN_FILE = "token.json"
CREDENTIALS_FILE = "credentials.json"


def get_google_creds():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    return creds


def get_contacts(sheet_id: str) -> list[dict]:
    creds = get_google_creds()
    service = build("sheets", "v4", credentials=creds)
    result = (
        service.spreadsheets()
        .values()
        .get(spreadsheetId=sheet_id, range="Sheet1!A2:G")
        .execute()
    )
    rows = result.get("values", [])
    contacts = []
    for row in rows:
        if len(row) < 7:
            continue
        name, email, phone, due_date, balance, program_name, student_name = row[:7]
        try:
            balance_val = float(balance)
        except ValueError:
            balance_val = 0.0
        contacts.append(
            {
                "name": name.strip(),
                "email": email.strip(),
                "phone": phone.strip(),
                "due_date": due_date.strip(),
                "balance": balance_val,
                "program_name": program_name.strip(),
                "student_name": student_name.strip(),
            }
        )
    return contacts

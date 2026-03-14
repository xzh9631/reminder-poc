# Daily Payment Reminder Agent

Reads a Google Sheet contact list and sends a Gmail email + Twilio SMS to anyone with a balance > 0 and a due date within 7 days (or past due).

## Google Sheet Structure

| Name | Email | Phone | Due Date | Balance |
|------|-------|-------|----------|---------|
| Jane Doe | jane@example.com | +14155552671 | 2026-03-20 | 150.00 |

- **Due Date**: `YYYY-MM-DD`
- **Balance**: numeric (`150.00` or `0`)
- **Phone**: E.164 format (`+14155552671`)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Google API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project → enable **Google Sheets API** and **Gmail API**
3. Go to **APIs & Services → Credentials** → Create OAuth 2.0 Client ID (Desktop app)
4. Download the credentials JSON and save as `credentials.json` in this directory
5. On first run, a browser window will open for authorization → `token.json` is saved automatically

### 3. Twilio Setup

1. Sign up at [twilio.com](https://twilio.com)
2. Get your Account SID, Auth Token, and a Twilio phone number

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your values:

```
GOOGLE_SHEET_ID=your_sheet_id_here
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=+1xxxxxxxxxx
SENDER_EMAIL=you@gmail.com
```

The Sheet ID is in the Google Sheets URL:
`https://docs.google.com/spreadsheets/d/<SHEET_ID>/edit`

## Running

```bash
python3 main.py
```

## Cron Setup

Run every day at 9:00 AM:

```bash
crontab -e
```

Add this line (update paths):

```
0 9 * * * /usr/bin/python3 /path/to/reminder-agent/main.py >> /path/to/reminder.log 2>&1
```

Verify with:

```bash
crontab -l
```

## Verification

1. Add a test row to the sheet: due date = today + 5 days, balance > 0
2. Run `python3 main.py` — confirm email and SMS are received
3. Set balance to `0`, rerun — confirm no message is sent

"""
Sheets Service
--------------
Google Sheet se topics read karta hai, aur post karne ke baad wahi row
update karta hai (status, caption, aur post URLs).

Ye version COLUMN NAME se dhoondta hai (fixed position par depend nahi
karta), aur agar `post_urls` / `post_count` columns missing hon to
KHUD add kar deta hai - is liye manual sheet-editing ki zaroorat nahi.

`post_urls` column mein agar ek din mein MULTIPLE posts ho jayein
(jaise agent ne ek din mein 2 baar post kar diya), to sab URLs
semicolon (;) se separate ho kar isi cell mein jama hote hain, aur
`post_count` badhta rehta hai.
"""

import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials

import config

SCOPE = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]


def _get_client():
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        config.GOOGLE_SERVICE_ACCOUNT_JSON, SCOPE
    )
    return gspread.authorize(creds)


def _get_sheet():
    client = _get_client()
    return client.open_by_key(config.SHEET_ID).sheet1


def _get_col_map(sheet):
    """
    Header row (Row 1) padhta hai aur column-name -> column-number mapping
    banata hai. Agar 'post_urls' ya 'post_count' column missing ho, to
    KHUD naye columns add kar deta hai sheet ke end mein.
    """
    header_row = sheet.row_values(1)
    col_map = {name.strip(): idx + 1 for idx, name in enumerate(header_row) if name.strip()}

    next_col = len(header_row) + 1
    for required in ["post_urls", "post_count"]:
        if required not in col_map:
            sheet.update_cell(1, next_col, required)
            col_map[required] = next_col
            next_col += 1

    return col_map


def get_all_rows():
    """Sheet ka poora data list of dicts ke roop mein deta hai."""
    sheet = _get_sheet()
    _get_col_map(sheet)  # ensure columns exist (self-heal) before reading
    return sheet.get_all_records()


def get_today_row(today: str = None):
    """
    Aaj ki date (YYYY-MM-DD) wali row dhoondta hai.
    Return: (row_index_in_sheet, row_dict) ya (None, None) agar na mile.
    """
    if today is None:
        today = datetime.date.today().strftime("%Y-%m-%d")

    sheet = _get_sheet()
    _get_col_map(sheet)
    records = sheet.get_all_records()

    for i, row in enumerate(records):
        if str(row.get("date")) == today:
            return i + 2, row  # +2 = header row (1) + 0-based index offset

    return None, None


def update_row_after_post(row_index: int, caption: str, post_url: str, image_url: str = ""):
    """
    Post successful hone ke baad row update karta hai:
    - status -> "posted"
    - caption -> final caption jo post hua
    - image_url -> agar image bani ho (future use)
    - post_urls -> naya URL purane URLs ke sath append (multiple posts/day support)
    - post_count -> +1
    """
    sheet = _get_sheet()
    col_map = _get_col_map(sheet)

    existing_post_urls = sheet.cell(row_index, col_map["post_urls"]).value or ""
    existing_count_raw = sheet.cell(row_index, col_map["post_count"]).value or "0"

    try:
        existing_count = int(existing_count_raw)
    except ValueError:
        existing_count = 0

    if existing_post_urls.strip():
        new_post_urls = existing_post_urls.strip() + ";" + post_url
    else:
        new_post_urls = post_url

    new_count = existing_count + 1

    sheet.update_cell(row_index, col_map["status"], "posted")
    sheet.update_cell(row_index, col_map["caption"], caption)
    if image_url:
        sheet.update_cell(row_index, col_map["image_url"], image_url)
    sheet.update_cell(row_index, col_map["post_urls"], new_post_urls)
    sheet.update_cell(row_index, col_map["post_count"], new_count)

    return {
        "status": "posted",
        "post_urls": new_post_urls.split(";"),
        "post_count": new_count,
    }


def mark_failed(row_index: int, reason: str = ""):
    sheet = _get_sheet()
    col_map = _get_col_map(sheet)
    sheet.update_cell(row_index, col_map["status"], f"failed: {reason}"[:200])


def update_topic_by_day(day: int, new_topic: str):
    """
    Kisi bhi din ka topic naam change karne ke liye (dashboard se use hota hai).
    `day` column ke hisab se row dhoondta hai.
    """
    sheet = _get_sheet()
    col_map = _get_col_map(sheet)
    records = sheet.get_all_records()

    for i, row in enumerate(records):
        if str(row.get("day")) == str(day):
            row_index = i + 2
            sheet.update_cell(row_index, col_map["topic"], new_topic)
            return True

    return False

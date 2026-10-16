"""
LinkedIn Service
----------------
Post karne, URN nikalne, aur LinkedIn ke "little text format" bug se
bachne ke liye text sanitize karne ka logic.

IMPORTANT BUG NOTE:
LinkedIn ka commentary field kuch characters ( ) [ ] { } < > * _ ~ | @ \\
ko "reserved" maanta hai. Agar ye escape na kiye jayein, LinkedIn post ko
silently PEHLE reserved character par hi cut kar deta hai (bina kisi error
ke, aur "...more" bhi nahi dikhata). Isliye hum in characters ko sanitize
(remove) karte hain post karne se pehle.

Plain "#hashtag" text LinkedIn khud-ba-khud clickable bana deta hai -
koi special template ki zaroorat nahi.
"""

import requests
import config


def sanitize_linkedin_text(text: str) -> str:
    """LinkedIn ke reserved characters hata deta hai taaki post truncate na ho."""
    remove_chars = ["(", ")", "[", "]", "{", "}", "<", ">", "*", "_", "~", "|", "\\"]
    for ch in remove_chars:
        text = text.replace(ch, "")
    text = text.replace("@", "at ")
    return text.strip()


def get_person_urn(access_token: str = None) -> str:
    access_token = access_token or config.LINKEDIN_ACCESS_TOKEN
    headers = {"Authorization": f"Bearer {access_token}"}
    resp = requests.get("https://api.linkedin.com/v2/userinfo", headers=headers, timeout=30)
    resp.raise_for_status()
    sub = resp.json()["sub"]
    return f"urn:li:person:{sub}"


def post_to_linkedin(text: str, access_token: str = None, author_urn: str = None) -> dict:
    """
    Text ko LinkedIn par post karta hai.
    Return: {"success": bool, "status_code": int, "post_url": str|None, "raw": str}
    """
    access_token = access_token or config.LINKEDIN_ACCESS_TOKEN
    author_urn = author_urn or get_person_urn(access_token)

    safe_text = sanitize_linkedin_text(text)

    url = "https://api.linkedin.com/rest/posts"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": config.LINKEDIN_API_VERSION,
    }
    payload = {
        "author": author_urn,
        "commentary": safe_text,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)

    result = {
        "success": response.status_code == 201,
        "status_code": response.status_code,
        "post_url": None,
        "raw": response.text,
    }

    if response.status_code == 201:
        post_id = response.headers.get("x-restli-id")
        if post_id:
            # post_id format: urn:li:share:1234567890
            share_id = post_id.split(":")[-1]
            result["post_url"] = f"https://www.linkedin.com/feed/update/urn:li:activity:{share_id}/"
        result["post_id"] = post_id

    return result

import os
from dotenv import load_dotenv

load_dotenv()

# Groq / LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "groq/openai/gpt-oss-120b")

# Google Sheet
#GOOGLE_SERVICE_ACCOUNT_JSON = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "credentials/service_account.json")
# Deploy ke liye: agar GOOGLE_CREDS_JSON env variable ho to usse file bana do
GOOGLE_CREDS_JSON = os.getenv("GOOGLE_CREDS_JSON")
if GOOGLE_CREDS_JSON:
    os.makedirs("credentials", exist_ok=True)
    GOOGLE_SERVICE_ACCOUNT_JSON = "credentials/service_account.json"
    with open(GOOGLE_SERVICE_ACCOUNT_JSON, "w") as f:
        f.write(GOOGLE_CREDS_JSON)
        
        
SHEET_ID = os.getenv("SHEET_ID")

# LinkedIn
LINKEDIN_CLIENT_ID = os.getenv("LINKEDIN_CLIENT_ID")
LINKEDIN_CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET")
LINKEDIN_REDIRECT_URI = os.getenv("LINKEDIN_REDIRECT_URI", "http://localhost:8000/callback")
LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")
LINKEDIN_API_VERSION = "202608"  # LinkedIn har mahine naya version deta hai; agar 426 error aaye to ye badal do (current month - 1)

# Image generation (future use)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "openai")

# Scheduler
ENABLE_SCHEDULER = os.getenv("ENABLE_SCHEDULER", "false").lower() == "true"
SCHEDULE_HOUR = int(os.getenv("SCHEDULE_HOUR", "10"))   # 24-hour format, server ke timezone mein
SCHEDULE_MINUTE = int(os.getenv("SCHEDULE_MINUTE", "0"))
TIMEZONE = os.getenv("TIMEZONE", "Asia/Karachi")

# Security - /run-today endpoint ko protect karne ke liye (deploy karte waqt zaroori)
RUN_SECRET = os.getenv("RUN_SECRET", "")

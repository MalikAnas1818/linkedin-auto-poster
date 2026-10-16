"""
Scheduler Task
--------------
Ye ek STANDALONE script hai (Flask server chalane ki zaroorat nahi) - isko
roz ek fixed time par chalane ke liye kisi bhi scheduler se jodo:

  - Windows: Task Scheduler
  - Mac/Linux: cron
  - PythonAnywhere: free "Scheduled Tasks" feature (Account -> Tasks)
  - Render/Railway: external cron service jaise cron-job.org, jo /run-today
    endpoint ko hit kare

Usage (manual test):
    python scheduler_task.py

Windows Task Scheduler mein daily 10:00 AM par chalane ke liye:
  1. Task Scheduler kholo -> "Create Basic Task"
  2. Trigger: Daily, 10:00 AM
  3. Action: "Start a program"
     Program: G:\\linkedin_auto_poster\\venv\\Scripts\\python.exe
     Arguments: scheduler_task.py
     Start in: G:\\linkedin_auto_poster
"""

import sys
import datetime

from services import sheets_service, linkedin_service
from services.crew_runner import run_pipeline_for_topic


def run_today():
    print(f"[{datetime.datetime.now()}] Scheduler run shuru hui...")

    row_index, row = sheets_service.get_today_row()

    if row is None:
        print("Aaj ki date ke liye sheet mein koi topic nahi mila. Exiting.")
        sys.exit(1)

    topic = row.get("topic")
    print(f"Topic mila: {topic}")

    try:
        pipeline_result = run_pipeline_for_topic(topic)
        caption = pipeline_result["caption"]
        print("Caption ban gaya.")
    except Exception as e:
        print(f"Content generation FAILED: {e}")
        sheets_service.mark_failed(row_index, str(e))
        sys.exit(1)

    try:
        post_result = linkedin_service.post_to_linkedin(caption)
    except Exception as e:
        print(f"LinkedIn post FAILED: {e}")
        sheets_service.mark_failed(row_index, str(e))
        sys.exit(1)

    if not post_result["success"]:
        print(f"LinkedIn post FAILED. Status: {post_result['status_code']}")
        print(post_result["raw"])
        sheets_service.mark_failed(row_index, f"HTTP {post_result['status_code']}")
        sys.exit(1)

    sheet_update = sheets_service.update_row_after_post(
        row_index=row_index,
        caption=caption,
        post_url=post_result["post_url"],
    )

    print(f"SUCCESS! Post URL: {post_result['post_url']}")
    print(f"Aaj ki total posts: {sheet_update['post_count']}")


if __name__ == "__main__":
    run_today()

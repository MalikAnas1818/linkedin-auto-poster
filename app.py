"""
LinkedIn Auto Poster - Flask App
---------------------------------
Routes:
  GET  /                 -> Dashboard (sheet ka data dikhata hai)
  POST /run-today        -> Aaj ke topic ke liye research+caption banata hai
                             aur LinkedIn par post karta hai (multiple
                             posts/day supported - Sheet mein sab URLs
                             jama hote hain)
  GET  /api/status       -> JSON: poori sheet ka data
"""

import datetime
import os
from flask import Flask, render_template, jsonify, request

import config
from services import sheets_service, linkedin_service
from services.crew_runner import run_pipeline_for_topic

app = Flask(__name__)


def _run_today_job():
    """Scheduler ke liye - /run-today jaisa hi kaam karta hai, bas Flask request ke bina."""
    row_index, row = sheets_service.get_today_row()
    if row is None:
        print("[scheduler] Aaj ke liye koi topic nahi mila.")
        return
    try:
        caption = run_pipeline_for_topic(row.get("topic"))["caption"]
        post_result = linkedin_service.post_to_linkedin(caption)
        if post_result["success"]:
            sheets_service.update_row_after_post(row_index, caption, post_result["post_url"])
            print(f"[scheduler] Posted: {post_result['post_url']}")
        else:
            sheets_service.mark_failed(row_index, f"HTTP {post_result['status_code']}")
            print(f"[scheduler] Failed: {post_result['raw']}")
    except Exception as e:
        sheets_service.mark_failed(row_index, str(e))
        print(f"[scheduler] Error: {e}")


# Optional: agar ENABLE_SCHEDULER=true .env mein set ho, to app ke andar hi
# roz fixed time par auto-post chalega (app hamesha ON rehna chahiye is ke liye -
# local machine ya always-on server par. Free hosting jo "sleep" karti hai
# (jaise Render free tier) is ke liye reliable nahi hai - us case mein
# scheduler_task.py ko external cron se chalana behtar hai).
if os.getenv("ENABLE_SCHEDULER", "false").lower() == "true":
    from apscheduler.schedulers.background import BackgroundScheduler

    scheduler = BackgroundScheduler()
    post_time = os.getenv("SCHEDULER_TIME", "10:00")  # 24-hour format, server ke local timezone mein
    hour, minute = map(int, post_time.split(":"))
    scheduler.add_job(_run_today_job, "cron", hour=hour, minute=minute)
    scheduler.start()
    print(f"Scheduler ON hai - roz {post_time} baje auto-post chalega.")


@app.route("/")
def dashboard():
    rows = sheets_service.get_all_rows()
    # Sheet se kabhi kabhi post_urls/post_count numeric type mein aa jate hain
    # (jaise agar cell mein "0" likha ho) - safely string/int mein convert karo
    for row in rows:
        raw_post_urls = str(row.get("post_urls") or "").strip()
        # Sirf actual URLs rakho (agar cell mein galti se "0" ya koi aur junk value ho to ignore karo)
        valid_urls = [u.strip() for u in raw_post_urls.split(";") if u.strip().startswith("http")]
        row["post_urls"] = ";".join(valid_urls)
        try:
            row["post_count"] = int(row.get("post_count") or 0)
        except (ValueError, TypeError):
            row["post_count"] = 0
    return render_template("index.html", rows=rows, today=datetime.date.today().strftime("%Y-%m-%d"))


@app.route("/api/status")
def api_status():
    rows = sheets_service.get_all_rows()
    return jsonify(rows)


@app.route("/run-today", methods=["POST"])
def run_today():
    """
    Aaj ki date wale topic ko dhoondta hai, research+caption banata hai,
    LinkedIn par post karta hai, aur sheet update karta hai.

    Agar isi din agent ko DOBARA chalaya jaye (jaise din mein 2 baar post
    karwana ho), to naya post_url purane wale ke saath sheet mein jama
    ho jata hai (post_urls column mein ";" se separate) aur post_count
    badh jata hai.
    """
    row_index, row = sheets_service.get_today_row()

    if row is None:
        return jsonify({"success": False, "error": "Aaj ki date ke liye sheet mein koi topic nahi mila"}), 404

    topic = row.get("topic")

    try:
        pipeline_result = run_pipeline_for_topic(topic)
        caption = pipeline_result["caption"]
    except Exception as e:
        sheets_service.mark_failed(row_index, str(e))
        return jsonify({"success": False, "error": f"Content generation failed: {e}"}), 500

    try:
        post_result = linkedin_service.post_to_linkedin(caption)
    except Exception as e:
        sheets_service.mark_failed(row_index, str(e))
        return jsonify({"success": False, "error": f"LinkedIn post failed: {e}"}), 500

    if not post_result["success"]:
        sheets_service.mark_failed(row_index, f"HTTP {post_result['status_code']}")
        return jsonify({"success": False, "error": post_result["raw"]}), 500

    sheet_update = sheets_service.update_row_after_post(
        row_index=row_index,
        caption=caption,
        post_url=post_result["post_url"],
    )

    return jsonify({
        "success": True,
        "topic": topic,
        "caption": caption,
        "post_url": post_result["post_url"],
        "post_count_today": sheet_update["post_count"],
        "all_post_urls_today": sheet_update["post_urls"],
    })


@app.route("/update-topic", methods=["POST"])
def update_topic():
    """
    Kisi din ka topic naam change karta hai.
    Body: {"day": 1, "topic": "Naya Topic Naam"}
    """
    data = request.get_json(force=True)
    day = data.get("day")
    new_topic = data.get("topic", "").strip()

    if not day or not new_topic:
        return jsonify({"success": False, "error": "day aur topic dono chahiye"}), 400

    updated = sheets_service.update_topic_by_day(day, new_topic)

    if not updated:
        return jsonify({"success": False, "error": f"Day {day} nahi mila sheet mein"}), 404

    return jsonify({"success": True, "day": day, "topic": new_topic})


@app.route("/run-topic", methods=["POST"])
def run_topic_manual():
    """
    Optional: kisi bhi custom topic (jo sheet mein na ho) ke liye bhi
    manually content generate + post karne ke liye. Sheet update NAHI
    karta - sirf preview/one-off posting ke liye.
    Body: {"topic": "..."}
    """
    data = request.get_json(force=True)
    topic = data.get("topic")
    if not topic:
        return jsonify({"success": False, "error": "topic required"}), 400

    pipeline_result = run_pipeline_for_topic(topic)
    caption = pipeline_result["caption"]
    post_result = linkedin_service.post_to_linkedin(caption)

    return jsonify({
        "success": post_result["success"],
        "caption": caption,
        "post_url": post_result.get("post_url"),
        "raw": post_result.get("raw"),
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
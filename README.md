# LinkedIn Auto Poster (Solviq AI)

Google Sheet se roz ka topic uthata hai, CrewAI agents (Research + Writer) se
caption banwata hai, aur LinkedIn par automatically post karta hai. Ek din
mein multiple baar chalaya jaye to sab post-URLs sheet mein jama hote hain.

## Project Structure

```
linkedin_auto_poster/
├── app.py                     # Flask backend + routes
├── config.py                  # .env se settings load karta hai
├── oauth_helper.py            # LinkedIn access token (re)generate karne ka script
├── sheet_template.csv         # Google Sheet import karne ke liye starter data
├── agents/
│   ├── research_agent.py      # Research Agent
│   ├── writer_agent.py        # Writer Agent (caption + hashtags)
│   └── image_agent.py         # Image Agent - STUB, future use (paid API chahiye)
├── services/
│   ├── sheets_service.py      # Google Sheet read/write
│   ├── linkedin_service.py    # LinkedIn posting + text sanitization
│   └── crew_runner.py         # LLM setup + agents ko wire karke crew chalata hai
├── templates/index.html       # Dashboard frontend
├── static/style.css
└── credentials/                # service_account.json yahan rakho (gitignored)
```

## Setup

### 1. Dependencies install karo
```bash
pip install -r requirements.txt
```

### 2. `.env` file banao
`.env.example` ko copy karke `.env` banao, aur apni values bharo:
```bash
cp .env.example .env
```

### 3. Google Sheet setup
1. `sheet_template.csv` ko Google Sheets mein import karo (File > Import)
2. Apne Google Cloud Service Account (JSON key) ko `credentials/service_account.json`
   mein save karo
3. Sheet ko us service account ke email se **Editor** access ke saath share karo
4. Sheet ka ID (`.../d/SHEET_ID/edit`) `.env` mein `SHEET_ID` field mein daalo

### 4. Groq API key
[console.groq.com](https://console.groq.com) se free API key lo, `.env` mein `GROQ_API_KEY` daalo.

### 5. LinkedIn access token
```bash
python oauth_helper.py
```
Instructions follow karo, jo `access_token` milega use `.env` mein `LINKEDIN_ACCESS_TOKEN`
mein paste karo. **Ye token ~2 mahine mein expire ho jata hai** - expire hone par yehi
script dobara chalana.

### 6. App run karo
```bash
python app.py
```
Browser mein kholo: `http://localhost:5000`

## Daily Automation (3 tarike)

### Option A (Recommended): PythonAnywhere free hosting + free scheduled task
PythonAnywhere free tier do cheezein deta hai bilkul free:
1. Flask app hosting (tumhara dashboard hamesha live rahega)
2. **Scheduled Tasks** (din mein 1 baar koi script chalane ki suvidha, free tier mein bhi)

Setup:
1. [pythonanywhere.com](https://www.pythonanywhere.com) par free account banao
2. "Files" tab se poora project upload karo (ya Git se clone karo)
3. "Consoles" mein virtualenv banao aur `pip install -r requirements.txt` chalao
4. `.env` file banao apni values ke saath
5. "Web" tab mein naya Flask web app configure karo (WSGI file mein `app.py` point karo)
6. **"Tasks" tab** mein jao -> naya scheduled task add karo:
   - Time: `10:00` (UTC - Pakistan time se ~5 ghante pehle set karo, matlab PKT 10 AM ke liye UTC 05:00 daalo)
   - Command: `python3.10 /home/yourusername/linkedin_auto_poster/scheduler_task.py`
7. Ho gaya - roz automatically chalega

### Option B: Apna computer + Windows Task Scheduler (agar computer hamesha ON rehta ho)
`scheduler_task.py` file mein instructions likhi hain - Windows Task Scheduler mein
daily 10:00 AM trigger set karke `scheduler_task.py` ko chalao.

### Option C: App ke andar hi built-in scheduler (agar kahin always-on host karo)
`.env` mein ye add karo:
```
ENABLE_SCHEDULER=true
SCHEDULER_TIME=10:00
```
App jab tak chalti rahegi (`python app.py`), roz specified time par khud post karegi.
**Note:** Ye sirf tab kaam karta hai jab app process hamesha running rahe - free
hosting jo "sleep" ho jati hai (jaise Render free tier) is ke liye reliable nahi hai.

## Free Deployment Options Compared

| Platform | Free Flask hosting | Free scheduling | Sleeps? |
|---|---|---|---|
| **PythonAnywhere** | Haan | Haan (1 task/day free) | Nahi (always-on hai free tier mein bhi) |
| Render.com | Haan | Nahi (external cron chahiye) | Haan (15 min inactivity ke baad sleep) |
| Railway | Limited free credits | Nahi | Nahi (jab tak credits hain) |

**Recommendation: PythonAnywhere** - is use-case ke liye sabse best free fit hai kyunki
hosting + scheduling dono free mein milte hain, aur app sleep nahi hoti.


## Image Generation (Future)

`agents/image_agent.py` mein image PROMPT banane ka agent already taiyar hai,
lekin actual image generate karna abhi disabled hai kyunki free/reliable
text-accurate image APIs paid hain (OpenAI GPT-Image, Google Gemini Nano
Banana). Jab koi paid API le lo:

1. `.env` mein API key daalo
2. `agents/image_agent.py` mein `generate_image()` function complete karo
   (docstring mein example diya hai)
3. `services/crew_runner.py` mein image agent/task ko crew mein add karo
4. `services/linkedin_service.py` ke post function mein image upload ka
   flow add karo (LinkedIn ka separate "Register Upload" API lagta hai
   images ke liye)

## Known Issues / Notes

- **LinkedIn-Version header**: LinkedIn har mahine naya API version deta hai.
  Agar posting fail ho `426 NONEXISTENT_VERSION` error ke saath, to
  `config.py` mein `LINKEDIN_API_VERSION` ko current month (ya ek mahina
  pehle) se update karo, format `YYYYMM`.
- **Text truncation bug**: LinkedIn ke commentary field mein `( ) [ ] { } < > * _ ~ | @ \`
  characters "reserved" hain - agar escape na ho to post silently cut ho jata
  hai. `linkedin_service.sanitize_linkedin_text()` ye handle karta hai.
- **Company Page posting**: Filhal sirf personal profile par post hota hai.
  Company page ke liye LinkedIn ka "Community Management API" chahiye, jiske
  liye business email verification aur separate app lagta hai (is app mein
  already "Sign In" + "Share on LinkedIn" products hain, is liye same app
  mein add nahi ho sakta - naya app banana padega).

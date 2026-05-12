# Caption Sync Hub

## Inspiration

We noticed that students who are d/Deaf, hard-of-hearing, or non-native speakers often struggle to follow live lectures because captions are either unavailable or displayed on a single screen that's hard to see from the back of the room. A team member had a friend who missed entire lectures because the classroom's caption display was too small and there was no way to rewind. We wanted to build something that puts caption control back in the hands of the student.

## What it does

Caption Sync Hub is a web app that lets students view real-time captions for live lectures on their own devices—phone, tablet, or laptop. Users can adjust text size, toggle speaker identification, highlight keywords, pause and rewind the caption stream, and search through the full transcript after the lecture ends. It's designed to work alongside existing lecture capture systems as a utility tool.

## How we built it

We built this as a Python Flask web application using Jinja templates for the frontend. The backend uses SQLAlchemy with SQLite for storing user accounts and transcript history. Authentication is handled via Flask-Login with Google OAuth through Authlib. Caption data is streamed over WebSocket connections using Flask-SocketIO. We also used the `pydub` library for audio processing and `speech_recognition` for offline caption fallback.

## Challenges we ran into

- WebSocket reconnection logic was a nightmare—captions would just stop mid-sentence and we'd lose the entire stream. Ended up implementing a heartbeat ping every 5 seconds.
- Google OAuth redirect URIs kept failing in localhost because we forgot to add the trailing slash. Lost an hour to that.
- SQLite concurrent writes when multiple users were viewing the same lecture caused database locked errors. We had to switch to WAL mode at 2:30am.
- Deploying at 3am and realizing the `.env` file wasn't being read properly because we named the variable `CLIENT_ID` instead of `GOOGLE_CLIENT_ID`.

## Accomplishments that we're proud of

- We got the real-time caption sync working across three devices simultaneously—phone, laptop, and a tablet—with less than 200ms latency.
- The keyword highlighting feature actually works, and you can search the transcript even while the lecture is still going.
- We managed to deploy a working prototype at all, given that none of us had used Flask-SocketIO before this weekend.

## What we learned

- Learned how to manage WebSocket state across multiple clients in Flask-SocketIO, including room-based broadcasting.
- Learned that SQLite is fine for prototyping but we'd need PostgreSQL for anything with more than 5 concurrent users.
- Learned to scope smaller—we tried to build speaker diarization from scratch and it ate 6 hours before we realized we could just use a manual toggle.

## What's next for caption-sync-hub

- Integrate with Zoom and Google Meet APIs so captions flow directly from the video call
- Add speaker diarization using a pre-trained ML model (like pyannote-audio) so it auto-labels who's speaking
- Build a mobile app with React Native so it works offline and syncs when reconnected
- Add a "save to PDF" button for the full transcript with timestamps
- Implement a dark mode because every hackathon project needs a dark mode

## Built with

- Python 3.11
- Flask
- Flask-SocketIO
- Flask-Login
- Authlib (Google OAuth)
- SQLAlchemy
- SQLite
- Jinja2
- HTML/CSS (Bootstrap 5)
- Docker (for development PostgreSQL testing, though we shipped with SQLite)

---

## Setup

Tested on macOS Sonoma + Python 3.11. YMMV on Windows.

### Prerequisites

- Python 3.11+
- Git
- A Google Cloud project with OAuth 2.0 credentials (see steps below)

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/your-team/caption-sync-hub.git
cd caption-sync-hub

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment file and fill in the values
cp .env.example .env
```

### Google OAuth Setup

1. Go to the [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (or select existing)
3. Enable the **Google+ API** (or just "OAuth consent screen" — it's confusing, just click around until you find it)
4. Go to **APIs & Services** → **Credentials**
5. Click **Create Credentials** → **OAuth 2.0 Client IDs**
6. Application type: **Web application**
7. Add authorized redirect URI: `http://localhost:5000/auth/callback`
8. Copy the **Client ID** and **Client Secret**
9. Open `.env` and paste them:
   ```
   GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret-here
   SECRET_KEY=generate-a-random-string-here
   ```
10. Note: the OAuth flow doesn't work in incognito mode for some reason, idk.

### Database Setup

```bash
# Initialize the database
python -c "
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
    print('Database created!')
"
```

### Run the App

```bash
flask run
# OR if that doesn't work:
python app.py
```

Then open `http://localhost:5000` in your browser.

### Docker (optional, for PostgreSQL testing)

```bash
docker-compose up -d
# Then change DATABASE_URL in .env to point to your Postgres container
```

### Troubleshooting

- If you get `ModuleNotFoundError: flask`, make sure you activated the virtual environment
- If OAuth redirects to `localhost:5000` but you're on a different port, update the redirect URI in Google Cloud Console
- If captions don't show up, check that WebSocket is connecting (look in browser console for connection errors)
- If the database is locked, delete `instance/app.db` and re-run the database creation command
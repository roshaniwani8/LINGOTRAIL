# LingoTrail

An original gamified language-learning web app built with Flask, SQLite, HTML5, CSS3 and Vanilla JavaScript.

## Features

- Korean, Japanese, English, Spanish, French, German, Italian, Portuguese and Hindi
- Beginner → Advanced course structure
- Interactive vocabulary, multiple choice, translation, sentence builder, listening, speaking, fill-in-the-blank and matching exercises
- Browser speech synthesis and Web Speech API recognition
- XP, coins, hearts, streaks, achievements and spaced-review statistics
- Dashboard, learning path, practice, progress, profile and settings
- Responsive dark/light UI
- SQLite persistence
- Graceful API, microphone and browser-support error handling

## Run

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

The database `lingotrail.db` is created automatically on first run.

For microphone recognition, use a browser that supports Web Speech API. Speech synthesis works in most modern browsers.

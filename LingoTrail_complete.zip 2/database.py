import sqlite3
import json
from pathlib import Path
from datetime import datetime, date, timedelta

DB_PATH = Path(__file__).with_name("lingotrail.db")

LANGUAGES = [
    ("ko", "Korean", "한국어", "ko-KR", "🇰🇷"),
    ("ja", "Japanese", "日本語", "ja-JP", "🇯🇵"),
    ("en", "English", "English", "en-US", "🇺🇸"),
    ("es", "Spanish", "Español", "es-ES", "🇪🇸"),
    ("fr", "French", "Français", "fr-FR", "🇫🇷"),
    ("de", "German", "Deutsch", "de-DE", "🇩🇪"),
    ("it", "Italian", "Italiano", "it-IT", "🇮🇹"),
    ("pt", "Portuguese", "Português", "pt-PT", "🇵🇹"),
    ("hi", "Hindi", "हिन्दी", "hi-IN", "🇮🇳"),
]

BEGINNER_UNITS = [
    ("Greetings", "Build your first everyday phrases."),
    ("Introductions", "Meet people and talk about yourself."),
    ("Numbers", "Count, ask ages and handle simple quantities."),
    ("Food", "Order food and talk about what you like."),
    ("Family", "Talk about family and relationships."),
    ("Travel", "Handle simple travel situations."),
    ("Daily Life", "Describe routines and everyday activities."),
]

PHRASES = {
    "ko": [
        ("안녕하세요", "Hello", "annyeonghaseyo"),
        ("감사합니다", "Thank you", "gamsahamnida"),
        ("저는 로샤니예요", "I am Roshani", "jeoneun rosyanieyo"),
        ("이름이 뭐예요?", "What is your name?", "ireumi mwoyeyo"),
        ("하나", "One", "hana"),
        ("둘", "Two", "dul"),
        ("김치", "Kimchi", "gimchi"),
        ("물 주세요", "Water, please", "mul juseyo"),
        ("가족", "Family", "gajok"),
        ("기차역", "Train station", "gichayeok"),
        ("오늘 뭐 해요?", "What are you doing today?", "oneul mwo haeyo"),
    ],
    "ja": [
        ("こんにちは", "Hello", "konnichiwa"),
        ("ありがとう", "Thank you", "arigatou"),
        ("わたしはロシャニです", "I am Roshani", "watashi wa Roshani desu"),
        ("おなまえは？", "What is your name?", "onamae wa"),
        ("いち", "One", "ichi"),
        ("に", "Two", "ni"),
        ("すし", "Sushi", "sushi"),
        ("みずをください", "Water, please", "mizu o kudasai"),
        ("かぞく", "Family", "kazoku"),
        ("えき", "Station", "eki"),
        ("きょうはなにをしますか", "What will you do today?", "kyou wa nani o shimasu ka"),
    ],
    "en": [
        ("Hello", "Hello", "hello"),
        ("Thank you", "Thank you", "thank you"),
        ("I am Roshani", "I am Roshani", "I am Roshani"),
        ("What is your name?", "What is your name?", "what is your name"),
        ("One", "One", "one"),
        ("Two", "Two", "two"),
        ("Food", "Food", "food"),
        ("Water, please", "Water, please", "water please"),
        ("Family", "Family", "family"),
        ("Train station", "Train station", "train station"),
        ("What are you doing today?", "What are you doing today?", "what are you doing today"),
    ],
    "es": [
        ("Hola", "Hello", "ola"),
        ("Gracias", "Thank you", "gracias"),
        ("Soy Roshani", "I am Roshani", "soy Roshani"),
        ("¿Cómo te llamas?", "What is your name?", "como te llamas"),
        ("Uno", "One", "uno"),
        ("Dos", "Two", "dos"),
        ("Comida", "Food", "comida"),
        ("Agua, por favor", "Water, please", "agua por favor"),
        ("Familia", "Family", "familia"),
        ("Estación de tren", "Train station", "estacion de tren"),
        ("¿Qué haces hoy?", "What are you doing today?", "que haces hoy"),
    ],
    "fr": [
        ("Bonjour", "Hello", "bonjour"),
        ("Merci", "Thank you", "merci"),
        ("Je suis Roshani", "I am Roshani", "je suis Roshani"),
        ("Comment tu t'appelles ?", "What is your name?", "comment tu tappelles"),
        ("Un", "One", "un"),
        ("Deux", "Two", "deux"),
        ("Nourriture", "Food", "nourriture"),
        ("De l'eau, s'il vous plaît", "Water, please", "de leau sil vous plait"),
        ("Famille", "Family", "famille"),
        ("Gare", "Train station", "gare"),
        ("Que fais-tu aujourd'hui ?", "What are you doing today?", "que fais tu aujourd hui"),
    ],
    "de": [
        ("Hallo", "Hello", "hallo"),
        ("Danke", "Thank you", "danke"),
        ("Ich bin Roshani", "I am Roshani", "ich bin Roshani"),
        ("Wie heißt du?", "What is your name?", "wie heisst du"),
        ("Eins", "One", "eins"),
        ("Zwei", "Two", "zwei"),
        ("Essen", "Food", "essen"),
        ("Wasser, bitte", "Water, please", "wasser bitte"),
        ("Familie", "Family", "familie"),
        ("Bahnhof", "Train station", "bahnhof"),
        ("Was machst du heute?", "What are you doing today?", "was machst du heute"),
    ],
    "it": [
        ("Ciao", "Hello", "ciao"),
        ("Grazie", "Thank you", "grazie"),
        ("Sono Roshani", "I am Roshani", "sono Roshani"),
        ("Come ti chiami?", "What is your name?", "come ti chiami"),
        ("Uno", "One", "uno"),
        ("Due", "Two", "due"),
        ("Cibo", "Food", "cibo"),
        ("Acqua, per favore", "Water, please", "acqua per favore"),
        ("Famiglia", "Family", "famiglia"),
        ("Stazione", "Train station", "stazione"),
        ("Cosa fai oggi?", "What are you doing today?", "cosa fai oggi"),
    ],
    "pt": [
        ("Olá", "Hello", "ola"),
        ("Obrigado", "Thank you", "obrigado"),
        ("Eu sou Roshani", "I am Roshani", "eu sou Roshani"),
        ("Como você se chama?", "What is your name?", "como voce se chama"),
        ("Um", "One", "um"),
        ("Dois", "Two", "dois"),
        ("Comida", "Food", "comida"),
        ("Água, por favor", "Water, please", "agua por favor"),
        ("Família", "Family", "familia"),
        ("Estação de trem", "Train station", "estacao de trem"),
        ("O que você faz hoje?", "What are you doing today?", "o que voce faz hoje"),
    ],
    "hi": [
        ("नमस्ते", "Hello", "namaste"),
        ("धन्यवाद", "Thank you", "dhanyavaad"),
        ("मैं रोशनी हूँ", "I am Roshani", "main Roshani hoon"),
        ("आपका नाम क्या है?", "What is your name?", "aapka naam kya hai"),
        ("एक", "One", "ek"),
        ("दो", "Two", "do"),
        ("खाना", "Food", "khaana"),
        ("पानी दीजिए", "Water, please", "paani dijiye"),
        ("परिवार", "Family", "parivaar"),
        ("रेलवे स्टेशन", "Train station", "railway station"),
        ("आज आप क्या कर रहे हैं?", "What are you doing today?", "aaj aap kya kar rahe hain"),
    ],
}

TOPICS = [
    ("Airport", "✈️", ["boarding pass", "passport", "gate", "luggage", "security", "boarding", "flight"]),
    ("Food", "🍜", ["restaurant", "menu", "water", "price", "vegetarian", "spicy", "bill"]),
    ("Hotel", "🏨", ["reservation", "room", "check-in", "checkout", "key", "help", "breakfast"]),
    ("Shopping", "🛍️", ["price", "size", "color", "cash", "card", "discount", "receipt"]),
    ("Travel", "🚆", ["station", "ticket", "platform", "direction", "bus", "train", "taxi"]),
    ("Daily Conversation", "💬", ["hello", "introduction", "question", "answer", "please", "sorry", "goodbye"]),
]

ACHIEVEMENTS = [
    ("first_lesson", "First Lesson", "Complete your first lesson.", "🌱"),
    ("xp_100", "100 XP", "Earn 100 XP.", "⚡"),
    ("xp_500", "500 XP", "Earn 500 XP.", "🚀"),
    ("streak_7", "7 Day Streak", "Practice for seven consecutive days.", "🔥"),
    ("streak_30", "30 Day Streak", "Practice for thirty consecutive days.", "🌟"),
    ("vocab_master", "Vocabulary Master", "Learn 25 vocabulary items.", "📚"),
    ("speaking_champion", "Speaking Champion", "Complete 10 speaking exercises.", "🎙️"),
    ("listening_pro", "Listening Pro", "Complete 10 listening exercises.", "🎧"),
    ("perfect_lesson", "Perfect Lesson", "Finish a lesson without a mistake.", "💎"),
]

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = connect()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL,
        selected_language_id INTEGER DEFAULT 1,
        xp INTEGER DEFAULT 0,
        coins INTEGER DEFAULT 100,
        hearts INTEGER DEFAULT 5,
        daily_goal INTEGER DEFAULT 20,
        sound_enabled INTEGER DEFAULT 1,
        notifications_enabled INTEGER DEFAULT 1,
        theme TEXT DEFAULT 'dark',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS languages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        native_name TEXT NOT NULL,
        speech_code TEXT NOT NULL,
        emoji TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        language_id INTEGER NOT NULL,
        level_name TEXT NOT NULL,
        description TEXT,
        FOREIGN KEY(language_id) REFERENCES languages(id)
    );

    CREATE TABLE IF NOT EXISTS units (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER NOT NULL,
        unit_number INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        FOREIGN KEY(course_id) REFERENCES courses(id)
    );

    CREATE TABLE IF NOT EXISTS lessons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        unit_id INTEGER NOT NULL,
        lesson_number INTEGER NOT NULL,
        title TEXT NOT NULL,
        lesson_type TEXT NOT NULL,
        xp_reward INTEGER DEFAULT 20,
        FOREIGN KEY(unit_id) REFERENCES units(id)
    );

    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lesson_id INTEGER NOT NULL,
        question_order INTEGER NOT NULL,
        type TEXT NOT NULL,
        prompt TEXT NOT NULL,
        expected TEXT NOT NULL,
        options_json TEXT DEFAULT '[]',
        hint TEXT DEFAULT '',
        audio_text TEXT DEFAULT '',
        FOREIGN KEY(lesson_id) REFERENCES lessons(id)
    );

    CREATE TABLE IF NOT EXISTS vocabulary (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        language_id INTEGER NOT NULL,
        word TEXT NOT NULL,
        translation TEXT NOT NULL,
        pronunciation TEXT DEFAULT '',
        example_sentence TEXT DEFAULT '',
        speech_code TEXT DEFAULT '',
        FOREIGN KEY(language_id) REFERENCES languages(id)
    );

    CREATE TABLE IF NOT EXISTS user_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        vocabulary_id INTEGER NOT NULL,
        correct_count INTEGER DEFAULT 0,
        incorrect_count INTEGER DEFAULT 0,
        ease REAL DEFAULT 2.5,
        interval_days INTEGER DEFAULT 1,
        next_review TEXT,
        UNIQUE(user_id, vocabulary_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(vocabulary_id) REFERENCES vocabulary(id)
    );

    CREATE TABLE IF NOT EXISTS lesson_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        lesson_id INTEGER NOT NULL,
        completed INTEGER DEFAULT 0,
        best_accuracy REAL DEFAULT 0,
        attempts INTEGER DEFAULT 0,
        last_completed_at TEXT,
        UNIQUE(user_id, lesson_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(lesson_id) REFERENCES lessons(id)
    );

    CREATE TABLE IF NOT EXISTS achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        icon TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS user_achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        achievement_id INTEGER NOT NULL,
        earned_at TEXT NOT NULL,
        UNIQUE(user_id, achievement_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(achievement_id) REFERENCES achievements(id)
    );

    CREATE TABLE IF NOT EXISTS streaks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        current_streak INTEGER DEFAULT 0,
        best_streak INTEGER DEFAULT 0,
        last_practice_date TEXT,
        history_json TEXT DEFAULT '[]',
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """)

    for code, name, native, speech, emoji in LANGUAGES:
        conn.execute(
            "INSERT OR IGNORE INTO languages(code,name,native_name,speech_code,emoji) VALUES(?,?,?,?,?)",
            (code, name, native, speech, emoji)
        )

    for key, title, desc, icon in ACHIEVEMENTS:
        conn.execute(
            "INSERT OR IGNORE INTO achievements(key,title,description,icon) VALUES(?,?,?,?)",
            (key, title, desc, icon)
        )

    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO users(username,selected_language_id,created_at) VALUES(?,?,?)",
            ("Learner", 1, datetime.utcnow().isoformat())
        )
        uid = conn.execute("SELECT id FROM users").fetchone()[0]
        conn.execute("INSERT INTO streaks(user_id) VALUES(?)", (uid,))

    seed_courses(conn)
    seed_vocab(conn)
    conn.commit()
    conn.close()

def seed_courses(conn):
    existing = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    if existing:
        return

    for language_id, lang in enumerate(LANGUAGES, start=1):
        for level in ["Beginner", "Elementary", "Intermediate", "Upper Intermediate", "Advanced"]:
            desc = {
                "Beginner": "Build a confident foundation.",
                "Elementary": "Handle familiar everyday situations.",
                "Intermediate": "Connect ideas and speak with more detail.",
                "Upper Intermediate": "Express nuanced thoughts naturally.",
                "Advanced": "Refine fluency, comprehension and precision."
            }[level]
            cur = conn.execute(
                "INSERT INTO courses(language_id,level_name,description) VALUES(?,?,?)",
                (language_id, level, desc)
            )
            course_id = cur.lastrowid

            units = BEGINNER_UNITS if level == "Beginner" else [
                ("Core Skills", "Strengthen your language foundation."),
                ("Real Conversations", "Practice useful situations."),
                ("Listening Lab", "Train comprehension."),
                ("Speaking Lab", "Build confident speech."),
            ]
            for n, (title, description) in enumerate(units, start=1):
                ucur = conn.execute(
                    "INSERT INTO units(course_id,unit_number,title,description) VALUES(?,?,?,?)",
                    (course_id, n, title, description)
                )
                unit_id = ucur.lastrowid

                lesson_defs = [
                    ("Learn & Listen", "vocabulary"),
                    ("Quick Check", "multiple_choice"),
                    ("Build a Sentence", "sentence_builder"),
                    ("Speak Up", "speaking"),
                ]
                for ln, (title2, ltype) in enumerate(lesson_defs, start=1):
                    lcur = conn.execute(
                        "INSERT INTO lessons(unit_id,lesson_number,title,lesson_type,xp_reward) VALUES(?,?,?,?,?)",
                        (unit_id, ln, title2, ltype, 20)
                    )
                    lesson_id = lcur.lastrowid
                    make_questions(conn, lesson_id, lang[0], title, ltype, unit_id)

def make_questions(conn, lesson_id, code, unit_title, lesson_type, unit_id):
    phrases = PHRASES[code]
    offset = (unit_id - 1) % len(phrases)
    selected = [phrases[(offset + i) % len(phrases)] for i in range(4)]

    if lesson_type == "vocabulary":
        qs = []
        for word, trans, pron in selected:
            qs.append(("vocabulary", f"What does “{word}” mean?", trans, [trans, "Goodbye", "Airport", "Family"], pron, word))
    elif lesson_type == "multiple_choice":
        qs = []
        for i, (word, trans, pron) in enumerate(selected):
            wrong = [p[1] for p in phrases if p[1] != trans][:3]
            qs.append(("multiple_choice", f"Choose the meaning of “{word}”.", trans, [trans] + wrong, pron, word))
    elif lesson_type == "sentence_builder":
        qs = []
        for word, trans, pron in selected:
            tokens = trans.lower().split()
            if len(tokens) < 2:
                tokens = [trans.lower(), "please"]
            qs.append(("sentence_builder", f"Build the English phrase for “{word}”.", " ".join(tokens), tokens, pron, word))
    elif lesson_type == "speaking":
        qs = []
        for word, trans, pron in selected:
            qs.append(("speaking", f"Say this aloud: “{word}”", word, [word], pron, word))
    else:
        qs = []
        for word, trans, pron in selected:
            qs.append(("listening", "Listen and choose what you heard.", word, [word, trans, "Hello", "Family"], pron, word))

    for order, (typ, prompt, expected, options, hint, audio) in enumerate(qs, start=1):
        conn.execute(
            "INSERT INTO questions(lesson_id,question_order,type,prompt,expected,options_json,hint,audio_text) VALUES(?,?,?,?,?,?,?,?)",
            (lesson_id, order, typ, prompt, expected, __import__("json").dumps(options, ensure_ascii=False), hint, audio)
        )

def seed_vocab(conn):
    for lang_id, lang in enumerate(LANGUAGES, start=1):
        if conn.execute("SELECT COUNT(*) FROM vocabulary WHERE language_id=?", (lang_id,)).fetchone()[0]:
            continue
        for word, trans, pron in PHRASES[lang[0]]:
            conn.execute(
                "INSERT INTO vocabulary(language_id,word,translation,pronunciation,example_sentence,speech_code) VALUES(?,?,?,?,?,?)",
                (lang_id, word, trans, pron, f"{word} — {trans}", lang[3])
            )

def get_user(conn):
    row = conn.execute("""
        SELECT u.*, l.code, l.name language_name, l.native_name, l.emoji, l.speech_code
        FROM users u JOIN languages l ON l.id=u.selected_language_id
        WHERE u.id=1
    """).fetchone()
    return row

def touch_streak(conn, user_id):
    today = date.today()
    row = conn.execute("SELECT * FROM streaks WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        conn.execute("INSERT INTO streaks(user_id) VALUES(?)", (user_id,))
        row = conn.execute("SELECT * FROM streaks WHERE user_id=?", (user_id,)).fetchone()

    last = date.fromisoformat(row["last_practice_date"]) if row["last_practice_date"] else None
    current = row["current_streak"]
    if last == today:
        return current
    if last == today - timedelta(days=1):
        current += 1
    else:
        current = 1

    history = json.loads(row["history_json"] or "[]")
    if today.isoformat() not in history:
        history.append(today.isoformat())
    history = history[-60:]
    best = max(row["best_streak"], current)

    conn.execute("""
        UPDATE streaks SET current_streak=?, best_streak=?, last_practice_date=?, history_json=?
        WHERE user_id=?
    """, (current, best, today.isoformat(), json.dumps(history), user_id))
    return current

def get_stats(conn, user_id):
    user = get_user(conn)
    streak = conn.execute("SELECT * FROM streaks WHERE user_id=?", (user_id,)).fetchone()
    lessons = conn.execute("SELECT COUNT(*) FROM lesson_progress WHERE user_id=? AND completed=1", (user_id,)).fetchone()[0]
    vocab = conn.execute("""
        SELECT COUNT(*) FROM user_progress up
        WHERE up.user_id=? AND up.correct_count>0
    """, (user_id,)).fetchone()[0]
    speaking = conn.execute("""
        SELECT COUNT(*) FROM lesson_progress lp
        JOIN lessons l ON l.id=lp.lesson_id
        WHERE lp.user_id=? AND lp.completed=1 AND l.lesson_type='speaking'
    """, (user_id,)).fetchone()[0]
    listening = conn.execute("""
        SELECT COUNT(*) FROM lesson_progress lp
        JOIN lessons l ON l.id=lp.lesson_id
        WHERE lp.user_id=? AND lp.completed=1 AND l.lesson_type='listening'
    """, (user_id,)).fetchone()[0]
    accuracy = conn.execute("""
        SELECT COALESCE(AVG(best_accuracy),0) FROM lesson_progress WHERE user_id=?
    """, (user_id,)).fetchone()[0]
    return {
        "xp": user["xp"], "coins": user["coins"], "hearts": user["hearts"],
        "streak": streak["current_streak"] if streak else 0,
        "best_streak": streak["best_streak"] if streak else 0,
        "lessons_completed": lessons, "vocabulary_learned": vocab,
        "speaking_practice": speaking, "listening_practice": listening,
        "accuracy": round(accuracy, 1), "daily_goal": user["daily_goal"],
        "daily_goal_progress": min(100, round((lessons * 10 / max(1, user["daily_goal"])) * 100))
    }

def achievements_for_user(conn, user_id):
    rows = conn.execute("""
        SELECT a.*, ua.earned_at
        FROM achievements a
        LEFT JOIN user_achievements ua ON ua.achievement_id=a.id AND ua.user_id=?
        ORDER BY a.id
    """, (user_id,)).fetchall()
    return [dict(r) for r in rows]

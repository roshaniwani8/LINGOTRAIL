from flask import Flask, jsonify, render_template, request
from datetime import datetime, date, timedelta
import json
import sqlite3

from database import (
    init_db, connect, get_user, get_stats, touch_streak,
    achievements_for_user, DB_PATH
)

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

init_db()

def rowdict(row):
    return dict(row) if row else None

def award_achievement(conn, user_id, key):
    achievement = conn.execute("SELECT * FROM achievements WHERE key=?", (key,)).fetchone()
    if not achievement:
        return False
    try:
        conn.execute(
            "INSERT INTO user_achievements(user_id,achievement_id,earned_at) VALUES(?,?,?)",
            (user_id, achievement["id"], datetime.utcnow().isoformat())
        )
        return True
    except sqlite3.IntegrityError:
        return False

def evaluate_achievements(conn, user_id):
    user = get_user(conn)
    stats = get_stats(conn, user_id)
    earned = []
    checks = [
        ("first_lesson", stats["lessons_completed"] >= 1),
        ("xp_100", user["xp"] >= 100),
        ("xp_500", user["xp"] >= 500),
        ("streak_7", stats["streak"] >= 7),
        ("streak_30", stats["streak"] >= 30),
        ("vocab_master", stats["vocabulary_learned"] >= 25),
        ("speaking_champion", stats["speaking_practice"] >= 10),
        ("listening_pro", stats["listening_practice"] >= 10),
    ]
    for key, condition in checks:
        if condition and award_achievement(conn, user_id, key):
            earned.append(key)
    return earned

@app.route("/")
def index():
    return render_template("index.html")

@app.get("/api/languages")
def languages():
    conn = connect()
    rows = conn.execute("SELECT * FROM languages ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.post("/api/user/language")
def change_language():
    data = request.get_json(silent=True) or {}
    language_id = int(data.get("language_id", 1))
    conn = connect()
    if not conn.execute("SELECT 1 FROM languages WHERE id=?", (language_id,)).fetchone():
        conn.close()
        return jsonify({"error": "Language not found"}), 404
    conn.execute("UPDATE users SET selected_language_id=? WHERE id=1", (language_id,))
    conn.commit()
    user = get_user(conn)
    conn.close()
    return jsonify(dict(user))

@app.get("/api/courses")
def courses():
    conn = connect()
    lang = request.args.get("language_id")
    if lang:
        rows = conn.execute("""
            SELECT c.*, l.name language_name, l.emoji
            FROM courses c JOIN languages l ON l.id=c.language_id
            WHERE c.language_id=? ORDER BY c.id
        """, (int(lang),)).fetchall()
    else:
        user = get_user(conn)
        rows = conn.execute("""
            SELECT c.*, l.name language_name, l.emoji
            FROM courses c JOIN languages l ON l.id=c.language_id
            WHERE c.language_id=? ORDER BY c.id
        """, (user["selected_language_id"],)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.get("/api/units/<int:course_id>")
def units(course_id):
    conn = connect()
    rows = conn.execute("SELECT * FROM units WHERE course_id=? ORDER BY unit_number", (course_id,)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["lessons"] = [dict(x) for x in conn.execute("""
            SELECT l.*, COALESCE(lp.completed,0) completed, COALESCE(lp.best_accuracy,0) best_accuracy
            FROM lessons l LEFT JOIN lesson_progress lp
            ON lp.lesson_id=l.id AND lp.user_id=1
            WHERE l.unit_id=? ORDER BY l.lesson_number
        """, (r["id"],)).fetchall()]
        out.append(d)
    conn.close()
    return jsonify(out)

@app.get("/api/lessons/<int:lesson_id>")
def lesson(lesson_id):
    conn = connect()
    lesson_row = conn.execute("""
        SELECT l.*, u.title unit_title, c.level_name, c.language_id,
               lang.name language_name, lang.speech_code, lang.emoji
        FROM lessons l
        JOIN units u ON u.id=l.unit_id
        JOIN courses c ON c.id=u.course_id
        JOIN languages lang ON lang.id=c.language_id
        WHERE l.id=?
    """, (lesson_id,)).fetchone()
    if not lesson_row:
        conn.close()
        return jsonify({"error": "Lesson not found"}), 404
    questions = conn.execute("""
        SELECT id, question_order, type, prompt, expected, options_json, hint, audio_text
        FROM questions WHERE lesson_id=? ORDER BY question_order
    """, (lesson_id,)).fetchall()
    result = dict(lesson_row)
    result["questions"] = []
    for q in questions:
        d = dict(q)
        d["options"] = json.loads(d.pop("options_json") or "[]")
        result["questions"].append(d)
    conn.close()
    return jsonify(result)

@app.post("/api/answer")
def answer():
    data = request.get_json(silent=True) or {}
    question_id = data.get("question_id")
    answer_text = str(data.get("answer", "")).strip()
    if not question_id:
        return jsonify({"error": "question_id is required"}), 400

    conn = connect()
    q = conn.execute("SELECT * FROM questions WHERE id=?", (question_id,)).fetchone()
    if not q:
        conn.close()
        return jsonify({"error": "Question not found"}), 404

    expected = q["expected"].strip()
    normalized = lambda s: " ".join(
        str(s).lower().replace("?", "").replace(".", "").replace("!", "").replace(",", "").split()
    )
    correct = normalized(answer_text) == normalized(expected)

    user = get_user(conn)
    hearts = user["hearts"]
    xp_gain = 10 if correct else 0
    coin_gain = 3 if correct else 0

    if not correct:
        hearts = max(0, hearts - 1)

    conn.execute("""
        UPDATE users SET xp=xp+?, coins=coins+?, hearts=? WHERE id=1
    """, (xp_gain, coin_gain, hearts))

    # Update a simple spaced-review record when this question maps to a vocabulary item.
    lang_id = user["selected_language_id"]
    vocab = conn.execute("""
        SELECT * FROM vocabulary WHERE language_id=? AND (word=? OR translation=?)
        LIMIT 1
    """, (lang_id, q["audio_text"], expected)).fetchone()
    if vocab:
        today = date.today()
        existing = conn.execute(
            "SELECT * FROM user_progress WHERE user_id=1 AND vocabulary_id=?",
            (vocab["id"],)
        ).fetchone()
        if existing:
            if correct:
                interval = min(60, max(1, existing["interval_days"] * 2))
                conn.execute("""
                    UPDATE user_progress
                    SET correct_count=correct_count+1, ease=MIN(3.2,ease+0.1),
                        interval_days=?, next_review=?
                    WHERE id=?
                """, (interval, (today + timedelta(days=interval)).isoformat(), existing["id"]))
            else:
                conn.execute("""
                    UPDATE user_progress
                    SET incorrect_count=incorrect_count+1, ease=MAX(1.3,ease-0.2),
                        interval_days=1, next_review=?
                    WHERE id=?
                """, (today.isoformat(), existing["id"]))
        else:
            interval = 2 if correct else 1
            conn.execute("""
                INSERT INTO user_progress(user_id,vocabulary_id,correct_count,incorrect_count,ease,interval_days,next_review)
                VALUES(?,?,?,?,?,?,?)
            """, (1, vocab["id"], int(correct), int(not correct), 2.5, interval,
                  (today + timedelta(days=interval)).isoformat()))

    conn.commit()
    stats = get_stats(conn, 1)
    conn.close()
    return jsonify({
        "correct": correct,
        "expected": expected,
        "xp_gained": xp_gain,
        "coins_gained": coin_gain,
        "hearts": hearts,
        "stats": stats,
        "message": "Great work!" if correct else "Not quite — review it and try again."
    })

@app.post("/api/lesson/complete")
def complete_lesson():
    data = request.get_json(silent=True) or {}
    lesson_id = int(data.get("lesson_id", 0))
    accuracy = float(data.get("accuracy", 0))
    if not lesson_id:
        return jsonify({"error": "lesson_id is required"}), 400

    conn = connect()
    lesson_row = conn.execute("SELECT xp_reward FROM lessons WHERE id=?", (lesson_id,)).fetchone()
    if not lesson_row:
        conn.close()
        return jsonify({"error": "Lesson not found"}), 404

    already = conn.execute(
        "SELECT completed FROM lesson_progress WHERE user_id=1 AND lesson_id=?",
        (lesson_id,)
    ).fetchone()

    xp_bonus = 0 if already and already["completed"] else lesson_row["xp_reward"]
    coin_bonus = 0 if already and already["completed"] else 10

    conn.execute("""
        INSERT INTO lesson_progress(user_id,lesson_id,completed,best_accuracy,attempts,last_completed_at)
        VALUES(?,?,?,?,?,?)
        ON CONFLICT(user_id,lesson_id) DO UPDATE SET
            completed=1,
            best_accuracy=MAX(best_accuracy, excluded.best_accuracy),
            attempts=lesson_progress.attempts+1,
            last_completed_at=excluded.last_completed_at
    """, (1, lesson_id, 1, accuracy, 1, datetime.utcnow().isoformat()))

    conn.execute("UPDATE users SET xp=xp+?, coins=coins+?, hearts=5 WHERE id=1", (xp_bonus, coin_bonus))
    streak = touch_streak(conn, 1)
    new_achievements = evaluate_achievements(conn, 1)
    if accuracy >= 100:
        award_achievement(conn, 1, "perfect_lesson")

    conn.commit()
    stats = get_stats(conn, 1)
    achievements = achievements_for_user(conn, 1)
    conn.close()

    return jsonify({
        "xp_gained": xp_bonus,
        "coins_gained": coin_bonus,
        "streak": streak,
        "stats": stats,
        "new_achievements": new_achievements,
        "achievements": achievements
    })

@app.get("/api/progress")
def progress():
    conn = connect()
    stats = get_stats(conn, 1)
    user = dict(get_user(conn))
    streak = conn.execute("SELECT * FROM streaks WHERE user_id=1").fetchone()
    completed = conn.execute("""
        SELECT lp.*, l.title lesson_title, u.title unit_title
        FROM lesson_progress lp
        JOIN lessons l ON l.id=lp.lesson_id
        JOIN units u ON u.id=l.unit_id
        WHERE lp.user_id=1 AND lp.completed=1
        ORDER BY lp.last_completed_at DESC LIMIT 12
    """).fetchall()
    stats["streak_history"] = json.loads(streak["history_json"] or "[]") if streak else []
    achievements = achievements_for_user(conn, 1)
    conn.close()
    return jsonify({
        "user": user,
        "stats": stats,
        "achievements": achievements,
        "recent_lessons": [dict(x) for x in completed]
    })

@app.post("/api/progress")
def update_progress():
    data = request.get_json(silent=True) or {}
    conn = connect()
    fields = []
    values = []
    if "daily_goal" in data:
        fields.append("daily_goal=?"); values.append(max(5, min(120, int(data["daily_goal"]))))
    if "sound_enabled" in data:
        fields.append("sound_enabled=?"); values.append(int(bool(data["sound_enabled"])))
    if "notifications_enabled" in data:
        fields.append("notifications_enabled=?"); values.append(int(bool(data["notifications_enabled"])))
    if "theme" in data and data["theme"] in ("dark", "light"):
        fields.append("theme=?"); values.append(data["theme"])
    if fields:
        values.append(1)
        conn.execute(f"UPDATE users SET {','.join(fields)} WHERE id=?", values)
    conn.commit()
    user = dict(get_user(conn))
    conn.close()
    return jsonify(user)

@app.get("/api/achievements")
def achievements():
    conn = connect()
    result = achievements_for_user(conn, 1)
    conn.close()
    return jsonify(result)

@app.post("/api/hearts/restore")
def restore_hearts():
    conn = connect()
    conn.execute("UPDATE users SET hearts=5, coins=MAX(0,coins-15) WHERE id=1")
    conn.commit()
    user = dict(get_user(conn))
    conn.close()
    return jsonify({"hearts": user["hearts"], "coins": user["coins"]})

@app.post("/api/reset")
def reset():
    conn = connect()
    conn.execute("DELETE FROM user_progress WHERE user_id=1")
    conn.execute("DELETE FROM lesson_progress WHERE user_id=1")
    conn.execute("DELETE FROM user_achievements WHERE user_id=1")
    conn.execute("""
        UPDATE users SET xp=0, coins=100, hearts=5, daily_goal=20,
        sound_enabled=1, notifications_enabled=1, theme='dark'
        WHERE id=1
    """)
    conn.execute("""
        UPDATE streaks SET current_streak=0,best_streak=0,last_practice_date=NULL,history_json='[]'
        WHERE user_id=1
    """)
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.get("/api/dashboard")
def dashboard():
    conn = connect()
    user = dict(get_user(conn))
    stats = get_stats(conn, 1)
    courses = conn.execute("""
        SELECT * FROM courses WHERE language_id=? ORDER BY id
    """, (user["selected_language_id"],)).fetchall()
    course = next((dict(c) for c in courses if c["level_name"] == "Beginner"), dict(courses[0]) if courses else None)
    units = []
    if course:
        units = [dict(u) for u in conn.execute(
            "SELECT * FROM units WHERE course_id=? ORDER BY unit_number", (course["id"],)
        ).fetchall()]
        for u in units:
            lessons = conn.execute("""
                SELECT l.*, COALESCE(lp.completed,0) completed
                FROM lessons l LEFT JOIN lesson_progress lp
                ON lp.lesson_id=l.id AND lp.user_id=1
                WHERE l.unit_id=? ORDER BY l.lesson_number
            """, (u["id"],)).fetchall()
            u["lessons"] = [dict(x) for x in lessons]
    ach = achievements_for_user(conn, 1)
    conn.close()
    return jsonify({
        "user": user, "stats": stats, "course": course,
        "units": units, "achievements": ach
    })

if __name__ == "__main__":
    app.run(debug=True)

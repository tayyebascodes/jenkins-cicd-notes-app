import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "notes-db"),
    "user": os.getenv("DB_USER", "notes_user"),
    "password": os.getenv("DB_PASSWORD", "notes_pass"),
    "database": os.getenv("DB_NAME", "notesdb"),
    "cursorclass": pymysql.cursors.DictCursor,
}

PAGE = """
<!doctype html>
<html>
<head><title>Notes App</title></head>
<body>
  <h1 id="heading">Notes App</h1>
  <form method="post" action="/add">
    <input type="text" id="note" name="note" placeholder="Write a note" required>
    <button type="submit" id="add-btn">Add Note</button>
  </form>
  <ul id="notes">
    {% for n in notes %}<li class="note-item">{{ n.content }}</li>{% endfor %}
  </ul>
</body>
</html>
"""


def get_conn():
    return pymysql.connect(**DB_CONFIG)


def init_db(retries=30, delay=2):
    for _ in range(retries):
        try:
            conn = get_conn()
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS notes ("
                    "id INT AUTO_INCREMENT PRIMARY KEY, "
                    "content VARCHAR(255) NOT NULL)"
                )
            conn.commit()
            conn.close()
            return
        except pymysql.MySQLError:
            time.sleep(delay)
    raise RuntimeError("Database not reachable")


@app.route("/")
def index():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT content FROM notes ORDER BY id DESC")
        notes = cur.fetchall()
    conn.close()
    return render_template_string(PAGE, notes=notes)


@app.route("/add", methods=["POST"])
def add():
    content = request.form.get("note", "").strip()
    if content:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO notes (content) VALUES (%s)", (content,))
        conn.commit()
        conn.close()
    return redirect("/")


@app.route("/health")
def health():
    return {"status": "ok"}


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

from flask import Flask, render_template, request, redirect
import string
import random
import sqlite3

# 1️⃣ Create the Flask app
app = Flask(__name__)

# 2️⃣ Database functions
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_url TEXT,
                    short_code TEXT UNIQUE
                )""")
    conn.commit()
    conn.close()

def generate_short_code():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(6))

def save_url(original_url):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    short_code = generate_short_code()
    c.execute("INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
              (original_url, short_code))
    conn.commit()
    conn.close()
    return short_code

def get_original_url(short_code):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT original_url FROM urls WHERE short_code = ?", (short_code,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# 3️⃣ Routes
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        long_url = request.form["long_url"]
        short_code = save_url(long_url)
        short_url = request.host_url + short_code
        return f"<p>Short URL: <a href='{short_url}'>{short_url}</a></p>"
    return render_template("index.html")

@app.route("/<short_code>")
def redirect_url(short_code):
    original = get_original_url(short_code)
    if original:
        return redirect(original)
    return "URL not found", 404

# 4️⃣ Run the app
if __name__ == "__main__":
    init_db()
    app.run(debug=True)

from flask import Flask, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
import requests
import sqlite3
import datetime
import os
from dotenv import load_dotenv

# Loading the environmental variables
load_dotenv()

app = Flask(__name__)

DB_PATH = "leaderboard.db"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

EAST_AFRICAN_COUNTRIES = [
    "Kenya", "Uganda", "Tanzania", "Rwanda", "Burundi", "South Sudan",
    "Ethiopia", "Somalia", "Djibouti", "Eritrea", "Sudan",
    "Seychelles", "Comoros", "Madagascar", "Mauritius"
]


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS leaderboard (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            avatar TEXT,
            country TEXT,
            contributions INTEGER,
            updated_at TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def github_search_users(country):
    url = f"https://api.github.com/search/users?q=location:{country}&per_page=50"
    headers = {"Authorization": f"Bearer {GITHUB_TOKEN}"}
    r = requests.get(url, headers=headers)
    return r.json().get("items", [])


def github_contributions(username):
    url = "https://api.github.com/graphql"
    headers = {"Authorization": f"Bearer {GITHUB_TOKEN}"}

    query = {
        "query": f"""
        query {{
          user(login: "{username}") {{
            contributionsCollection(from: "2025-01-01T00:00:00Z", to: "2025-12-31T23:59:59Z") {{
              contributionCalendar {{ totalContributions }}
            }}
            avatarUrl
          }}
        }}
        """
    }

    r = requests.post(url, json=query, headers=headers).json()

    try:
        data = r["data"]["user"]
        return data["contributionsCollection"]["contributionCalendar"]["totalContributions"], data["avatarUrl"]
    except:
        return 0, None

# -----------------------------
# Leaderboard Update Logic
# -----------------------------

def update_leaderboard():
    print("[INFO] Updating leaderboard...")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    for country in EAST_AFRICAN_COUNTRIES:
        users = github_search_users(country)

        for user in users:
            username = user["login"]
            contributions, avatar = github_contributions(username)

            c.execute(
                """
                INSERT INTO leaderboard(username, avatar, country, contributions, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (username, avatar, country, contributions, str(datetime.datetime.utcnow()))
            )

    conn.commit()
    conn.close()
    print("[INFO] Leaderboard Updated.")

# -----------------------------
# Scheduler (daily update)
# -----------------------------

scheduler = BackgroundScheduler()
scheduler.add_job(update_leaderboard, "interval", hours=24)
scheduler.start()

# -----------------------------
# Flask Routes
# -----------------------------

@app.route("/leaderboard")
def leaderboard():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT username, avatar, country, contributions, updated_at FROM leaderboard ORDER BY contributions DESC"
    )
    data = c.fetchall()
    conn.close()

    results = [
        {
            "username": row[0],
            "avatar": row[1],
            "country": row[2],
            "contributions": row[3],
            "updated_at": row[4]
        }
        for row in data
    ]

    return jsonify(results)


@app.route("/countries")
def countries():
    return jsonify(EAST_AFRICAN_COUNTRIES)


@app.route("/status")
def status():
    return jsonify({"status": "running", "last_update": str(datetime.datetime.utcnow())})


if __name__ == "__main__":
    init_db()
    update_leaderboard()  # initial run
    app.run(debug=True)



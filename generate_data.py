"""Generate reproducible, entirely fictional learner cohorts (one row per learner)."""
from __future__ import annotations
import csv
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CSV = DATA / "learners.csv"
DB = DATA / "skillforall.db"
OBSERVATION_DATE = date(2026, 12, 30)
COURSES = {
    "Making Accessible Designs": 58,
    "Social Media Content and Strategy": 150,
    "Adobe Express Crash Course": 168,
    "Ideate and Visualize Creative Ideas Using AI Tools": 197,
    "Multimedia Content Creation": 554,
    "Generative AI Content Creation": 697,
}
STATES = ["Karnataka", "Tamil Nadu", "Delhi", "Maharashtra", "Uttar Pradesh", "Rajasthan", "Bihar", "West Bengal"]
CHANNELS = ["College partner", "WhatsApp", "Social media", "Referral", "Organic search"]
FIELDS = ["learner_id", "registered_on", "state", "education", "device", "source",
          "course", "course_minutes", "enrolled_on", "started_on", "progress_pct",
          "completed_on", "issued_on", "web_attempt", "web_success", "web_error",
          "email_delivered", "feedback"]
SCHEMA = """CREATE TABLE learners (
  learner_id TEXT PRIMARY KEY, registered_on TEXT NOT NULL, state TEXT NOT NULL,
  education TEXT NOT NULL, device TEXT NOT NULL, source TEXT NOT NULL,
  course TEXT NOT NULL, course_minutes INTEGER NOT NULL, enrolled_on TEXT,
  started_on TEXT, progress_pct INTEGER NOT NULL CHECK(progress_pct BETWEEN 0 AND 100),
  completed_on TEXT, issued_on TEXT,
  web_attempt INTEGER NOT NULL CHECK(web_attempt IN (0,1)),
  web_success INTEGER NOT NULL CHECK(web_success IN (0,1)),
  web_error TEXT, email_delivered INTEGER NOT NULL CHECK(email_delivered IN (0,1)),
  feedback TEXT
)"""

def generate(n: int = 3000, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    def pick(items, weights):
        return rng.choices(items, weights=weights, k=1)[0]
    def chance(p):
        return rng.random() < p
    def advance(day, low, high):
        return day + timedelta(days=rng.randint(low, high))
    def as_text(day):
        return day.isoformat() if day else None

    rows = []
    for i in range(n):
        month = pick([7, 8, 9, 10, 11], [12, 15, 19, 24, 30])
        registered = date(2026, month, rng.randint(1, 28))
        state = pick(STATES, [20, 17, 15, 14, 13, 9, 7, 5])
        source = pick(CHANNELS, [30, 25, 23, 13, 9])
        device = pick(["Android", "Desktop", "iOS"], [65, 27, 8])
        education = pick(["School", "Undergraduate", "Postgraduate", "Other"], [24, 54, 16, 6])
        course = pick(list(COURSES), [25, 24, 16, 13, 10, 12])
        minutes = COURSES[course]
        enroll_p = {"College partner": .96, "WhatsApp": .89, "Social media": .83, "Referral": .92, "Organic search": .88}[source]
        enrolled = advance(registered, 0, 3) if chance(enroll_p) else None
        start_p = .89 if device != "Android" else .84
        started = advance(enrolled, 0, 4) if enrolled and chance(start_p) else None
        complete_p = .81 - min(minutes / 2000, .25) + (.04 if source == "College partner" else 0)
        if device == "Android":
            complete_p -= .06
        completed = advance(started, 0, 14) if started and chance(complete_p) else None
        progress = 100 if completed else rng.randint(5, 94) if started else 0
        issued = advance(completed, 0, 2) if completed and chance(.96) else None
        web_attempt = int(bool(issued and chance(.91)))
        web_success = int(bool(web_attempt and chance(.87 if device != "Android" else .79)))
        web_error = pick(["HTTP 500", "Timeout", "HTTP 503"], [65, 25, 10]) if web_attempt and not web_success else None
        email_delivered = int(bool(issued and chance(.94)))
        feedback = None
        if not started:
            feedback = pick(["Not collected", "Unclear onboarding", "Limited time", "Connectivity"], [65, 12, 15, 8])
        elif not completed:
            feedback = pick(["Not collected", "Limited time", "Connectivity", "Course difficulty"], [40, 27, 20, 13])
        else:
            feedback = pick(["Not collected", "Positive", "Connectivity"], [30, 65, 5])
        rows.append(dict(zip(FIELDS, [
            f"DEMO-{i+1:05}", registered.isoformat(), state, education, device, source,
            course, minutes, as_text(enrolled), as_text(started), progress,
            as_text(completed), as_text(issued), web_attempt, web_success, web_error,
            email_delivered, feedback
        ])))
    return rows

def write_dataset(rows: list[dict], csv_path: Path = CSV, db_path: Path = DB):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("DROP TABLE IF EXISTS learners")
        con.execute(SCHEMA)
        con.executemany(f"INSERT INTO learners VALUES ({','.join('?' for _ in FIELDS)})",
                        [tuple(row[k] for k in FIELDS) for row in rows])
        con.execute("CREATE INDEX idx_cohort ON learners(registered_on)")
        con.execute("CREATE INDEX idx_segments ON learners(state, source, course)")

if __name__ == "__main__":
    write_dataset(generate())
    print(f"Created 3,000 synthetic learner records in {CSV.name} and {DB.name}.")

"""Parameterized SQL extraction and transparent, reusable KPI calculations."""
from __future__ import annotations
import sqlite3
from pathlib import Path
import pandas as pd
from generate_data import DB

STAGES = ["Registered", "Enrolled", "Started", "Completed", "Certificate issued"]
DIMENSIONS = {"state", "source", "course", "device", "education"}
DERIVED = """
  1 AS registered,
  CASE WHEN enrolled_on IS NOT NULL THEN 1 ELSE 0 END AS enrolled,
  CASE WHEN started_on IS NOT NULL THEN 1 ELSE 0 END AS started,
  CASE WHEN completed_on IS NOT NULL THEN 1 ELSE 0 END AS completed,
  CASE WHEN issued_on IS NOT NULL THEN 1 ELSE 0 END AS issued,
  CASE WHEN web_attempt = 1 AND web_success = 0 THEN 1 ELSE 0 END AS web_failed,
  CASE WHEN web_success = 1 OR email_delivered = 1 THEN 1 ELSE 0 END AS delivered,
  CASE WHEN web_attempt = 1 AND web_success = 0 AND email_delivered = 1 THEN 1 ELSE 0 END AS rescued_by_email
"""

def load_cohort(*, db: Path = DB, start=None, end=None, filters=None) -> pd.DataFrame:
    clauses, args = [], []
    if start:
        clauses.append("registered_on >= ?")
        args.append(str(start))
    if end:
        clauses.append("registered_on <= ?")
        args.append(str(end))
    for col, choices in (filters or {}).items():
        if col not in DIMENSIONS:
            raise ValueError(f"Unsupported dimension: {col}")
        if choices:
            clauses.append(f"{col} IN ({','.join('?' for _ in choices)})")
            args.extend(choices)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    con = sqlite3.connect(db)
    try:
        query = "SELECT *, " + DERIVED + " FROM learners" + where
        return pd.read_sql_query(query, con, params=args)
    finally:
        con.close()
def pct(n, d):
    return round(100 * n / d, 1) if d else 0.0

def metrics(df):
    keys = ["registered", "enrolled", "started", "completed", "issued", "web_attempt",
            "web_success", "web_failed", "email_delivered", "delivered", "rescued_by_email"]
    m = {key: int(df[key].sum()) for key in keys}
    m.update(completion_rate=pct(m["completed"], m["registered"]),
             learner_completion_rate=pct(m["completed"], m["started"]),
             certification_rate=pct(m["issued"], m["completed"]),
             web_failure_rate=pct(m["web_failed"], m["web_attempt"]),
             delivery_rate=pct(m["delivered"], m["issued"]))
    return m

def funnel(df):
    m = metrics(df)
    counts = [m[key] for key in ["registered", "enrolled", "started", "completed", "issued"]]
    return pd.DataFrame({"Stage": STAGES, "Learners": counts,
        "Of registrations (%)": [pct(v, counts[0]) for v in counts],
        "Conversion from previous (%)": [100.0 if counts[0] else 0.0] + [pct(c, p) for p, c in zip(counts, counts[1:])],
        "Not progressed": [0] + [p-c for p,c in zip(counts,counts[1:])]})

def segment(df, dimension):
    if dimension not in DIMENSIONS:
        raise ValueError("Unsupported dimension")
    result = df.groupby(dimension, sort=False)[["registered", "started", "completed", "issued", "delivered"]].sum().reset_index()
    result["Completion (%)"] = [pct(n, d) for n,d in zip(result.completed, result.registered)]
    result["Start-to-complete (%)"] = [pct(n,d) for n,d in zip(result.completed,result.started)]
    return result.sort_values("registered", ascending=False).reset_index(drop=True)

def monthly(df):
    result = df.assign(Cohort=df["registered_on"].str[:7]).groupby("Cohort")[["registered","started","completed","issued"]].sum().reset_index()
    return result

def recommendations(df):
    m = metrics(df)
    if not m["registered"]:
        return ["No learners match the selected filters."]
    f = funnel(df).iloc[1:].sort_values("Not progressed", ascending=False)
    top = f.iloc[0]
    advice = [f"Investigate the largest absolute funnel gap: {top['Stage'].lower()} ({int(top['Not progressed']):,} learners did not reach this stage). Check onboarding, progress reminders and learner feedback before testing changes."]
    eligible = segment(df, "course").query("registered >= 30")
    if len(eligible):
        weak = eligible.sort_values("Completion (%)").iloc[0]
        advice.append(f"Prioritise a review of {weak['course']}: {weak['Completion (%)']:.1f}% registration-to-completion among {int(weak.registered):,} learners. Test shorter learning chunks or reminders; this association does not prove a cause.")
    if m["web_failed"]:
        advice.append(f"Review {m['web_failed']:,} unsuccessful website certificate attempts. Email was delivered to {m['rescued_by_email']:,} of these learners. Monitor errors and retry delivery, without treating website failure as a failure to issue a certificate.")
    channels = segment(df, "source").query("registered >= 30")
    if len(channels):
        best = channels.sort_values("Completion (%)", ascending=False).iloc[0]
        advice.append(f"Consider testing additional outreach through {best['source']} ({best['Completion (%)']:.1f}% completion). Collect impressions, spend and reach denominators before judging campaign efficiency.")
    return advice

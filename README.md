# Skill for All — Student Impact Analytics

An independent data analytics prototype for the Ladli Foundation internship assignment, prepared for Harini Sri K B.

**Important:** All student-level records, outcomes, trends and recommendations in this project are synthetic. This is not an official Skill for All dashboard, and it is not connected to Ladli Foundation's database.

## Objective

Demonstrate how a digital education initiative could measure registrations, course participation, outreach, course completion, certification and certificate accessibility. The analysis is intentionally descriptive and transparent; it does not use an AI model or claim actual program results.

## Features

- Filter learners by registration cohort dates, state, course interest, outreach channel and device.
- Monitor registration, enrolment, course initiation, completion and certificate issuance through a cohort funnel.
- Compare monthly cohort outcomes, outreach sources, states, courses and devices.
- Inspect progress gaps and simulated feedback.
- Distinguish certificate issuance, website download errors and successful email delivery.
- Download selected synthetic records and KPI summaries as CSV.
- View data tables alongside visual charts for accessibility and auditability.
- Use a polished, responsive dashboard layout with a branded hero, learner-journey visual, cohort summary, refined KPI cards and consistent chart styling.

## Run on Windows using VS Code

Extract the ZIP, open the extracted `skill-for-all-impact-analytics` folder in VS Code, then open **Terminal → New Terminal**.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 if the browser does not open automatically. Stop with Ctrl+C. This method does not require PowerShell activation, API keys, a database server or paid services.

The bundled database and CSV already contain 3,000 generated rows. To regenerate them:
```powershell
.\.venv\Scripts\python.exe generate_data.py
```

To run tests:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tested with Python 3.12, Streamlit 1.69, Pandas 2.2.3 and Plotly 7.3.

## Structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard and Plotly charts |
| `generate_data.py` | Deterministic Python generation of fictional records |
| `analytics.py` | SQLite extraction, parameterized filters, Pandas KPIs |
| `data/learners.csv` | Synthetic data for independent review |
| `data/skillforall.db` | SQLite table indexed by cohort and dimensions |
| `tests/` | Data validation and dashboard smoke tests |
| `DATA_DICTIONARY.md` | Data definitions and limitations |
| `DEMO_GUIDE.md` | Short project explanation and interview prep |

## Example findings from the synthetic dataset (seed 42)

| Metric | Result | Denominator |
|---|---:|---|
| Registrations | 3,000 | Unique synthetic learners |
| Enrolled | 2,681 | Registrations |
| Started | 2,332 | Enrolled |
| Completed | 1,546 | Started |
| Certificates issued | 1,481 | Completed |
| Registration-to-completion | 51.5% | 3,000 registrations |
| Start-to-completion | 66.3% | 2,332 starters |
| Issuance rate | 95.8% | 1,546 completions |
| Failed web attempts | 238 / 1,348 (17.7%) | Web attempts |
| Delivered by at least one channel | 1,455 / 1,481 (98.2%) | Certificates issued |
| Email fallback | 219 | Learners with failed web attempt |

These results are *illustrations*, not foundation statistics. The largest stage gap is 786 learners between course start and completion. A real team would validate possible explanations with actual event logs, course lengths and optional feedback before intervention. College partner registrations show 57.0% completion in this simulation; that is not proof of causal effectiveness, and campaign reach/spend denominators are not available.

The author's own platform experience included an HTTP 500 web certificate download error, followed by successful email delivery. No document identifiers or personal certificate details are embedded in the dataset.

## GitHub (after running and reviewing)

Create a new empty public repository, for example `skill-for-all-impact-analytics`, using your GitHub account. In the VS Code terminal, from the project folder:

```powershell
git init
git add .
git commit -m "Build Skill for All student impact analytics prototype"
git branch -M main
git remote add origin https://github.com/harinisrikb/skill-for-all-impact-analytics.git
git push -u origin main
```

If your repository uses another name, replace the remote URL with the actual URL from GitHub. Do not include your certificates, private information or API keys in the public repository.

Optional: after publishing, deploy the repo through Streamlit Community Cloud with main file `app.py`. The app also works locally without deployment. Verify the repo or live link before adding it to the assignment.

## Future production improvements

- Replace the synthetic table with consent-based, anonymized platform data.
- Model learner identity and multiple course enrolments in normalized tables; add event-level records and certificate retry logs.
- Compare cohorts of equal maturity.
- Collect valid outreach denominators such as delivered messages, campaign reach and spend, plus referral attribution windows.
- Add monitoring alerts, access control and aggregated reporting.
- Test accessibility with users and assistive technology; the prototype provides readable labels, consistent contrast and companion tables but has not undergone a formal accessibility audit.

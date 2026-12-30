# Data dictionary and assumptions

Observation cutoff: 30 December 2026. One row per fictional learner (3,000 records). Registration cohorts span July–November 2026. Dates use ISO 8601, and blank date fields mean a stage was not reached by the cutoff.

| Column | Meaning |
|---|---|
| learner_id | Generated anonymous demo identifier |
| registered_on | Cohort registration date |
| state | Simulated Indian state |
| education | Simulated education group |
| device | Simulated primary learning device |
| source | Simulated attributed outreach channel |
| course | Primary course interest recorded at registration, not necessarily enrolled |
| course_minutes | Listed course duration in minutes |
| enrolled_on | Enrolment date |
| started_on | First learning date |
| progress_pct | Synthetic observed course progress; 100 when completed |
| completed_on | Completion date |
| issued_on | Certificate issuance date |
| web_attempt | 1 if one website download attempt recorded, otherwise 0 |
| web_success | 1 if that web attempt succeeded |
| web_error | Simulated error category for unsuccessful attempts |
| email_delivered | 1 if certificate delivery by email recorded |
| feedback | Simulated optional feedback category, including Not collected |

Derived indicators: registered, enrolled, started, completed, issued, web_failed, delivered, rescued_by_email. Delivery is a logical OR of web success and recorded email delivery, so a learner is never counted twice. At most one recorded download attempt per learner is simulated. Email delivery indicates recorded delivery, not proof the email was read.

Rates use explicit denominators. The dashboard's main completion rate is completions / all cohort registrations; the stage conversion for completion is completions / starters. Stage gaps are learners who have not progressed at the observation date, not confirmed permanent dropouts. Rate calculations return 0 for empty groups in the helper; certificate rate cards show N/A when their denominator is zero. The dashboard suppresses empty cohort displays.

Synthetic data is generated with deliberate variation across course durations, outreach channels and devices for demonstration; no population characteristics or institutional performance should be inferred. No personally identifying data is included.

# Interview and demonstration guide

## 60-second explanation

"I prepared an independent Skill for All analytics prototype using Python, SQLite, Pandas, Streamlit and Plotly. Since I don't have access to the foundation's internal database, I used 3,000 reproducible synthetic learner records and labelled all findings as simulated. The dashboard tracks registrations, course starts, completions and certificates. I used parameterized SQL filters and Pandas to calculate rates. I also compared outreach channels, course performance and regional participation. One feature inspired by my actual course experience is certificate reliability: I tracked website download failures and email delivery separately, because I received my certificate by email despite a website error. The prototype shows how the organisation could identify gaps and use reliable data to prioritise improvements."

Review every module before presenting, and explain the calculations in your own words.

## Live demo

1. Run the project and open the dashboard. Explain the synthetic-data notice.
2. Read the KPI cards. Open the funnel data table and explain the 786 learners who started but had not completed in the simulation.
3. Filter to Karnataka or choose a course. Observe that all figures update.
4. Open Outreach & regions. Explain the difference between attributed registration numbers and campaign conversion rates. Actual campaign reach and spend are needed to evaluate efficiency.
5. Open Learning progress. Compare course performance and discuss feedback.
6. Open Certification. Explain the difference between certificate issued and actually delivered, and the logic of the email fallback.
7. Open Methodology & export and download the filtered CSV/KPI summary.

## Quick viva questions

**Why SQL?** To retrieve data using structured filters safely and efficiently from the SQLite database.

**Why Pandas?** To process, aggregate and compare extracted records.

**Why Streamlit?** To present an interactive Python dashboard quickly.

**What is a funnel?** The sequence of nested learner stages, allowing comparison of the number reaching each stage.

**What is the completion rate?** Completed learners / registered learners × 100. Start-to-completion uses learners who started as the denominator.

**Are the results actual Ladli Foundation metrics?** No, they are synthetic demonstration results.

**How would you use actual data?** With authorized data access, consent, a validated learner/enrolment data model, stage event logs, reliable attribution, secure storage and anonymized reporting.

**What is the difference between HTTP 500 and failed certification?** A web-download server error does not necessarily mean a certificate was not issued; successful email delivery can resolve the issue.

**Does a lower completion rate prove course difficulty?** No. It indicates a pattern to investigate. Other factors and cohort differences may explain it.

## Submission form: supplementary Question 6

After running and reviewing the project, use this as a basis for a short answer (replace the placeholder only after publishing a real accessible link):

"As a supplementary contribution, I prepared an independent Student Impact Analytics prototype for the Skill for All initiative using Python, SQLite, Pandas, Streamlit and Plotly. The dashboard analyses registrations, course progress, student participation, regional and outreach patterns, and certificate issuance and delivery. It includes interactive filters, conversion metrics, data export and data-driven recommendations. The project uses 3,000 clearly labelled synthetic student records, not actual foundation data. I also included separate monitoring for web certificate download failures and email delivery based on an issue I experienced on the platform. The prototype demonstrates how the proposed analytics workflow could be implemented once authorised program data is available.

Project link: [verified GitHub or deployed dashboard URL]

I have included this as additional supporting work because the Data Analytics assignment provided five questions, while the form includes a mandatory sixth field."

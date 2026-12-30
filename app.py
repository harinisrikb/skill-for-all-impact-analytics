"""Skill for All Student Impact Analytics — independent synthetic-data prototype."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import load_cohort, metrics, funnel, segment, monthly, recommendations
from generate_data import DB, generate, write_dataset, OBSERVATION_DATE

st.set_page_config(page_title="Skill for All | Impact Analytics", page_icon="📊", layout="wide")
st.markdown("""

<style>
:root {
  --ink: #edf4ff;
  --muted: #9aacc7;
  --teal: #2dd4bf;
  --blue: #60a5fa;
  --purple: #a78bfa;
  --amber: #fbbf24;
  --line: #263a58;
  --surface: #111d32;
  --surface-2: #0d1729;
}
html, body, [class*="css"] { color: var(--ink); }
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse at 78% 0%, rgba(20, 111, 119, .15), transparent 34%),
    radial-gradient(ellipse at 5% 18%, rgba(92, 70, 190, .10), transparent 30%),
    linear-gradient(180deg, #080f1d 0%, #0b1425 52%, #0a1220 100%);
  color: var(--ink);
}
[data-testid="stHeader"] { background: rgba(8,15,29,.75); }
[data-testid="stToolbar"] { background: transparent; }
.block-container {
  padding-top: 1.45rem;
  padding-bottom: 3rem;
  max-width: 1500px;
}
h1, h2, h3, h4 { color: #edf4ff; letter-spacing: -0.025em; }
h2 { font-size: 1.45rem !important; font-weight: 780 !important; }
h3 { font-size: 1.15rem !important; font-weight: 720 !important; }
p, label, .stCaption, [data-testid="stCaptionContainer"] { color: var(--muted); }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0b1527 0%, #0a1220 100%);
  border-right: 1px solid #243650;
}
[data-testid="stSidebar"] .block-container { padding-top: 1.35rem; }
[data-testid="stSidebar"] h3 { margin-top: 1.2rem; color: #e7f0ff; }
.sidebar-brand {
  display: flex; align-items: center; gap: 12px;
  padding: 5px 0 17px;
}
.sidebar-mark {
  display: grid; place-items: center; width: 46px; height: 46px;
  border-radius: 14px; background: linear-gradient(135deg, #16b8a4, #4f46e5);
  color: white; font-size: 15px; font-weight: 900; letter-spacing: -1px;
  box-shadow: 0 0 24px rgba(45,212,191,.18);
}
.sidebar-name { color: #f0f6ff; font-size: 1.05rem; font-weight: 850; line-height: 1.2; }
.sidebar-sub { color: #8296b4; font-size: .68rem; letter-spacing: .11em; font-weight: 750; margin-top: 4px; }
.hero-panel {
  background:
    radial-gradient(circle at 95% 8%, rgba(167,139,250,.19), transparent 25%),
    linear-gradient(120deg, #101b33 0%, #132b45 58%, #0d4c50 120%);
  color: #f8fcff; border: 1px solid rgba(117,160,205,.18);
  border-radius: 25px; padding: 30px 34px 31px;
  margin: 0 0 20px; box-shadow: 0 18px 42px rgba(0,0,0,.27);
  overflow: hidden; position: relative;
}
.hero-panel:after {
  content: ""; position: absolute; width: 310px; height: 310px; border-radius: 50%;
  border: 1px solid rgba(160,220,255,.10); right: -90px; top: -130px;
  box-shadow: 0 0 0 35px rgba(255,255,255,.025), 0 0 0 70px rgba(255,255,255,.018);
}
.hero-grid { display: grid; grid-template-columns: minmax(0,1.6fr) minmax(220px,.7fr); gap: 28px; align-items: center; }
.hero-kicker { color: #73e8d3; font-size: .72rem; letter-spacing: .15em; font-weight: 850; margin-bottom: 12px; }
.hero-panel h1 { color: #ffffff; font-size: clamp(1.8rem, 3.3vw, 2.75rem) !important; line-height: 1.12; margin: 0 0 13px; font-weight: 900; }
.hero-highlight { display: block; color: #76e8d6; text-shadow: 0 0 22px rgba(45,212,191,.10); }
.hero-panel p { color: #c2d4e9; font-size: 1rem; line-height: 1.65; max-width: 690px; margin: 0 0 18px; }
.hero-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.hero-tags span { font-size: .76rem; color: #dceeff; border: 1px solid rgba(130,180,220,.25); background: rgba(255,255,255,.055); border-radius: 999px; padding: 6px 11px; }
.hero-path { background: rgba(5,13,26,.35); border: 1px solid rgba(140,195,230,.20); border-radius: 18px; padding: 16px 18px; position: relative; z-index: 1; backdrop-filter: blur(8px); }
.path-title { color: #77e7d5; font-size: .68rem; font-weight: 850; letter-spacing: .12em; margin-bottom: 10px; }
.path-step { display: flex; align-items: center; gap: 10px; color: #eef7ff; font-size: .85rem; padding: 7px 0; }
.path-num { display: grid; place-items: center; width: 25px; height: 25px; border-radius: 8px; background: rgba(45,212,191,.14); border: 1px solid rgba(45,212,191,.16); color: #73e8d3; font-size: .7rem; font-weight: 850; }
.demo-banner {
  display: flex; gap: 12px; align-items: center; background: #211b16;
  border: 1px solid #59462c; border-radius: 14px; padding: 13px 16px;
  color: #f0d9a8; margin: 0 0 16px; font-size: .88rem;
}
.demo-label { flex: 0 0 auto; color: #ffd47a; font-size: .69rem; letter-spacing: .09em; font-weight: 900; background: #3a2b18; border: 1px solid #59462c; border-radius: 8px; padding: 5px 8px; }
.cohort-strip {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
  background: #111d32; border: 1px solid #263a58; border-radius: 14px;
  padding: 12px 16px; margin: 0 0 17px; color: #aabbd3; font-size: .88rem;
}
.cohort-strip strong { color: #edf4ff; }
.cohort-chip { color: #6ee7d2; background: rgba(45,212,191,.11); border: 1px solid rgba(45,212,191,.15); border-radius: 999px; padding: 5px 10px; font-size: .72rem; font-weight: 850; }
div[data-testid="stMetric"] {
  background:
    radial-gradient(circle at 100% 0%, rgba(96,165,250,.10), transparent 38%),
    linear-gradient(180deg, #14223a 0%, #101b2e 100%);
  border: 1px solid #2a405f; border-radius: 17px; padding: 18px 19px;
  min-height: 118px; box-shadow: 0 8px 22px rgba(0,0,0,.20);
  position: relative; overflow: hidden;
}
div[data-testid="stMetric"]:before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 4px;
  background: linear-gradient(90deg, #2dd4bf, #60a5fa, #a78bfa);
}
div[data-testid="stMetricLabel"] p { font-size: .82rem; font-weight: 760; color: #a8bad2; }
div[data-testid="stMetricValue"] div { color: #f2f7ff; font-size: 2.15rem; font-weight: 850; letter-spacing: -.04em; }
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 7px; border-bottom: 1px solid #263a58; }
[data-testid="stTabs"] [data-baseweb="tab"] { color: #9aacc7; font-weight: 750; padding: 12px 15px; }
[data-testid="stTabs"] [aria-selected="true"] { color: #66e2cf !important; border-bottom-color: #2dd4bf !important; }
[data-testid="stPlotlyChart"] { background: #111d32; border: 1px solid #263a58; border-radius: 16px; padding: 8px 8px 0; box-shadow: 0 8px 22px rgba(0,0,0,.17); }
[data-testid="stDataFrame"] { border: 1px solid #263a58; border-radius: 12px; overflow: hidden; }
[data-testid="stAlert"] { border-radius: 13px; background: #17263b; border-color: #304763; }
.stButton > button, .stDownloadButton > button {
  border-radius: 11px; font-weight: 750; border: 1px solid #304763;
  background: #15243a; color: #e8f2ff;
}
.stButton > button:hover, .stDownloadButton > button:hover { border-color: #2dd4bf; color: #70e8d5; background: #172b40; }
[data-baseweb="select"] > div, [data-testid="stDateInput"] input, [data-testid="stTextInput"] input {
  background: #111d32 !important; color: #edf4ff !important; border-color: #304763 !important;
}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] { background: #132139 !important; color: #edf4ff !important; }
[data-baseweb="menu"] *, [role="option"] * { color: #edf4ff !important; }
input, textarea { color: #edf4ff !important; }
hr { border-color: #263a58; }
footer { visibility: hidden; }
@media (max-width: 900px) {
  .hero-grid { grid-template-columns: 1fr; }
  .hero-path { display: none; }
  .hero-panel { padding: 24px 22px; border-radius: 19px; }
  .demo-banner { align-items: flex-start; flex-direction: column; gap: 7px; }
}
</style>
""", unsafe_allow_html=True)

TEAL = "#2DD4BF"
BLUE = "#60A5FA"
ORANGE = "#FBBF24"
GREY = "#A3B5CC"
PURPLE = "#A78BFA"
COLORS = [TEAL, BLUE, ORANGE, PURPLE]

def chart(fig, key, height=350):
    fig.update_layout(height=height, margin=dict(l=10, r=22, t=22, b=12),
        font=dict(size=13, color="#DCE8F8"), paper_bgcolor="#111D32", plot_bgcolor="#111D32",
        legend=dict(orientation="h", y=1.06, x=0, font=dict(color="#B7C8DF")),
        hoverlabel=dict(bgcolor="#1B2B44", font_color="#F1F6FF"))
    fig.update_xaxes(showgrid=True, gridcolor="#263A58", zeroline=False, color="#9AACC7")
    fig.update_yaxes(showgrid=False, zeroline=False, color="#9AACC7")
    st.plotly_chart(fig, width="stretch", key=key, config={"displaylogo": False})

def table(df):
    st.dataframe(df, width="stretch", hide_index=True)

def bar_rate(frame, group, key):
    frame = frame.sort_values("Completion (%)", ascending=True)
    fig = px.bar(frame, x="Completion (%)", y=group, orientation="h",
        text=frame["Completion (%)"].map(lambda x: f"{x:.1f}%"),
        hover_data={"registered":True,"completed":True,"Completion (%)":":.1f"},
        color_discrete_sequence=[TEAL])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0,110], title="Completion / registrations (%)", ticksuffix="%")
    fig.update_yaxes(title=None)
    chart(fig, key, max(320, len(frame)*46 + 90))

if not DB.exists():
    write_dataset(generate())
all_data = load_cohort()
min_date = pd.to_datetime(all_data.registered_on.min()).date()
max_date = pd.to_datetime(all_data.registered_on.max()).date()

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
      <div class="sidebar-mark">SA</div>
      <div>
        <div class="sidebar-name">Impact Analytics</div>
        <div class="sidebar-sub">STUDENT OUTCOMES · DEMO</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("### Cohort filters")
    dates = st.date_input("Registration cohort", value=(min_date,max_date), min_value=min_date, max_value=max_date)
    filters = {}
    for col, label in [("state","State"), ("course","Course interest"), ("source","Outreach channel"), ("device","Device")]:
        filters[col] = st.multiselect(label, sorted(all_data[col].unique()), placeholder="All")
    st.divider()
    st.caption("Empty selections include all values. Cohort dates refer to registration, not event dates.")
    st.caption("Observation cutoff: 30 December 2026")

if isinstance(dates, (tuple,list)) and len(dates)==2:
    start_date,end_date = dates
else:
    st.info("Select both the start and end of the registration date range.")
    st.stop()
df = load_cohort(start=start_date,end=end_date,filters=filters)
m = metrics(df)

st.markdown("""
<section class="hero-panel">
  <div class="hero-grid">
    <div>
      <div class="hero-kicker">PORTFOLIO ANALYTICS · 2026</div>
      <h1>Skill for All <span class="hero-highlight">Student Impact Analytics</span></h1>
      <p>Explore the learner journey from registration to course completion and certificate delivery. Use cohort filters to compare outreach, participation and learning outcomes.</p>
      <div class="hero-tags">
        <span>Python · Pandas</span><span>SQLite</span><span>Plotly dashboard</span><span>Built by Harini Sri K B</span>
      </div>
    </div>
    <div class="hero-path">
      <div class="path-title">LEARNER JOURNEY</div>
      <div class="path-step"><span class="path-num">01</span>Registration & enrolment</div>
      <div class="path-step"><span class="path-num">02</span>Learning activity</div>
      <div class="path-step"><span class="path-num">03</span>Course completion</div>
      <div class="path-step"><span class="path-num">04</span>Certificate delivery</div>
    </div>
  </div>
</section>
""", unsafe_allow_html=True)
st.markdown("""
<div class="demo-banner">
  <span class="demo-label">SYNTHETIC DEMO</span>
  <span>All learner records, outcomes and recommendations are fictional. This is an independent portfolio prototype, not an official Ladli Foundation dashboard.</span>
</div>
""", unsafe_allow_html=True)
st.markdown(f"""
<div class="cohort-strip">
  <span><strong>Selected cohort</strong> &nbsp; {start_date.strftime('%d %b %Y')} – {end_date.strftime('%d %b %Y')} &nbsp;·&nbsp; <strong>{m['registered']:,} learners</strong></span>
  <span class="cohort-chip">OBSERVED THROUGH 30 DEC 2026</span>
</div>
""", unsafe_allow_html=True)
if df.empty:
    st.warning("No learners match these filters. Change the date range or clear one or more filters.")
    st.stop()

k = st.columns(4)
k[0].metric("Registrations", f"{m['registered']:,}", help="Unique fictional learners in the registration cohort")
k[1].metric("Course completions", f"{m['completed']:,}", help=f"{m['completion_rate']:.1f}% of registrations")
k[2].metric("Certificates issued", f"{m['issued']:,}", help=f"{m['certification_rate']:.1f}% of completions")
k[3].metric("Completion rate", f"{m['completion_rate']:.1f}%", help="Completed learners / registered learners")
st.write("")

overview, outreach, learning, certs, methodology = st.tabs(
    ["Overview", "Outreach & regions", "Learning progress", "Certification", "Methodology & export"]
)

with overview:
    left,right = st.columns([1,1])
    with left:
        st.subheader("Learner journey")
        st.caption("One learner per stage; counts are cumulative and nested.")
        f = funnel(df)
        fig = go.Figure(go.Bar(y=f["Stage"], x=f["Learners"], orientation="h",
            marker_color=[BLUE, BLUE, TEAL, TEAL, PURPLE],
            text=[f"{n:,} · {p:.1f}%" for n,p in zip(f["Learners"], f["Of registrations (%)"])],
            textposition="auto", customdata=f["Conversion from previous (%)"],
            hovertemplate="%{y}: %{x:,}<br>Previous-stage conversion: %{customdata:.1f}%<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(title="Learners", rangemode="tozero")
        chart(fig, "funnel")
        with st.expander("Funnel data and stage conversions"):
            table(f)
    with right:
        st.subheader("Registration cohort trends")
        st.caption("Outcomes credited to registration month, through 30 Dec 2026.")
        trend = monthly(df)
        fig = px.line(trend, x="Cohort", y=["registered", "started", "completed", "issued"],
                      markers=True, color_discrete_sequence=COLORS, labels={"value":"Learners","variable":"Stage"})
        fig.update_xaxes(type="category", title=None)
        chart(fig, "monthly")
        with st.expander("Monthly trend data"):
            table(trend)
    st.subheader("Recommended next actions")
    for item in recommendations(df):
        st.write("• " + item)
    st.caption("Recommendations illustrate an analysis workflow. Validate their assumptions against actual program data.")

with outreach:
    st.subheader("Channel performance")
    st.caption("Attributed registration volume and downstream learning outcomes; not impressions-to-registration conversion.")
    sources = segment(df,"source")
    col1,col2 = st.columns(2)
    with col1:
        fig=px.bar(sources, x="source", y=["registered","completed"], barmode="group",
                   color_discrete_sequence=[BLUE,TEAL], labels={"source":"Channel","value":"Learners","variable":"Stage"})
        fig.update_xaxes(showgrid=False, title=None, tickangle=-18)
        chart(fig,"channel-volume")
    with col2:
        bar_rate(sources,"source","channel-rate")
    table(sources.rename(columns={"source":"Outreach channel"}))
    st.subheader("Regional participation")
    states = segment(df,"state")
    a,b = st.columns(2)
    with a:
        fig=px.bar(states.sort_values("registered"), x="registered", y="state", orientation="h", text="registered",
                   color_discrete_sequence=[BLUE], labels={"registered":"Registrations","state":"State"})
        fig.update_traces(textposition="auto")
        fig.update_yaxes(title=None)
        chart(fig,"state-volume",430)
    with b:
        bar_rate(states,"state","state-rate")
    table(states.rename(columns={"state":"State"}))
    st.caption("Low registration counts do not prove low reach: regional student population and campaign coverage are not available.")

with learning:
    st.subheader("Course performance")
    st.caption("Rate denominator is all registered learners associated with their selected course interest.")
    courses = segment(df,"course")
    bar_rate(courses,"course","course-rate")
    table(courses.rename(columns={"course":"Course interest"}))
    st.subheader("Learning barriers")
    a,b = st.columns(2)
    with a:
        devices = segment(df,"device")
        bar_rate(devices,"device","device-rate")
        table(devices.rename(columns={"device":"Device"}))
    with b:
        incomplete = df[df.completed == 0]
        feedback = incomplete.feedback.value_counts().rename_axis("Feedback").reset_index(name="Learners")
        if not feedback.empty:
            fig=px.bar(feedback.sort_values("Learners"), x="Learners", y="Feedback", orientation="h",
                       text="Learners", color_discrete_sequence=[BLUE])
            fig.update_yaxes(title=None)
            chart(fig,"barriers")
            table(feedback)
        else:
            st.write("No incomplete learners in the selected cohort.")
    st.caption("Simulated feedback categories are not verified reasons for drop-off. Incomplete means not completed by the observation cutoff.")

with certs:
    st.subheader("Certificate delivery & reliability")
    st.caption("Issuance, web download attempts and email delivery are measured separately.")
    a,b,c,d=st.columns(4)
    a.metric("Issued / completed", f"{m['certification_rate']:.1f}%" if m["completed"] else "N/A")
    b.metric("Failed web attempts", f"{m['web_failed']:,}")
    c.metric("Web failure rate", f"{m['web_failure_rate']:.1f}%" if m["web_attempt"] else "N/A", help="Failed / attempted web downloads")
    d.metric("Delivery success", f"{m['delivery_rate']:.1f}%" if m["issued"] else "N/A", help="Web download OR email delivered, divided by certificates issued")
    a,b=st.columns(2)
    with a:
        st.markdown("**Web attempt outcomes**")
        counts=pd.DataFrame({"Outcome":["Successful","Failed","No attempt"],"Learners":[m["web_success"],m["web_failed"],m["issued"]-m["web_attempt"]]})
        fig=px.bar(counts,x="Learners",y="Outcome",orientation="h",text="Learners",
                   color="Outcome",color_discrete_map={"Successful":TEAL,"Failed":ORANGE,"No attempt":GREY})
        fig.update_layout(showlegend=False)
        fig.update_traces(textposition="auto")
        chart(fig,"web-status")
        table(counts)
    with b:
        st.markdown("**Simulated error categories**")
        errors=df[df.web_failed==1].web_error.value_counts().rename_axis("Error").reset_index(name="Learners")
        if errors.empty:
            st.write("No recorded web download errors for this cohort.")
        else:
            fig=px.bar(errors,x="Learners",y="Error",orientation="h",text="Learners",color_discrete_sequence=[ORANGE])
            chart(fig,"error-type")
            table(errors)
    st.markdown("**Email fallback**")
    st.write(f"{m['rescued_by_email']:,} of {m['web_failed']:,} learners with an unsuccessful web attempt received a certificate via email.")
    st.write(f"{m['issued']-m['delivered']:,} issued certificates had neither a successful website download nor recorded email delivery.")
    st.caption("Case motivating this metric: during the author's real course, the web download returned HTTP 500, while the certificate arrived by email. No personal certificate data is included here.")

with methodology:
    st.subheader("Data and KPI definitions")
    st.write("3,000 fully synthetic learner records, generated with a fixed random seed. Each row represents one registered learner and one primary course interest. All cohorts register during July–November 2026; outcomes are observed through 30 December 2026.")
    definitions = pd.DataFrame([
        ("Registration-to-completion","Completed / registered"),
        ("Start-to-complete","Completed / started"),
        ("Certification rate","Certificates issued / completed"),
        ("Website download failure","Failed web attempts / web attempts"),
        ("Certificate delivery success","Issued with web success OR email delivered / issued"),
        ("Stage gap","Previous-stage count minus next-stage count"),
    ],columns=["Metric","Definition"])
    table(definitions)
    st.markdown("**Limitations**")
    st.write("No actual program statistics, identities, campaign spend or impression data are used. Records contain one primary course and at most one recorded download attempt per learner. Rates are descriptive, not causal. Group rates with small denominators are unstable; suggested channel and course actions require 30+ registrations. Zero denominators are shown as N/A for certificate metrics.")
    st.write("Real implementation: collect consent-based registration records and event timestamps, validate missing IDs and duplicates, use secure role-based SQL access, and reconcile certificate issue, delivery and retry logs.")
    st.markdown("**Export selected data**")
    st.download_button("Download filtered learner CSV", df.to_csv(index=False).encode("utf-8"), "filtered_synthetic_learners.csv", "text/csv")
    summary=pd.DataFrame([{"cohort_start":str(start_date),"cohort_end":str(end_date),**m}])
    st.download_button("Download KPI summary CSV", summary.to_csv(index=False).encode("utf-8"),"synthetic_kpi_summary.csv","text/csv")
    with st.expander("Preview filtered records"):
        table(df.head(30))

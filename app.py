
"""Is Your Health Really Your Choice?"""
from pathlib import Path
 
import pandas as pd
import pyreadstat
import numpy as np
import plotly.express as px
import streamlit as st
 
import statsmodels.api as sm
from scipy.stats import t as student_t
 
st.set_page_config(
    page_title="Is Your Health Really Your Choice?",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)
 
# ---- Color system (matches the poster: olive + terracotta) -------------
# Circumstances are olive green, lifestyle is terracotta. Outcomes use a
# separate eucalyptus / sand pair so they are never confused with a side.
CIRCUMSTANCE = "#8C9B52"   # olive: circumstance factors
CIRC_DARK = "#4F5E22"
CIRC_SOFT = "#E2E5C8"
LIFESTYLE = "#D2805F"      # terracotta: lifestyle factors
LIFE_DARK = "#9E4527"
LIFE_SOFT = "#F4DACB"
HEALTHY = "#6F9A88"        # eucalyptus: healthy outcomes
NOT_HEALTHY = "#D8C29B"    # sand: not healthy outcomes
COMBINED = "#5C6B2E"       # deep olive: both together
MENTAL = "#8A9C9A"         # sage grey: mental health days
INK = "#33352A"
MUTED = "#8A8A76"
# Self-rated health, best to worst (eucalyptus -> sand -> clay)
HEALTH_SCALE = {
    "Excellent": "#5E8B78",
    "Very good": "#8DB09F",
    "Good": "#C4D3BC",
    "Fair": "#E2C99B",
    "Poor": "#C98E6C",
}
CHART_FONT = dict(family="Nunito, sans-serif", color=INK)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;0,9..144,700;1,9..144,600&family=Nunito:wght@400;600;700;800&display=swap');

.stApp { background:#F6F1E3; color:#33352A; font-family:'Nunito',sans-serif; }
.stApp, .stApp p, .stApp li, .stMarkdown, .stCaption, [data-testid="stWidgetLabel"] *, button p, .stApp label { font-family:'Nunito',sans-serif !important; }
h1,h2,h3,h4 { font-family:'Fraunces',Georgia,serif !important; color:#33352A !important;
              font-weight:600 !important; letter-spacing:-.005em; }
.block-container { max-width:1100px; padding-top:2rem; }
hr { border-color:#E6DFC9 !important; }
[data-testid="stCaptionContainer"] { color:#8A8A76; }

/* hero: the poster's header band */
.hero { background:#E4E3C6; border-radius:26px; padding:34px 40px 28px; margin:8px 0 18px; }
.hero h1 { color:#33352A !important; font-size:3.2rem; line-height:1.08; margin:0 0 .6rem; padding:0 !important; font-weight:700 !important; }
.hero h1 a, .finding h3 a { display:none !important; }
.hero h1 em { color:#5C6B2E; font-style:italic; }
.hero .author { font-weight:800; color:#33352A; font-size:1.02rem; }
.eyebrow { text-transform:uppercase; letter-spacing:.2em; font-size:.74rem;
           font-weight:800; color:#5C6B2E; margin-bottom:.4rem; }
.kicker { display:flex; align-items:center; gap:10px; text-transform:uppercase; letter-spacing:.2em;
          font-size:.74rem; font-weight:800; color:#5B5C4B; margin:6px 0 4px; }
.kicker .num { background:#4F5E22; color:#fff; border-radius:999px; width:26px; height:26px;
               display:inline-flex; align-items:center; justify-content:center; letter-spacing:0; font-size:.72rem; }

/* panels */
.box { background:#FFFCF3; border:1px solid #E6DFC9; border-radius:22px; padding:22px 28px; margin:12px 0; }
.box h3 { margin:.2rem 0 .6rem; }
.lead { font-family:'Fraunces',Georgia,serif; font-size:1.55rem; line-height:1.3; color:#33352A; margin:4px 0 12px; }
.pq { background:#E2E5C8; border-left:5px solid #4F5E22; border-radius:12px; padding:14px 18px;
      font-size:1.08rem; font-weight:700; color:#33352A; line-height:1.5; }
.pq b { color:#4F5E22; }
.note { background:#ECEAD2; padding:16px 22px; border-radius:16px; margin:14px 0; color:#33352A; }
.note-life { background:#F4DACB; }
.pill { display:inline-block; padding:4px 14px; border-radius:999px; font-size:.74rem;
        font-weight:800; letter-spacing:.06em; margin-right:6px; }
.pill-life { background:#F4DACB; color:#9E4527; } .pill-circ { background:#E2E5C8; color:#4F5E22; }
.pill-good { background:#DCE8E1; color:#46705F; } .pill-bad { background:#F1E6D2; color:#7C6236; }
.sides { display:grid; grid-template-columns:1fr 1fr; gap:16px; margin:4px 0 12px; }
@media (max-width:700px) { .sides { grid-template-columns:1fr; } }
.side { border-radius:20px; padding:18px 22px; }
.side-life { background:#F4DACB; } .side-circ { background:#E2E5C8; }
.side h3 { font-size:1.9rem; margin:0 0 .1rem; font-weight:700 !important; }
.side-life h3 { color:#9E4527 !important; } .side-circ h3 { color:#4F5E22 !important; }
.side p { margin:0 0 10px; color:#5B5C4B; font-size:.92rem; }
.chip { display:inline-block; background:#FFFCF3; border-radius:999px; padding:3px 12px; margin:0 6px 6px 0;
        font-size:.84rem; font-weight:700; }
.side-life .chip { color:#9E4527; } .side-circ .chip { color:#4F5E22; }
.card { border-radius:24px; padding:22px 28px; height:100%; }
.card-life { background:#F4DACB; } .card-circ { background:#E2E5C8; }
.card ul { margin:0; padding-left:1.1rem; line-height:1.8; }
.soft { border-radius:20px; padding:18px 22px; color:#33352A; }
.soft-good { background:#DCE8E1; } .soft-bad { background:#F1E6D2; }
div[data-testid="stMetric"] { background:#FFFCF3; padding:18px 20px; border-radius:20px; border:1px solid #E6DFC9; }
div[data-testid="stMetricValue"] { color:#33352A; font-family:'Fraunces',serif; }
div[data-testid="stAlert"] { border-radius:18px; border:none; }
div[data-testid="stExpander"] { border-radius:18px; border:1px solid #E6DFC9; background:#FFFCF3; }
button[data-testid="stBaseButton-primary"] { background:#5C6B2E; border:none; border-radius:999px;
    color:white; padding:.45rem 1.3rem; font-weight:700; }
button[data-testid="stBaseButton-primary"]:hover { background:#4F5E22; color:white; }

/* segmented control (outcome toggle) in olive instead of Streamlit's red */
button[data-testid="stBaseButton-segmented_controlActive"],
button[data-variant="segmented_control"][aria-checked="true"] { background:#E2E5C8 !important; color:#4F5E22 !important;
    border-color:#8C9B52 !important; }
button[data-testid="stBaseButton-segmented_controlActive"] *,
button[data-variant="segmented_control"][aria-checked="true"] * { color:#4F5E22 !important; }

/* main finding: the poster's box 04 */
.finding { background:#ECEAD2; border:1px solid #DCD9BC; border-radius:24px; padding:26px 32px; margin:14px 0; }
.finding .claim { font-family:'Fraunces',Georgia,serif; font-size:1.9rem; line-height:1.22; color:#33352A;
                  font-weight:600; margin:2px 0 8px; }
.finding .sub { color:#5B5C4B; font-size:.98rem; margin-bottom:10px; }
.meter { margin:20px 0 8px; }
.meter .top { display:flex; align-items:baseline; gap:12px; }
.meter .big { font-family:'Fraunces',Georgia,serif; font-weight:700; font-size:4.2rem; line-height:.9; }
.meter .pts { font-family:'Fraunces',Georgia,serif; font-weight:700; font-size:1.4rem; }
.meter .lab { text-transform:uppercase; letter-spacing:.18em; font-weight:800; font-size:.82rem; }
.meter .rng { color:#5B5C4B; font-size:.86rem; font-weight:700; letter-spacing:0; text-transform:none; }
.track { position:relative; height:12px; background:#DDD9C2; border-radius:999px; margin:30px 8px 4px; }
.track .seg { position:absolute; top:0; bottom:0; border-radius:999px;
              background:linear-gradient(90deg,#D2805F,#8C9B52); }
.track .dot { position:absolute; top:50%; width:22px; height:22px; border-radius:50%; border:3px solid #fff;
              transform:translate(-50%,-50%); box-shadow:0 1px 4px rgba(0,0,0,.2); }
.track .val { position:absolute; bottom:18px; transform:translateX(-50%); font-family:'Fraunces',serif;
              font-weight:700; font-size:1.15rem; color:#33352A; }
.axis { display:flex; justify-content:space-between; color:#8A8A76; font-size:.72rem; margin:0 8px; }

/* which side tells us more: the poster's box 05 */
.tiles { display:flex; gap:14px; margin:12px 0; flex-wrap:wrap; }
.tile { flex:1; min-width:150px; border-radius:18px; padding:16px 18px 14px; text-align:center; }
.tile .n { font-family:'Fraunces',Georgia,serif; font-weight:700; font-size:2.6rem; line-height:1; }
.tile .t { font-weight:700; font-size:.86rem; margin:4px 0 10px; color:#33352A; }
.tile .bar { height:8px; border-radius:999px; background:rgba(255,255,255,.65); overflow:hidden; }
.tile .bar div { height:100%; border-radius:999px; }
.small { color:#5B5C4B; font-size:.86rem; line-height:1.5; }

/* Try it */
.headline { background:#FFFCF3; border:1px solid #E6DFC9; border-radius:24px; padding:26px 30px; margin:18px 0 8px; }
.headline-claim { font-family:'Fraunces',Georgia,serif; font-size:1.55rem; line-height:1.35; color:#33352A; margin:4px 0 16px; }
.headline-row { display:flex; gap:32px; flex-wrap:wrap; color:#5B5C4B; font-size:.9rem; font-weight:700; }
.headline-num { font-family:'Fraunces',Georgia,serif; font-size:2.1rem; font-weight:700; }

/* conclusion: the poster's box 07 */
.footer { background:#F4DACB; color:#33352A; border-radius:26px; padding:34px 40px; margin-top:28px; }
.footer h2 { color:#33352A !important; }
.footer ul { margin:10px 0 0; padding-left:1.1rem; line-height:1.9; }
.footer .limits { color:#5B5C4B; font-size:.84rem; margin-top:14px; }
</style>
""", unsafe_allow_html=True)

def style_fig(fig, height=None):
    """Shared clean look for every Plotly chart."""
    fig.update_layout(template="plotly_white", font=CHART_FONT,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      legend_title_text="", margin=dict(t=30, b=10, l=10, r=10),
                      **({"height": height} if height else {}))
    fig.update_yaxes(gridcolor="#E6DFC9", zerolinecolor="#E6DFC9")
    fig.update_xaxes(showgrid=False)
    return fig
 
class BRFSSData:
    """Small adapter around the XPT file so the app does not depend on brfss_tools."""
    def __init__(self, frame, metadata):
        self._frame = frame
        self._questions = getattr(metadata, "column_names_to_labels", {}) or {}
        self._value_labels = getattr(metadata, "variable_value_labels", {}) or {}
 
    def load_data(self):
        return self._frame
 
    def get_question(self, variable):
        return self._questions.get(variable) or variable
 
    def get_value_labels(self, variable):
        labels = self._value_labels.get(variable, {})
        if labels:
            return labels
        if variable == "GENHLTH":
            return {
                1: "Excellent", 2: "Very good", 3: "Good",
                4: "Fair", 5: "Poor", 7: "Don't know / Not sure", 9: "Refused"
            }
        return {}
 
 
# The full XPT is too big for GitHub, so the deployed app reads a small
# Parquet copy with only the columns used here (made by make_small_data.py).
# When running locally without it, the app falls back to the full XPT.
SMALL_DATA_FILE = "brfss_2025_small.parquet"


@st.cache_resource(show_spinner="Loading the 2025 BRFSS dataset...")
def get_explorer():
    import json
    from types import SimpleNamespace
    folders = [Path(__file__).resolve().parent, Path.cwd()]
    small = next((f / SMALL_DATA_FILE for f in folders if (f / SMALL_DATA_FILE).exists()), None)
    if small is not None:
        import pyarrow.parquet as pq
        table = pq.read_table(small)
        labels = json.loads((table.schema.metadata or {}).get(b"question_labels", b"{}"))
        return BRFSSData(table.to_pandas(), SimpleNamespace(column_names_to_labels=labels))
    xpt_path = next((f / "LLCP2025.XPT" for f in folders if (f / "LLCP2025.XPT").exists()), None)
    if xpt_path is None:
        raise FileNotFoundError(
            f"Neither {SMALL_DATA_FILE} nor LLCP2025.XPT was found in the same folder as app.py."
        )
    with open(xpt_path, "rb") as handle:
        if handle.read(40).startswith(b"version https://git-lfs"):
            raise FileNotFoundError(
                "LLCP2025.XPT here is only a Git LFS placeholder, not the real data. "
                f"Run make_small_data.py on your computer and add {SMALL_DATA_FILE} to the repository."
            )
    frame, metadata = pyreadstat.read_xport(str(xpt_path))
    return BRFSSData(frame, metadata)
 
 
 
PAGE_ORDER = [
    "Overview",
    "Lifestyle & Health",
    "Circumstances & Health",
    "Circumstances & Lifestyle",
    "What Is Associated With Health?",
    "Try It Yourself",
    "Conclusion",
]
 
# Horizontal page navigation styled as tabs across the top.
if st.session_state.get("page_navigation") not in PAGE_ORDER:
    st.session_state["page_navigation"] = "Overview"
 
st.markdown("""
<style>
/* Website-style navigation bar pinned across the top of the page,
   with the page links starting at the top left. */
header[data-testid="stHeader"] { display: none; }
.block-container { padding-top: 4.5rem !important; }
.st-key-page_navigation {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    width: 100% !important;
    z-index: 999990;
    background: #E4E3C6;
    padding: 0.55rem 1.5rem;
    border-bottom: 1px solid #DCD9BC;
    box-shadow: 0 2px 10px rgba(60,60,30,.06);
}
.st-key-page_navigation div[role="radiogroup"] {
    display: flex;
    flex-wrap: nowrap;
    justify-content: flex-start;
    align-items: center;
    gap: 0.25rem;
    overflow-x: auto;
    margin-bottom: 0;
}
/* Page links styled as pills. The selectors cover both older Streamlit
   (label directly inside the group) and newer Streamlit (label wrapped in a div). */
.st-key-page_navigation div[role="radiogroup"] label {
    background: transparent;
    border: none;
    border-radius: 999px;
    padding: 0.35rem 0.9rem !important;
    margin: 0 !important;
    font-size: 0.92rem;
    white-space: nowrap;
    cursor: pointer;
    color: #5B5C4B !important;
}
.st-key-page_navigation div[role="radiogroup"] label p { font-size: 0.92rem; color: #5B5C4B !important; }
.st-key-page_navigation div[role="radiogroup"] label:hover { background: #ECEAD2; }
.st-key-page_navigation div[role="radiogroup"] label:has(input:checked) { background: #4F5E22; }
.st-key-page_navigation div[role="radiogroup"] label:has(input:checked) * { color: #FFFFFF !important; font-weight: 700; }
/* Center each page name inside its pill: remove the spacing Streamlit
   leaves for the (hidden) radio circle. */
.st-key-page_navigation div[role="radiogroup"] label,
.st-key-page_navigation div[role="radiogroup"] label > div {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0 !important;
}
.st-key-page_navigation div[role="radiogroup"] label * {
    margin: 0 !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
}
.st-key-page_navigation div[role="radiogroup"] label p { line-height: 1.3; text-align: center; }
/* Hide the round radio buttons. */
.st-key-page_navigation div[role="radiogroup"] > label > div:first-child,
.st-key-page_navigation div[role="radiogroup"] label > div > div:first-child:not([data-testid="stMarkdownContainer"]) {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)
 
page = st.radio(
    "2025 CDC BRFSS · Interactive research project",
    PAGE_ORDER,
    key="page_navigation",
    horizontal=True,
    label_visibility="collapsed",
)
 
try:
    explorer = get_explorer()
    # cache_resource already keeps one shared copy; cache_data would copy the
    # whole survey on every rerun.
    data = explorer.load_data()
except Exception as exc:
    st.error("The website could not load the BRFSS data.")
    st.markdown("**Check that your project folder contains app.py and one of these:**")
    st.code("brfss_2025_small.parquet   (made by make_small_data.py)\nLLCP2025.XPT               (full file, local use only)")
    st.exception(exc)
    st.stop()
 
if "GENHLTH" not in data.columns or "_LLCPWT" not in data.columns:
    st.error("This dataset is missing GENHLTH or _LLCPWT, which this analysis requires.")
    st.stop()
 
LIFESTYLE_FACTOR_DEFINITIONS = {
    "Sleep duration": ["SLEPTIM1"],
    "Leisure-time physical activity": ["_TOTINDA", "EXERANY2"],
    "Fruit consumption": ["_FRUTSU1"],
    "Vegetable consumption": ["_VEGESU1"],
    "Smoking": ["_SMOKER3", "_RFSMOK3", "SMOKE100", "SMOKDAY2"],
}
 
CIRCUMSTANCE_FACTOR_DEFINITIONS = {
    "Neighborhood safety": ["HOWSAFE1"],
    "Household income": ["INCOME3", "_INCOMG1"],
    "Food did not last / food insecurity": ["SDHFOOD1"],
    "Difficulty paying housing bills": ["SDHBILLS"],
    "Transportation barriers": ["SDHTRNSP"],
    "Education": ["EDUCA"],
    "Could not afford needed care": ["MEDCOST1"],
    "Healthcare coverage": ["PRIMINS2", "_HLTHPL2"],
    "Employment status": ["EMPLOY1"],
}
 
# Which factor and which side of the project each BRFSS variable belongs to.
VARIABLE_FACTOR = {v: name for defs in (LIFESTYLE_FACTOR_DEFINITIONS, CIRCUMSTANCE_FACTOR_DEFINITIONS)
                   for name, candidates in defs.items() for v in candidates}
VARIABLE_GROUP = {v: group for group, defs in (("Lifestyle", LIFESTYLE_FACTOR_DEFINITIONS),
                                              ("Circumstances", CIRCUMSTANCE_FACTOR_DEFINITIONS))
                  for candidates in defs.values() for v in candidates}
 
# Valid answers for each variable, from the 2025 BRFSS codebook. Codes that are
# not listed (Don't know, Refused, Not asked, Missing) become missing. Codes are
# listed per variable because the same number can be a real answer in one
# question and a nonresponse code in another: 7 is "Retired" in EMPLOY1 and
# "$50,000 to under $75,000" in INCOME3. Codes that share a label are combined
# into one group, in order of the first code.
VALUE_LABELS = {
    "_TOTINDA": {1: "Exercised in past 30 days", 2: "No exercise in past 30 days"},
    "EXERANY2": {1: "Exercised in past 30 days", 2: "No exercise in past 30 days"},
    "_SMOKER3": {1: "Smokes every day", 2: "Smokes some days", 3: "Former smoker", 4: "Never smoked"},
    "_RFSMOK3": {1: "Not a current smoker", 2: "Current smoker"},
    "SMOKE100": {1: "Smoked 100+ cigarettes in lifetime", 2: "Smoked fewer than 100 cigarettes"},
    "SMOKDAY2": {1: "Smokes every day", 2: "Smokes some days", 3: "Does not smoke now"},
    "HOWSAFE1": {1: "Extremely safe", 2: "Safe", 3: "Unsafe", 4: "Extremely unsafe"},
    "INCOME3": {1: "Less than $10,000", 2: "$10,000 to <$15,000", 3: "$15,000 to <$20,000",
                4: "$20,000 to <$25,000", 5: "$25,000 to <$35,000", 6: "$35,000 to <$50,000",
                7: "$50,000 to <$75,000", 8: "$75,000 to <$100,000", 9: "$100,000 to <$150,000",
                10: "$150,000 to <$200,000", 11: "$200,000 or more"},
    "_INCOMG1": {1: "Less than $15,000", 2: "$15,000 to <$25,000", 3: "$25,000 to <$35,000",
                 4: "$35,000 to <$50,000", 5: "$50,000 to <$100,000", 6: "$100,000 to <$200,000",
                 7: "$200,000 or more"},
    "SDHFOOD1": {1: "Food always ran out", 2: "Food usually ran out", 3: "Food sometimes ran out",
                 4: "Food rarely ran out", 5: "Food never ran out"},
    "SDHBILLS": {1: "Could not pay housing bills", 2: "Able to pay housing bills"},
    "SDHTRNSP": {1: "Lacked reliable transportation", 2: "Had reliable transportation"},
    # Very small groups are combined so their estimates are not too unstable.
    "EDUCA": {1: "Did not finish high school", 2: "Did not finish high school",
              3: "Did not finish high school", 4: "High school graduate or GED",
              5: "Some college (1–3 years)", 6: "College graduate (4+ years)"},
    "MEDCOST1": {1: "Could not afford needed care", 2: "No cost barrier to care"},
    "PRIMINS2": {1: "Employer or union plan", 2: "Plan bought on own", 3: "Medicare (incl. Medigap)",
                 4: "Medicare (incl. Medigap)", 5: "Medicaid, CHIP or state plan",
                 6: "Medicaid, CHIP or state plan", 7: "Military or VA",
                 8: "Other government program", 9: "Medicaid, CHIP or state plan",
                 10: "Other government program", 88: "No coverage"},
    "_HLTHPL2": {1: "Has health insurance", 2: "No health insurance"},
    "EMPLOY1": {1: "Employed for wages", 2: "Self-employed", 3: "Out of work 1+ year",
                4: "Out of work less than 1 year", 5: "Homemaker", 6: "Student",
                7: "Retired", 8: "Unable to work"},
}
 
# Fruit and vegetable totals are stored with two implied decimals (150 = 1.5 a
# day). CDC flags more than 16 fruits or 23 vegetables a day as implausible.
SERVING_LIMITS = {"_FRUTSU1": 16, "_VEGESU1": 23}
SERVING_LABELS = ["None", "More than 0 to 1 per day", "More than 1 to 2 per day", "More than 2 per day"]
SLEEP_LABELS = ["5 hours or less", "6 hours", "7–8 hours", "9 hours or more"]
 
# The comparison group for each factor in the adjusted model: the recommended
# behavior or the most advantaged circumstance, so every other group is
# compared with the same kind of baseline.
REFERENCE_LEVELS = {
    "SLEPTIM1": "7–8 hours", "_TOTINDA": "Exercised in past 30 days",
    "EXERANY2": "Exercised in past 30 days", "_FRUTSU1": "More than 2 per day",
    "_VEGESU1": "More than 2 per day", "_SMOKER3": "Never smoked",
    "_RFSMOK3": "Not a current smoker", "SMOKE100": "Smoked fewer than 100 cigarettes",
    "SMOKDAY2": "Does not smoke now", "HOWSAFE1": "Extremely safe",
    "INCOME3": "$200,000 or more", "_INCOMG1": "$200,000 or more",
    "SDHFOOD1": "Food never ran out", "SDHBILLS": "Able to pay housing bills",
    "SDHTRNSP": "Had reliable transportation", "EDUCA": "College graduate (4+ years)",
    "MEDCOST1": "No cost barrier to care", "PRIMINS2": "Employer or union plan",
    "_HLTHPL2": "Has health insurance", "EMPLOY1": "Employed for wages",
}
 
def show_hero():
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">Data Science Senior Project</div>
      <h1>Is Your Health <em>Really</em> Your Choice?</h1>
      <div class="author">Lauren Condie</div>
    </div>""", unsafe_allow_html=True)


def kicker(text, number=None):
    num = f"<span class='num'>{number:02d}</span>" if number else ""
    st.markdown(f"<div class='kicker'>{num}{text}</div>", unsafe_allow_html=True)


def section_title(kicker_text, title, subtitle):
    if kicker_text:
        kicker(kicker_text)
    st.header(title)
    st.write(subtitle)


def show_why_ask():
    st.markdown("""
    <div class="box">
      <div class="kicker"><span class="num">01</span>Why ask?</div>
      <div class="lead">Health advice usually focuses on choices: sleep more, exercise, eat well, don’t smoke.</div>
      <div class="pq">But people don’t all have the same money, time, neighborhoods, or access to care.
      <b>So how much of health is really up to us?</b></div>
    </div>""", unsafe_allow_html=True)


def show_two_sides(number=2):
    life = ["Sleep", "Exercise", "Fruit", "Vegetables", "Smoking"]
    circ = ["Income", "Food insecurity", "Housing bills", "Transportation", "Education",
            "Employment", "Neighborhood safety", "Cost of care", "Health coverage"]
    chips = lambda items: "".join(f"<span class='chip'>{i}</span>" for i in items)
    st.markdown(f"<div class='kicker'><span class='num'>{number:02d}</span>Two sides of health</div>"
                f"<div class='sides'><div class='side side-life'><h3>Lifestyle</h3>"
                f"<p>Day-to-day behaviors, often seen as personal choices</p>{chips(life)}</div>"
                f"<div class='side side-circ'><h3>Circumstances</h3>"
                f"<p>The social and economic conditions people live in</p>{chips(circ)}</div></div>",
                unsafe_allow_html=True)


def fair_poor_rate():
    h = pd.to_numeric(data["GENHLTH"], errors="coerce")
    w = pd.to_numeric(data["_LLCPWT"], errors="coerce")
    valid = h.isin([1,2,3,4,5]) & w.notna() & (w > 0)
    return (w[valid & h.isin([4,5])].sum() / w[valid].sum() * 100,
            int(valid.sum()))
 
def categorize_factor(variable, series):
    """Turn one BRFSS variable into ordered, labelled groups.
 
    Nonresponse codes become missing. The result is an ordered categorical
    Series, so charts and the model show groups in their natural order.
    """
    values = pd.to_numeric(series, errors="coerce")
    if variable in SERVING_LIMITS:
        nonzero = values[values > 0]
        if len(nonzero) and nonzero.median() > 20:
            values = values / 100  # stored with two implied decimals
        values = values.where(values.between(0, SERVING_LIMITS[variable]))
        groups = pd.cut(values, bins=[-0.001, 0.001, 1, 2, float("inf")],
                        labels=SERVING_LABELS, include_lowest=True)
        return pd.Series(groups, index=series.index)
    if variable == "SLEPTIM1":
        values = values.where(values.between(1, 24))  # 77 and 99 are nonresponse
        groups = pd.cut(values, bins=[0, 5, 6, 8, 24], labels=SLEEP_LABELS, include_lowest=True)
        return pd.Series(groups, index=series.index)
    labels = VALUE_LABELS.get(variable)
    if labels is None:
        # Variable without a known codebook entry: drop the usual nonresponse
        # codes and keep the remaining codes as groups.
        values = values.where(~values.isin([7, 9, 77, 99, 777, 999]))
        labels = {code: str(int(code)) if float(code).is_integer() else str(code)
                  for code in sorted(values.dropna().unique())}
    order = list(dict.fromkeys(labels.values()))
    groups = pd.Categorical(values.map(labels), categories=order, ordered=True)
    return pd.Series(groups, index=series.index)
 
 
def _weighted_factor_outcomes(variable):
    """Weighted healthy general health and mean unhealthy days by factor category."""
    factor = categorize_factor(variable, data[variable])
    weights = pd.to_numeric(data["_LLCPWT"], errors="coerce")
    general = pd.to_numeric(data["GENHLTH"], errors="coerce")
    mental = pd.to_numeric(data["MENTHLTH"], errors="coerce") if "MENTHLTH" in data else pd.Series(index=data.index, dtype=float)
    # BRFSS uses 88 to mean zero days.
    mental = mental.replace(88, 0)
    frame = pd.DataFrame({"Category": factor, "Weight": weights, "General": general,
                          "Mental": mental})
    frame = frame[frame["Category"].notna() & frame["Weight"].notna() & (frame["Weight"] > 0)]
    frame.loc[~frame["General"].isin([1, 2, 3, 4, 5]), "General"] = float("nan")
    frame.loc[~frame["Mental"].between(0, 30), "Mental"] = float("nan")
 
    rows = []
    for category, group in frame.groupby("Category", observed=True):
        g = group.dropna(subset=["General"])
        m = group.dropna(subset=["Mental"])
        if len(g) < 30:
            continue
        healthy_rate = (g.loc[g["General"].isin([1, 2, 3]), "Weight"].sum() / g["Weight"].sum() * 100
                        if g["Weight"].sum() else float("nan"))
        mental_days = (np.average(m["Mental"], weights=m["Weight"]) if len(m) and m["Weight"].sum() else float("nan"))
        rows.append({"Category": str(category), "Healthy (%)": healthy_rate,
                     "Not healthy (%)": 100 - healthy_rate,
                     "Average mentally unhealthy days": mental_days,
                     "Unweighted responses": len(g)})
    return pd.DataFrame(rows)
 
 
def render_factor_comparison(factor_definitions):
    available = {name: next((v for v in candidates if v in data.columns), None)
                 for name, candidates in factor_definitions.items()}
    available = {name: variable for name, variable in available.items() if variable}
    if not available:
        st.warning("None of the selected factor variables were found in the dataset.")
        return
    factor_name = st.selectbox("Choose a factor", list(available), key=f"factor_{page.replace(' ', '_').replace('&', 'and')}")
    variable = available[factor_name]
    st.caption(f"BRFSS variable: {variable} · {explorer.get_question(variable)}")
    try:
        results = _weighted_factor_outcomes(variable)
        if results.empty:
            st.info("There are not enough valid responses to display this comparison.")
            return
        st.subheader("Overall general health")
        health_mix = results.melt(
            id_vars=["Category"],
            value_vars=["Healthy (%)", "Not healthy (%)"],
            var_name="Health grouping", value_name="Weighted percent"
        )
        health_mix["Health grouping"] = health_mix["Health grouping"].str.replace(" (%)", "", regex=False)
        fig = px.bar(
            health_mix, x="Category", y="Weighted percent", color="Health grouping",
            barmode="stack", text="Weighted percent",
            color_discrete_map={"Healthy": HEALTHY, "Not healthy": NOT_HEALTHY}
        )
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="inside",
                          textfont_color=INK, marker_line_width=0)
        fig.update_layout(xaxis_title="",
                          yaxis_title="% of people", yaxis_range=[0, 105])
        style_fig(fig)
        st.plotly_chart(fig,width='stretch')
        st.subheader("Mental health")
        fig2 = px.bar(results, x="Category", y="Average mentally unhealthy days",
                      text="Average mentally unhealthy days")
        fig2.update_traces(marker_color=MENTAL, marker_line_width=0, texttemplate="%{text:.1f}",
                           textposition="outside")
        fig2.update_layout(xaxis_title="", yaxis_title="Average days mental health was not good (0–30)",
                           yaxis_range=[0, max(5, results["Average mentally unhealthy days"].max() * 1.2)])
        style_fig(fig2)
        st.plotly_chart(fig2, width='stretch')
        st.dataframe(
            results.style.format({
                "Healthy (%)": "{:.1f}", "Not healthy (%)": "{:.1f}",
                "Average mentally unhealthy days": "{:.1f}",
                "Unweighted responses": "{:,}"}),
            width='stretch', hide_index=True)
    except Exception as exc:
        st.warning(f"Could not calculate this comparison for {variable}: {exc}")
 
 
def _model_predictors(frame):
    """For each factor shown on the Lifestyle and Circumstances pages, the first
    available BRFSS variable from its candidate list (same rule as those pages)."""
    def selected_variables(definitions):
        return [v for v in (next((c for c in candidates if c in frame.columns), None)
                            for candidates in definitions.values()) if v is not None]
    return selected_variables(LIFESTYLE_FACTOR_DEFINITIONS), selected_variables(CIRCUMSTANCE_FACTOR_DEFINITIONS)
 
 
def _reference_level(variable, groups):
    """The preferred baseline group, or the largest group if it is too small."""
    counts = groups.value_counts()
    preferred = REFERENCE_LEVELS.get(variable)
    if preferred in counts.index and counts[preferred] >= 30:
        return preferred
    return counts.idxmax()
 
 
def _build_design(groups, references, variables):
    """One indicator column for every group except each factor's baseline."""
    columns, terms = {}, []
    for variable in variables:
        series = groups[variable]
        for level in series.cat.categories:
            if level == references[variable]:
                continue
            indicator = (series == level).astype(float)
            if indicator.sum() == 0:
                continue
            name = f"{variable}={level}"
            columns[name] = indicator
            terms.append((name, variable, level))
    design = pd.DataFrame(columns, index=groups.index)
    design.insert(0, "const", 1.0)
    return design, terms
 
 
def _weighted_auc(y, score, weights):
    """Weighted chance that a random Healthy person gets a higher model score
    than a random Not healthy person (ties count half)."""
    by_score = pd.DataFrame({"s": score, "pos": weights * y, "neg": weights * (1 - y)}
                            ).groupby("s").sum().sort_index()
    negatives_below = by_score["neg"].cumsum() - by_score["neg"]
    total_pos, total_neg = by_score["pos"].sum(), by_score["neg"].sum()
    if not total_pos or not total_neg:
        return float("nan")
    return float((by_score["pos"] * (negatives_below + 0.5 * by_score["neg"])).sum() / (total_pos * total_neg))
 
 
def _survey_covariance(design_values, weights, y, probability, strata, psus):
    """Taylor-linearized sandwich variance: weighted score contributions are
    summed by PSU within each BRFSS stratum."""
    n, k = design_values.shape
    scores = design_values * (weights * (y - probability))[:, None]
    information = design_values.T @ (design_values * (weights * probability * (1 - probability))[:, None])
    bread = np.linalg.pinv(information)
    if strata is not None:
        score_frame = pd.DataFrame(scores)
        score_frame["_stratum"] = np.asarray(strata).astype(str)
        score_frame["_psu"] = np.asarray(psus).astype(str)
        psu_scores = score_frame.groupby(["_stratum", "_psu"], observed=True).sum()
        meat = np.zeros((k, k))
        contributing, singletons, total_psus = 0, 0, 0
        for _, stratum_scores in psu_scores.groupby(level=0, sort=False):
            cluster_values = stratum_scores.to_numpy(dtype=float)
            m = cluster_values.shape[0]
            if m < 2:
                singletons += 1
                continue
            centered = cluster_values - cluster_values.mean(axis=0, keepdims=True)
            meat += (m / (m - 1)) * (centered.T @ centered)
            contributing += 1
            total_psus += m
        if contributing:
            return (bread @ meat @ bread, max(total_psus - contributing, 1),
                    "Taylor-linearized PSU-clustered variance within BRFSS strata "
                    f"(no finite-population correction; {singletons} single-PSU strata omitted)")
    meat = scores.T @ scores
    covariance = bread @ meat @ bread * n / max(n - k, 1)
    return covariance, max(n - k, 1), "HC1 robust sandwich (BRFSS strata and PSUs unavailable)"
 
 
def _odds_in_words(odds_ratio):
    if not np.isfinite(odds_ratio):
        return "Not estimable"
    if odds_ratio >= 2:
        return f"{odds_ratio:.1f} times the odds"
    if odds_ratio >= 1:
        return f"{(odds_ratio - 1) * 100:.0f}% higher odds"
    return f"{(1 - odds_ratio) * 100:.0f}% lower odds"
 
 
# The two outcomes the analysis page can switch between. In both, 1 is the
# good outcome, so odds ratios below 1 always mean a worse outcome.
OUTCOMES = {
    "general": {
        "name": "General health",
        "good": "reporting good health",
        "percent": "Predicted % reporting good health",
        "definition": "Healthy means rating your health Excellent, Very good, or Good (GENHLTH 1–3); "
                      "Not healthy means Fair or Poor (GENHLTH 4–5).",
    },
    "mental": {
        "name": "Mental health",
        "good": "being free of frequent mental distress",
        "percent": "Predicted % free of frequent mental distress",
        "definition": "Frequent mental distress follows the CDC definition: 14 or more of the past 30 days "
                      "when mental health was not good (MENTHLTH; 88 = none).",
    },
}
 
 
def _outcome_values(frame, outcome):
    """(valid answer mask, 1 = good outcome) for one outcome."""
    if outcome == "mental":
        days = pd.to_numeric(frame["MENTHLTH"], errors="coerce").replace(88, 0)
        valid = days.between(0, 30)
        return valid, (days < 14).astype(float)
    general = pd.to_numeric(frame["GENHLTH"], errors="coerce")
    return general.isin([1, 2, 3, 4, 5]), general.isin([1, 2, 3]).astype(float)
 
 
def fit_weighted_association_model(frame, outcome="general"):
    """
    Weighted multivariable logistic regression for the chosen outcome
    (general: Healthy GENHLTH 1-3 vs Not healthy 4-5; mental: fewer than 14
    vs 14+ mentally unhealthy days), using every selected factor at once.
    Complete cases are used. Also fits lifestyle-only and circumstances-only
    models on the same respondents to compare how much each set explains.
    """
    lifestyle, circumstance = _model_predictors(frame)
    predictors = lifestyle + circumstance
    if not predictors:
        raise ValueError("No selected lifestyle or circumstance variables were found.")
 
    if outcome == "mental" and "MENTHLTH" not in frame.columns:
        raise ValueError("MENTHLTH is not in this dataset, so the mental health outcome is unavailable.")
    answered, y_all = _outcome_values(frame, outcome)
    w_all = pd.to_numeric(frame["_LLCPWT"], errors="coerce")
    valid = answered & w_all.notna() & (w_all > 0)
    has_design = "_STSTR" in frame.columns and "_PSU" in frame.columns
    if has_design:
        valid &= frame["_STSTR"].notna() & frame["_PSU"].notna()
    eligible_n = int(valid.sum())
 
    groups = pd.DataFrame({v: categorize_factor(v, frame.loc[valid, v]) for v in predictors})
    groups = groups.dropna()
    if len(groups) < 100:
        raise ValueError(
            f"Only {len(groups):,} respondents answered every selected question. "
            "More complete observations are needed to estimate the adjusted model."
        )
    index = groups.index
    y = y_all.loc[index].to_numpy(dtype=float)
    if len(np.unique(y)) != 2:
        raise ValueError("Everyone in the complete-case sample has the same health grouping.")
    # Normalizing weights to mean one leaves the estimates unchanged.
    weights = w_all.loc[index].astype(float)
    weights = (weights / weights.mean()).to_numpy()
 
    references = {v: _reference_level(v, groups[v]) for v in predictors}
    design, terms = _build_design(groups, references, predictors)
    fitted = sm.GLM(y, design, family=sm.families.Binomial(), var_weights=weights).fit()
    probability = np.asarray(fitted.fittedvalues, dtype=float)
    params = np.asarray(fitted.params, dtype=float)
 
    covariance, design_df, covariance_method = _survey_covariance(
        design.to_numpy(dtype=float), weights, y, probability,
        frame.loc[index, "_STSTR"] if has_design else None,
        frame.loc[index, "_PSU"] if has_design else None,
    )
    standard_errors = np.sqrt(np.maximum(np.diag(covariance), 0.0))
    with np.errstate(divide="ignore", invalid="ignore"):
        t_statistics = params / np.where(standard_errors > 0, standard_errors, np.nan)
    p_values = 2 * student_t.sf(np.abs(t_statistics), df=design_df)
    critical = student_t.ppf(0.975, df=design_df)
    position = {name: i for i, name in enumerate(design.columns)}
 
    rows = []
    for name, variable, level in terms:
        i = position[name]
        with np.errstate(over="ignore"):
            odds_ratio = float(np.exp(params[i]))
            lower = float(np.exp(params[i] - critical * standard_errors[i]))
            upper = float(np.exp(params[i] + critical * standard_errors[i]))
        clear = bool(np.isfinite(lower) and np.isfinite(upper) and (lower > 1 or upper < 1))
        rows.append({
            "Side": VARIABLE_GROUP.get(variable, "Circumstances"),
            "Factor": VARIABLE_FACTOR.get(variable, variable),
            "BRFSS variable": variable,
            "Group": str(level),
            "Compared with": str(references[variable]),
            "Respondents in group": int((groups[variable] == level).sum()),
            "Odds ratio": odds_ratio,
            "95% CI lower": lower,
            "95% CI upper": upper,
            "95% CI": f"{lower:.2f}–{upper:.2f}" if np.isfinite(lower) and np.isfinite(upper) else "Not estimable",
            "p-value": float(p_values[i]),
            "Clear difference": clear,
            "In plain words": (_odds_in_words(odds_ratio) + " of " + OUTCOMES[outcome]["good"]
                               if clear else "No clear difference"),
        })
    results = pd.DataFrame(rows)
 
    # Adjusted predictions: give everyone the chosen answers for some factors,
    # keep each person's other answers as they are, and take the weighted
    # average predicted chance of the good outcome. Confidence intervals use
    # the delta method with the survey covariance.
    design_values = design.to_numpy(dtype=float)
    linear = design_values @ params
    total_weight = weights.sum()
    columns_of = {v: [position[name] for name, var, _ in terms if var == v] for v in predictors}
    column_of = {(v, level): position[name] for name, v, level in terms}
 
    def scenario(assignments):
        changed = [c for v in assignments for c in columns_of[v]]
        eta = linear - design_values[:, changed] @ params[changed]
        chosen = [column_of[(v, level)] for v, level in assignments.items() if (v, level) in column_of]
        eta = eta + params[chosen].sum()
        prob = 1 / (1 + np.exp(-eta))
        slope = weights * prob * (1 - prob)
        gradient = (slope @ design_values) / total_weight
        gradient[changed] = 0.0
        gradient[chosen] = slope.sum() / total_weight
        estimate = float(weights @ prob / total_weight)
        se = float(np.sqrt(max(gradient @ covariance @ gradient, 0.0)))
        return (estimate * 100, max(estimate - critical * se, 0) * 100, min(estimate + critical * se, 1) * 100)
 
    predicted_rows = []
    for variable in predictors:
        levels = [references[variable]] + [level for _, v, level in terms if v == variable]
        for level in levels:
            estimate, lower, upper = scenario({variable: level})
            predicted_rows.append({
                "Side": VARIABLE_GROUP.get(variable, "Circumstances"),
                "Factor": VARIABLE_FACTOR.get(variable, variable), "Group": str(level),
                "Baseline": level == references[variable],
                "Predicted % healthy": estimate, "Lower": lower, "Upper": upper,
            })
    predicted = pd.DataFrame(predicted_rows)
 
    # Best and worst case for each side: every factor on that side set to its
    # group with the highest (best) or lowest (worst) adjusted prediction,
    # with everyone's answers on the other side kept as they are.
    best_worst_rows = []
    for side, variables in (("Lifestyle", lifestyle), ("Circumstances", circumstance)):
        if not variables:
            continue
        side_predicted = predicted[predicted["Side"] == side]
        for case, pick in (("Worst", "idxmin"), ("Best", "idxmax")):
            assignments = {}
            for v in variables:
                rows_v = side_predicted[side_predicted["Factor"] == VARIABLE_FACTOR.get(v, v)]
                assignments[v] = rows_v.loc[getattr(rows_v["Predicted % healthy"], pick)(), "Group"]
            estimate, lower, upper = scenario(assignments)
            best_worst_rows.append({"Side": side, "Case": case, "Predicted % healthy": estimate,
                                    "Lower": lower, "Upper": upper,
                                    "Groups": "; ".join(f"{VARIABLE_FACTOR.get(v, v)}: {g}" for v, g in assignments.items())})
    best_worst = pd.DataFrame(best_worst_rows)
 
    # How well does each set of factors, on its own, separate Healthy from
    # Not healthy respondents? Same respondents and weights for all three.
    model_fit = []
    for label, variables in (("Lifestyle only", lifestyle), ("Circumstances only", circumstance),
                             ("Both together", predictors)):
        if not variables:
            continue
        if variables == predictors:
            score = probability
        else:
            sub_design, _ = _build_design(groups, references, variables)
            score = np.asarray(sm.GLM(y, sub_design, family=sm.families.Binomial(),
                                      var_weights=weights).fit().fittedvalues, dtype=float)
        model_fit.append({"Factors used": label, "Factors": len(variables),
                          "Correctly ranked pairs (%)": _weighted_auc(y, np.round(score, 10), weights) * 100})
 
    return {
        "results": results,
        "model_fit": pd.DataFrame(model_fit),
        "eligible_n": eligible_n,
        "complete_n": int(len(groups)),
        "covariance_method": covariance_method,
        "references": {VARIABLE_FACTOR.get(v, v): references[v] for v in predictors},
        "predicted": predicted,
        "best_worst": best_worst,
        "outcome": outcome,
        # For the "Try it yourself" page.
        "lifestyle_variables": lifestyle,
        "circumstance_variables": circumstance,
        "levels": {v: [str(level) for level in groups[v].cat.categories if (groups[v] == level).any()]
                   for v in predictors},
        "most_common": {v: str(groups[v].value_counts().idxmax()) for v in predictors},
        "baselines": {v: str(references[v]) for v in predictors},
        "coefficients": {name: float(value) for name, value in zip(design.columns, params)},
    }
 
 
@st.cache_data(show_spinner="Fitting the adjusted model. The first run can take a minute...")
def get_association_results(_frame, model_version, outcome="general"):
    # model_version is part of the cache key: bump it whenever the model code
    # changes so Streamlit does not reuse results saved by an older version.
    return fit_weighted_association_model(_frame, outcome)
 
 
MODEL_VERSION = 5
REQUIRED_MODEL_KEYS = {"results", "model_fit", "predicted", "references", "eligible_n", "complete_n",
                       "levels", "coefficients", "best_worst"}
 
 
def load_association_results(outcome="general"):
    """Results for the analysis and conclusion pages, or None after showing the error."""
    try:
        model = get_association_results(data, MODEL_VERSION, outcome)
        if not REQUIRED_MODEL_KEYS <= set(model):
            get_association_results.clear()  # saved by an older version of the app
            model = get_association_results(data, MODEL_VERSION, outcome)
        return model
    except Exception as exc:
        st.error(f"The adjusted association analysis could not be completed: {exc}")
        return None
 
 
def md_safe(text):
    """Escape dollar signs so Streamlit markdown does not read "$...$" as math."""
    return str(text).replace("$", "\\$")
 
 
def html_safe(text):
    """For text inside HTML blocks: escape HTML and dollar signs (as an entity,
    because a backslash is shown literally inside HTML)."""
    import html
    return html.escape(str(text)).replace("$", "&#36;")
 
 
def plain_takeaways(results, per_side=3):
    """The largest clear differences on each side, written as sentences."""
    lines = {}
    clear = results[results["Clear difference"] & np.isfinite(results["Odds ratio"])].copy()
    clear["Size"] = np.abs(np.log(clear["Odds ratio"]))
    for side in ["Lifestyle", "Circumstances"]:
        # The largest difference within each factor, then the factors with the largest ones.
        top = (clear[clear["Side"] == side].sort_values("Size", ascending=False)
               .drop_duplicates("Factor").head(per_side))
        lines[side] = [
            f"**{md_safe(row['Factor'])}:** people in the group *{md_safe(row['Group'])}* had "
            f"{_odds_in_words(row['Odds ratio'])} of reporting good health than people in the group "
            f"*{md_safe(row['Compared with'])}*."
            for _, row in top.iterrows()
        ]
    return lines
 
 
def model_fit_sentence(model_fit):
    scores = dict(zip(model_fit["Factors used"], model_fit["Correctly ranked pairs (%)"]))
    life, circ, both = (scores.get(k) for k in ("Lifestyle only", "Circumstances only", "Both together"))
    if life is None or circ is None:
        return ""
    if abs(life - circ) < 2:
        compare = "Lifestyle and circumstances tell us about the same amount on their own"
    elif circ > life:
        compare = "Circumstances on their own tell us more about who reports good health than lifestyle on its own"
    else:
        compare = "Lifestyle on its own tells us more about who reports good health than circumstances on their own"
    return (f"{compare} ({circ:.0f}% vs {life:.0f}%). Using both together reaches {both:.0f}%, "
            "so neither side tells the whole story.")
 
 
def headline_numbers(model_fit):
    """Lifestyle-only, circumstances-only and combined scores, and how many times
    as much circumstances tell us as lifestyle (each measured above a coin flip)."""
    scores = dict(zip(model_fit["Factors used"], model_fit["Correctly ranked pairs (%)"]))
    life, circ, both = (scores.get(k) for k in ("Lifestyle only", "Circumstances only", "Both together"))
    if life is None or circ is None or both is None:
        return None
    ratio = (circ - 50) / (life - 50) if life > 50 and circ > 50 else float("nan")
    return life, circ, both, ratio
 
 
def _times_phrase(ratio):
    if ratio >= 3:
        return f"more than {int(ratio)} times as much as"
    if ratio >= 2:
        return "more than twice as much as"
    if ratio >= 1.1:
        return f"about {ratio:.1f} times as much as"
    return "about as much as"


def _meter(points, worst, best, label, dark, good_word="predicted good health"):
    return f"""
      <div class="meter">
        <div class="top"><span class="big" style="color:{dark}">{points:.0f}</span><span class="pts" style="color:{dark}">pts</span>
          <div><div class="lab" style="color:{dark}">{label}</div>
          <div class="rng">{worst:.0f}% → {best:.0f}% {good_word}</div></div></div>
        <div class="track">
          <div class="seg" style="left:{worst:.1f}%;width:{best - worst:.1f}%"></div>
          <div class="dot" style="left:{worst:.1f}%;background:{LIFESTYLE}"></div>
          <div class="dot" style="left:{best:.1f}%;background:{CIRCUMSTANCE}"></div>
          <div class="val" style="left:{worst:.1f}%">{worst:.0f}%</div>
          <div class="val" style="left:{best:.1f}%">{best:.0f}%</div>
        </div>
        <div class="axis"><span>0%</span><span>100%</span></div>
      </div>"""


def show_headline(model, numbers=(4, 5)):
    """The poster's two key boxes: the main finding (worst-to-best swing on each
    side) and which side tells us more (AUC of each set of factors)."""
    best_worst = model.get("best_worst")
    if best_worst is not None and not best_worst.empty:
        swing = {}
        for side in ("Circumstances", "Lifestyle"):
            rows = best_worst[best_worst["Side"] == side].set_index("Case")
            if {"Worst", "Best"} <= set(rows.index):
                swing[side] = (rows.loc["Worst", "Predicted % healthy"], rows.loc["Best", "Predicted % healthy"])
        if len(swing) == 2:
            c_gap = swing["Circumstances"][1] - swing["Circumstances"][0]
            l_gap = swing["Lifestyle"][1] - swing["Lifestyle"][0]
            if c_gap >= l_gap * 1.1:
                claim = "The circumstances we face are more closely tied to health than our habits."
                sub = (f"Moving circumstances from their worst to their best profile changed predicted good "
                       f"health {_times_phrase(c_gap / l_gap)} doing the same with lifestyle.")
            elif l_gap >= c_gap * 1.1:
                claim = "Our habits are more closely tied to health than the circumstances we face."
                sub = (f"Moving lifestyle from its worst to its best profile changed predicted good health "
                       f"{_times_phrase(l_gap / c_gap)} doing the same with circumstances.")
            else:
                claim = "Our habits and our circumstances are about equally tied to health."
                sub = "Moving either side from its worst to its best profile changed predicted good health by a similar amount."
            meters = "".join(_meter(b - w, w, b, side.upper(), CIRC_DARK if side == "Circumstances" else LIFE_DARK)
                             for side, (w, b) in sorted(swing.items(), key=lambda kv: kv[1][0] - kv[1][1]))
            st.markdown(f"""
            <div class="finding">
              <div class="kicker"><span class="num">{numbers[0]:02d}</span>The main finding</div>
              <div class="claim">{claim}</div>
              <div class="sub">{sub}</div>
              {meters}
              <div class="small" style="margin-top:12px">Each bar runs from the predicted share in good health with every
              factor on that side at its least favorable group to the share with every factor at its most favorable
              group. Everyone’s answers on the other side are kept as they gave them.</div>
            </div>""", unsafe_allow_html=True)

    numbers_auc = headline_numbers(model["model_fit"])
    if numbers_auc is None:
        return
    life, circ, both, _ = numbers_auc
    if circ - life >= 2:
        title = "Circumstances tell us more about who is healthy"
        why = ("<b>Why it matters:</b> knowing someone’s income, job, and neighborhood tells you more about their "
               "health than knowing their habits. Advice that focuses only on personal choices misses a big part "
               "of the picture.")
    elif life - circ >= 2:
        title = "Lifestyle tells us more about who is healthy"
        why = ("<b>Why it matters:</b> habits carry more information about health than circumstances here, "
               "but circumstances still add to the picture.")
    else:
        title = "Both sides tell us about the same amount"
        why = "<b>Why it matters:</b> neither habits nor circumstances alone tell the whole story."
    tile = lambda value, label, bg, fg, bar: (
        f"<div class='tile' style='background:{bg}'><div class='n' style='color:{fg}'>{value:.0f}%</div>"
        f"<div class='t'>{label}</div><div class='bar'><div style='width:{value:.0f}%;background:{bar}'></div></div></div>")
    st.markdown(f"""
    <div class="box">
      <div class="kicker"><span class="num">{numbers[1]:02d}</span>Which side tells us more?</div>
      <h3>{title}</h3>
      <div class="tiles">
        {tile(life, "Lifestyle only", LIFE_SOFT, LIFE_DARK, LIFESTYLE)}
        {tile(circ, "Circumstances only", CIRC_SOFT, CIRC_DARK, CIRCUMSTANCE)}
        {tile(both, "Both together", CIRC_SOFT, CIRC_DARK, COMBINED)}
      </div>
      <div class="small"><b>AUC</b> (area under the curve) measures how well a set of factors separates people in
      good health from people who aren’t. It is the chance that a randomly picked healthy person gets a higher
      predicted score than a randomly picked unhealthy person, so higher is better.</div>
      <div class="note" style="margin-bottom:0">{why}</div>
    </div>""", unsafe_allow_html=True)


# Habits counted as the healthier choice on the Circumstances & Lifestyle page:
# (menu label, groups that count, phrase used in a sentence about a group of people).
HEALTHY_BEHAVIOR = {
    "SLEPTIM1": ("Sleeps 7 or more hours", ["7–8 hours", "9 hours or more"], "sleep 7 or more hours"),
    "_TOTINDA": ("Exercised in the past 30 days", ["Exercised in past 30 days"], "exercised in the past 30 days"),
    "EXERANY2": ("Exercised in the past 30 days", ["Exercised in past 30 days"], "exercised in the past 30 days"),
    "_FRUTSU1": ("Eats fruit more than once a day", ["More than 1 to 2 per day", "More than 2 per day"],
                 "eat fruit more than once a day"),
    "_VEGESU1": ("Eats vegetables more than once a day", ["More than 1 to 2 per day", "More than 2 per day"],
                 "eat vegetables more than once a day"),
    "_SMOKER3": ("Does not smoke", ["Former smoker", "Never smoked"], "do not smoke"),
    "_RFSMOK3": ("Does not smoke", ["Not a current smoker"], "do not smoke"),
    "SMOKE100": ("Smoked fewer than 100 cigarettes", ["Smoked fewer than 100 cigarettes"],
                 "have smoked fewer than 100 cigarettes"),
    "SMOKDAY2": ("Does not smoke now", ["Does not smoke now"], "do not smoke now"),
}
 
 
def behavior_by_circumstance(behavior_variable, circumstance_variable):
    """Weighted percent doing the healthier habit within each circumstance group."""
    label, healthy_groups, phrase = HEALTHY_BEHAVIOR[behavior_variable]
    behavior = categorize_factor(behavior_variable, data[behavior_variable])
    circumstance = categorize_factor(circumstance_variable, data[circumstance_variable])
    weights = pd.to_numeric(data["_LLCPWT"], errors="coerce")
    frame = pd.DataFrame({"Group": circumstance, "Healthy": behavior.isin(healthy_groups),
                          "Answered": behavior.notna(), "Weight": weights})
    frame = frame[frame["Group"].notna() & frame["Answered"] & (frame["Weight"] > 0)]
    rows = []
    for group, part in frame.groupby("Group", observed=True):
        if len(part) < 30:
            continue
        rows.append({"Group": str(group),
                     "Percent": part.loc[part["Healthy"], "Weight"].sum() / part["Weight"].sum() * 100,
                     "Respondents": len(part)})
    return label, phrase, pd.DataFrame(rows)
 
 
def predicted_percent(model, answers):
    """Model-predicted percent reporting good health for one set of answers."""
    coefficients = model["coefficients"]
    eta = coefficients.get("const", 0.0) + sum(coefficients.get(f"{v}={level}", 0.0)
                                               for v, level in answers.items())
    return 100 / (1 + np.exp(-eta))
 
 
def predicted_health_chart(factor_predicted, color, axis_label="Predicted % reporting good health"):
    """Horizontal bars of the adjusted predicted percent Healthy for each group."""
    plot = factor_predicted.copy()
    plot["Bar"] = np.where(plot["Baseline"], "Baseline group", "Other groups")
    plot["Label"] = np.where(plot["Baseline"], plot["Group"] + " (baseline)", plot["Group"])
    plot["95% CI"] = plot["Lower"].map("{:.1f}".format) + "–" + plot["Upper"].map("{:.1f}".format) + "%"
    fig = px.bar(
        plot, x="Predicted % healthy", y="Label", color="Bar", orientation="h",
        text="Predicted % healthy",
        error_x=plot["Upper"] - plot["Predicted % healthy"],
        error_x_minus=plot["Predicted % healthy"] - plot["Lower"],
        color_discrete_map={"Baseline group": "#A9A68F", "Other groups": color},
        category_orders={"Label": list(plot["Label"])},
        hover_data={"95% CI": True, "Bar": False, "Label": False, "Predicted % healthy": ":.1f"},
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="inside", insidetextanchor="start",
                      textfont_color="white", marker_line_width=0,
                      error_x=dict(color=INK, thickness=1.2, width=4))
    fig.update_layout(xaxis_title=f"{axis_label}, other factors kept as observed",
                      yaxis_title="", xaxis_range=[0, 100], showlegend=False,
                      height=max(260, 46 * len(plot) + 120))
    return style_fig(fig)
 
 
if page == "Overview":
    show_hero()
    show_why_ask()
    show_two_sides(2)
    overview_model = load_association_results()
    if overview_model is not None:
        show_headline(overview_model, numbers=(3, 4))

    st.divider()
    st.header("Understanding the data behind the project")
    st.subheader("What is BRFSS?")
    st.write(
        "The Behavioral Risk Factor Surveillance System (BRFSS) is an ongoing health survey run by the Centers for Disease Control and Prevention (CDC) in the U.S. It collects self-reported information from adults by telephone about health status, health-related behaviors, chronic conditions, preventive care, and social and economic circumstances."
    )
    st.write(
        "This project uses the final weight variable (_LLCPWT) for its descriptive percentages. This weight was given to each respondent to help the survey better represent the population and account for sampling differences."
    )
 
    st.divider()
    section_title("", "How is people's self-reported health?",
                  "Before comparing lifestyle and circumstances, we’ll start with how adults describe their own health. For this project we are describing healthy with those who rated themselves having either Excellent, Very good, or Good health and unhealthy as those who rated themselves Fair or Poor.")
    # Weighted share of each valid answer (Don't know, Refused and missing left out).
    health_codes = {1: "Excellent", 2: "Very good", 3: "Good", 4: "Fair", 5: "Poor"}
    general = pd.to_numeric(data["GENHLTH"], errors="coerce")
    survey_weight = pd.to_numeric(data["_LLCPWT"], errors="coerce")
    answered = general.isin(list(health_codes)) & survey_weight.notna() & (survey_weight > 0)
    weighted_totals = survey_weight[answered].groupby(general[answered]).sum()
    labels = pd.DataFrame({
        "Response": [health_codes[int(code)] for code in weighted_totals.index],
        "Weighted percent": (weighted_totals / weighted_totals.sum() * 100).to_numpy(),
    })
    labels["Response"] = pd.Categorical(labels["Response"], categories=list(HEALTH_SCALE), ordered=True)
    labels = labels.sort_values("Response")
    fig = px.bar(labels, x="Response", y="Weighted percent", text="Weighted percent",
                 color="Response", color_discrete_map=HEALTH_SCALE)
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(yaxis_title="% of people",
                      xaxis_title="Self-rated general health", showlegend=False,
                      yaxis_range=[0, max(10, labels["Weighted percent"].max()*1.18)])
    style_fig(fig)
    st.plotly_chart(fig, width='stretch')
 
    # A second view groups responses into healthy vs. not healthy general health.
    health_order = ["Excellent", "Very good", "Good", "Fair", "Poor"]
    health_data = labels.copy()
    health_data["Response"] = pd.Categorical(health_data["Response"], categories=health_order, ordered=True)
    health_data = health_data.sort_values("Response")
    health_data["Health grouping"] = health_data["Response"].astype(str).map(
        lambda value: "Not healthy (Fair or Poor)" if value in ["Fair", "Poor"] else "Healthy (Excellent / Very good / Good)"
    )
    grouped = health_data.groupby("Health grouping", observed=False, as_index=False)["Weighted percent"].sum()
    grouped["Health grouping"] = pd.Categorical(
        grouped["Health grouping"],
        categories=["Healthy (Excellent / Very good / Good)", "Not healthy (Fair or Poor)"], ordered=True
    )
    grouped = grouped.sort_values("Health grouping")
    fig2 = px.bar(grouped, x="Health grouping", y="Weighted percent", text="Weighted percent",
                  color="Health grouping",
                  color_discrete_map={"Healthy (Excellent / Very good / Good)": HEALTHY,
                                      "Not healthy (Fair or Poor)": NOT_HEALTHY})
    fig2.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig2.update_layout(xaxis_title="", yaxis_title="% of people", showlegend=False,
                       yaxis_range=[0, max(10, grouped["Weighted percent"].max()*1.2)])
    style_fig(fig2)
    st.plotly_chart(fig2, width='stretch')
 
    st.write("")
    st.write(
        "Next, explore how each factor is associated with overall general health and mental health. "
        "The final analysis then puts all of the factors into one model together."
    )
    st.write("Use the tabs across the top or the Next page button below to continue through the project.")

elif page == "Circumstances & Health":
    circumstance_factors = CIRCUMSTANCE_FACTOR_DEFINITIONS
    section_title(
        "Circumstances",
        "Circumstances and health",
        "Explore how financial resources, education, employment, healthcare access, and neighborhood conditions relate to health."
    )
    st.write(
        "Circumstances describe the social, economic, and environmental conditions that shape "
        "the options and resources available to people. These factors are not simply individual choices. "
        "Select a factor below to compare its response categories with overall and mental health."
    )
    render_factor_comparison(circumstance_factors)
 
elif page == "Lifestyle & Health":
    lifestyle_factors = LIFESTYLE_FACTOR_DEFINITIONS
    section_title(
        "Lifestyle",
        "Lifestyle and health",
        "Explore five lifestyle factors and compare each one with overall general health and mental health."
    )
    render_factor_comparison(lifestyle_factors)
 
elif page == "Circumstances & Lifestyle":
    section_title(
        "Even habits follow circumstances",
        "Do circumstances shape lifestyle?",
        "If lifestyle were purely a personal choice, healthy habits would look about the same whatever "
        "someone's income, education, or situation. This page checks whether they do. Start with exercise "
        "by household income, then try other pairs."
    )
    behavior_options = {HEALTHY_BEHAVIOR[v][0]: v for v in
                        (next((c for c in candidates if c in data.columns and c in HEALTHY_BEHAVIOR), None)
                         for candidates in LIFESTYLE_FACTOR_DEFINITIONS.values()) if v}
    circumstance_options = {name: next((c for c in candidates if c in data.columns), None)
                            for name, candidates in CIRCUMSTANCE_FACTOR_DEFINITIONS.items()}
    circumstance_options = {k: v for k, v in circumstance_options.items() if v}
    if not behavior_options or not circumstance_options:
        st.warning("The lifestyle or circumstance variables needed for this page were not found.")
    else:
        pick_left, pick_right = st.columns(2)
        behavior_names = list(behavior_options)
        circumstance_names = list(circumstance_options)
        behavior_name = pick_left.selectbox(
            "Healthy habit", behavior_names,
            index=behavior_names.index("Exercised in the past 30 days") if "Exercised in the past 30 days" in behavior_names else 0)
        circumstance_name = pick_right.selectbox(
            "Circumstance", circumstance_names,
            index=circumstance_names.index("Household income") if "Household income" in circumstance_names else 0)
        habit_label, habit_phrase, habit = behavior_by_circumstance(behavior_options[behavior_name],
                                                      circumstance_options[circumstance_name])
        if habit.empty:
            st.info("There are not enough valid responses to display this comparison.")
        else:
            fig = px.bar(habit, x="Percent", y="Group", orientation="h", text="Percent",
                         category_orders={"Group": list(habit["Group"])},
                         hover_data={"Respondents": ":,", "Group": False, "Percent": ":.1f"})
            fig.update_traces(marker_color=LIFESTYLE, marker_line_width=0, texttemplate="%{text:.1f}%",
                              textposition="outside", textfont_color=INK, cliponaxis=False)
            fig.update_layout(xaxis_title=f"% of people who: {habit_label.lower()}", yaxis_title="",
                              xaxis_range=[0, 100], bargap=0.6, height=max(240, 34 * len(habit) + 110))
            st.plotly_chart(style_fig(fig), width="stretch")
            low = habit.loc[habit["Percent"].idxmin()]
            high = habit.loc[habit["Percent"].idxmax()]
            gap = high["Percent"] - low["Percent"]
            relative = (high["Percent"] / low["Percent"] - 1) * 100 if low["Percent"] > 0 else float("nan")
            if gap >= 5 and np.isfinite(relative):
                headline = f"{relative:.0f}% more likely"
                verdict = (f"If {habit_label.lower()} were purely a personal choice, these bars would be about "
                           "the same length.")
            else:
                headline = f"{gap:.0f}-point gap"
                verdict = "For this pair the habit is spread fairly evenly across groups."
            st.markdown(
                f"<div class='note note-life' style='display:flex;gap:22px;align-items:center'>"
                f"<div style='font-family:Fraunces,serif;font-weight:700;font-size:2.4rem;color:{LIFE_DARK};"
                f"line-height:1;white-space:nowrap'>{headline.split(' ')[0]}<div style='font-family:Nunito,sans-serif;"
                f"font-size:.8rem;font-weight:700'>{' '.join(headline.split(' ')[1:])}</div></div>"
                f"<div>People in the group <strong>{html_safe(high['Group'])}</strong> ({high['Percent']:.1f}%) were "
                f"{relative:.0f}% more likely to say they {habit_phrase} than people in the group "
                f"<strong>{html_safe(low['Group'])}</strong> ({low['Percent']:.1f}%). {verdict}</div></div>"
                if gap >= 5 and np.isfinite(relative) else
                f"<div class='note note-life'>{headline}. {verdict}</div>",
                unsafe_allow_html=True)

        with st.expander("See every habit against every circumstance"):
            grid = []
            for c_name, c_var in circumstance_options.items():
                for b_name, b_var in behavior_options.items():
                    _, _, table = behavior_by_circumstance(b_var, c_var)
                    if len(table) >= 2:
                        grid.append({"Circumstance": c_name, "Healthy habit": b_name,
                                     "Gap (points)": table["Percent"].max() - table["Percent"].min()})
            if grid:
                grid = pd.DataFrame(grid).pivot(index="Circumstance", columns="Healthy habit", values="Gap (points)")
                heat = px.imshow(grid.round(0), text_auto=True, aspect="auto",
                                 color_continuous_scale=["#F4EFE0", "#B7C084", "#4F5E22"])
                heat.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="", height=420)
                st.plotly_chart(style_fig(heat), width="stretch")
                st.caption("Each number is the gap in percentage points between the circumstance groups with "
                           "the highest and lowest share doing that habit. Darker means a bigger gap.")
 
elif page == "Try It Yourself":
    section_title(
        "Try it yourself",
        "Explore your own picture",
        "Pick your answers below to see your chance of good health, and how much it would change "
        "with healthier habits or better life circumstances."
    )
    model = load_association_results()
    if model is not None:
        def choose(variables, column, prefix):
            answers = {}
            with column:
                for v in variables:
                    options = model["levels"][v]
                    default = model["most_common"][v]
                    answers[v] = st.selectbox(VARIABLE_FACTOR.get(v, v), options,
                                              index=options.index(default) if default in options else 0,
                                              key=f"{prefix}_{v}")
            return answers
 
        left, right = st.columns(2)
        left.markdown("<span class='pill pill-life'>LIFESTYLE</span>", unsafe_allow_html=True)
        right.markdown("<span class='pill pill-circ'>CIRCUMSTANCES</span>", unsafe_allow_html=True)
        lifestyle_answers = choose(model["lifestyle_variables"], left, "you")
        circumstance_answers = choose(model["circumstance_variables"], right, "you")
 
        best_lifestyle = {v: model["baselines"][v] for v in model["lifestyle_variables"]}
        best_circumstances = {v: model["baselines"][v] for v in model["circumstance_variables"]}
        yours = predicted_percent(model, {**lifestyle_answers, **circumstance_answers})
        better_lifestyle = predicted_percent(model, {**best_lifestyle, **circumstance_answers})
        better_circumstances = predicted_percent(model, {**lifestyle_answers, **best_circumstances})
 
        st.divider()
        st.markdown(f"""
        <div class="headline">
          <div class="eyebrow">Your result</div>
          <div class="headline-claim">Your chance of good health: <strong>{yours:.0f}%</strong></div>
          <div class="headline-row">
            <div><span class="headline-num" style="color:{LIFE_DARK}">{better_lifestyle:.0f}%</span><br>
                 If you had the healthiest habits</div>
            <div><span class="headline-num" style="color:{CIRC_DARK}">{better_circumstances:.0f}%</span><br>
                 If you had the best life circumstances</div>
          </div>
        </div>""", unsafe_allow_html=True)
        habit_gain = better_lifestyle - yours
        circumstance_gain = better_circumstances - yours
        if max(habit_gain, circumstance_gain) < 1:
            verdict = "With these answers, you're already close to the best case on both sides."
        elif abs(habit_gain - circumstance_gain) < 1:
            verdict = "With these answers, better habits and better circumstances would help about the same."
        elif circumstance_gain > habit_gain:
            verdict = (f"With these answers, better life circumstances would help more "
                       f"(+{circumstance_gain:.0f} points) than healthier habits (+{habit_gain:.0f} points).")
        else:
            verdict = (f"With these answers, healthier habits would help more "
                       f"(+{habit_gain:.0f} points) than better life circumstances (+{circumstance_gain:.0f} points).")
        st.markdown(f"**{verdict}**")
 
elif page == "What Is Associated With Health?":
    section_title(
        "Putting it all together",
        "What is associated with better health?",
        "The earlier pages looked at one factor at a time, but the factors are tangled together: people "
        "with lower incomes, for example, are also more likely to smoke or lack insurance. This page "
        "puts every factor into one model, so each result already accounts for the others."
    )
 
    outcome_names = {"General health": "general"}
    if "MENTHLTH" in data.columns:
        outcome_names["Mental health"] = "mental"
    if hasattr(st, "segmented_control") and len(outcome_names) > 1:
        chosen = st.segmented_control("Outcome", list(outcome_names), default="General health",
                                      key="association_outcome") or "General health"
    else:
        chosen = st.selectbox("Outcome", list(outcome_names), key="association_outcome")
    outcome = outcome_names[chosen]
    outcome_info = OUTCOMES[outcome]
    st.caption(outcome_info["definition"])
 
    model = load_association_results(outcome)
    if model is not None:
        results = model["results"]
        predicted = model["predicted"]
        percent_label = outcome_info["percent"]
 
        # 1. The whole answer in one chart
        st.subheader("1. The answer at a glance")
        best_worst = model["best_worst"]
        if not best_worst.empty:
            chart = best_worst.copy()
            chart["Case"] = chart["Case"].map({"Worst": "Least favorable", "Best": "Most favorable"})
            fig = px.bar(
                chart, x="Predicted % healthy", y="Side", color="Case", orientation="h", barmode="group",
                text="Predicted % healthy",
                error_x=chart["Upper"] - chart["Predicted % healthy"],
                error_x_minus=chart["Predicted % healthy"] - chart["Lower"],
                color_discrete_map={"Least favorable": LIFESTYLE, "Most favorable": CIRCUMSTANCE},
                category_orders={"Side": ["Lifestyle", "Circumstances"],
                                 "Case": ["Least favorable", "Most favorable"]},
            )
            fig.update_traces(texttemplate="%{text:.0f}%", textposition="inside", insidetextanchor="start",
                              textfont_color=INK, marker_line_width=0,
                              error_x=dict(color=INK, thickness=1.2, width=4))
            fig.update_layout(xaxis_title=percent_label, yaxis_title="", xaxis_range=[0, 100],
                              bargap=0.35, height=330, legend_orientation="h", legend_y=-0.3)
            st.plotly_chart(style_fig(fig), width="stretch", key=f"glance_{outcome}")
            gaps = {row["Side"]: None for _, row in best_worst.iterrows()}
            for side in gaps:
                side_rows = best_worst[best_worst["Side"] == side].set_index("Case")
                gaps[side] = (side_rows.loc["Worst", "Predicted % healthy"], side_rows.loc["Best", "Predicted % healthy"])
            sentences = []
            for side in ["Circumstances", "Lifestyle"]:
                if side in gaps:
                    worst, best = gaps[side]
                    sentences.append(f"from the least to the most favorable <strong>{side.lower()}</strong>, "
                                     f"the predicted share {outcome_info['good']} goes from {worst:.0f}% to "
                                     f"{best:.0f}% (a gap of {best - worst:.0f} points)")
            if sentences:
                st.markdown("<div class='note'>Going " + "; going ".join(sentences) + ". In each case the "
                            "other side's answers are kept exactly as people gave them.</div>",
                            unsafe_allow_html=True)
            with st.expander("What counts as least and most favorable?"):
                st.write("For each factor on that side, the model picks the group with the lowest (least "
                         "favorable) or highest (most favorable) adjusted prediction, then applies all of "
                         "those groups at once. Thin lines are 95% confidence intervals.")
                st.dataframe(best_worst[["Side", "Case", "Groups"]], width="stretch", hide_index=True)
 
        # 2. The five factors that matter most
        st.subheader("2. The five factors with the biggest gaps")
        spans = []
        for factor, rows in predicted.groupby("Factor", sort=False):
            low, high = rows.loc[rows["Predicted % healthy"].idxmin()], rows.loc[rows["Predicted % healthy"].idxmax()]
            clear = results.loc[results["Factor"] == factor, "Clear difference"].any()
            spans.append({"Factor": factor, "Side": rows["Side"].iloc[0], "Low": low, "High": high,
                          "Gap": high["Predicted % healthy"] - low["Predicted % healthy"], "Clear": clear})
        spans = sorted(spans, key=lambda item: item["Gap"], reverse=True)[:5]
        for item in spans:
            pill = "pill-life" if item["Side"] == "Lifestyle" else "pill-circ"
            note = "" if item["Clear"] else " <em>(no group differs clearly from the baseline)</em>"
            st.markdown(
                f"<p><span class='pill {pill}'>{item['Side'].upper()}</span> "
                f"<strong>{item['Factor']}:</strong> the predicted share {outcome_info['good']} ranges from "
                f"{item['Low']['Predicted % healthy']:.0f}% for <em>{html_safe(item['Low']['Group'])}</em> to "
                f"{item['High']['Predicted % healthy']:.0f}% for <em>{html_safe(item['High']['Group'])}</em>, "
                f"a gap of <strong>{item['Gap']:.0f} points</strong>.{note}</p>",
                unsafe_allow_html=True)
        st.caption("Each gap is between the factor's lowest and highest group, with every other factor "
                   "kept as people answered. Gaps are rounded to whole points.")
 
        # 3. Everything else, tucked away
        with st.expander("See every factor"):
            st.write(
                "Pick a side, then click through the factors. Each bar is the predicted share if everyone "
                "were in that group, with all their other answers kept as they are. The grey bar is the "
                "baseline group, and the thin lines are 95% confidence intervals."
            )
            tab_life, tab_circ = st.tabs(["Lifestyle factors", "Circumstances"])
            for tab, side, color in ((tab_life, "Lifestyle", LIFESTYLE), (tab_circ, "Circumstances", CIRCUMSTANCE)):
                with tab:
                    side_results = results[results["Side"] == side]
                    if side_results.empty:
                        st.info("No estimates were available for this side.")
                        continue
                    factors = list(dict.fromkeys(side_results["Factor"]))
                    for factor_tab, factor in zip(st.tabs(factors), factors):
                        with factor_tab:
                            factor_results = side_results[side_results["Factor"] == factor]
                            st.caption(f"Every group below is compared with: "
                                       f"**{md_safe(factor_results['Compared with'].iloc[0])}**")
                            factor_predicted = predicted[predicted["Factor"] == factor]
                            st.plotly_chart(predicted_health_chart(factor_predicted, color, percent_label),
                                            width="stretch", key=f"predicted_{outcome}_{side}_{factor}")
                            table = factor_predicted.merge(
                                factor_results[["Group", "In plain words", "Odds ratio", "95% CI"]],
                                on="Group", how="left")
                            baseline_value = factor_predicted.loc[factor_predicted["Baseline"], "Predicted % healthy"].iloc[0]
                            table["Difference from baseline"] = table.apply(
                                lambda r: "Baseline" if r["Baseline"]
                                else f"{r['Predicted % healthy'] - baseline_value:+.1f} points", axis=1)
                            table["Predicted % (95% CI)"] = table.apply(
                                lambda r: f"{r['Predicted % healthy']:.1f}% ({r['Lower']:.1f}–{r['Upper']:.1f})", axis=1)
                            table["In plain words"] = table["In plain words"].fillna("Baseline group")
                            table.loc[table["Baseline"], "Odds ratio"] = 1.0
                            table["95% CI"] = table["95% CI"].fillna("—")
                            st.dataframe(
                                table[["Group", "Predicted % (95% CI)", "Difference from baseline",
                                       "In plain words", "Odds ratio", "95% CI"]]
                                .rename(columns={"95% CI": "Odds ratio 95% CI"})
                                .style.format({"Odds ratio": "{:.2f}"}, na_rep="—"),
                                width="stretch", hide_index=True, height=35 * (len(table) + 1) + 3,
                            )
 
        with st.expander("Technical details"):
            st.write(
                f"**Respondents:** {model['eligible_n']:,} had a valid answer for this outcome and a "
                f"positive survey weight; {model['complete_n']:,} of them answered every selected "
                "question and are used in the model."
            )
            st.write("**Baseline group for each factor:**")
            st.dataframe(pd.DataFrame(model["references"].items(), columns=["Factor", "Baseline group"]),
                         width="stretch", hide_index=True)
            st.write(
                f"**Model:** weighted multivariable logistic regression. {outcome_info['definition']} "
                "It uses the final weight _LLCPWT and the same factor groups as the earlier pages. "
                f"**Variance:** {model['covariance_method']}. Finite-population corrections and every "
                "detail of CDC's procedures are not reproduced, so treat the confidence intervals as "
                "exploratory. Odds ratios below 1 mean lower odds of the good outcome than the baseline group."
            )
            st.dataframe(
                results[["Factor", "BRFSS variable", "Group", "Compared with", "Respondents in group",
                         "Odds ratio", "95% CI", "p-value"]]
                .style.format({"Odds ratio": "{:.3f}", "p-value": "{:.3g}"}),
                width="stretch", hide_index=True,
            )
 
    st.markdown(
        "<div class='note'><strong>Important limitation:</strong> These data are observational and "
        "cross-sectional. The results describe associations, not cause and effect. Poor health can "
        "also shape circumstances, for example by making it harder to work.</div>",
        unsafe_allow_html=True,
    )
 
elif page == "Conclusion":
    section_title(
        "Conclusion",
        "So, is your health really your choice?",
        "Health is connected to both the habits people report and the circumstances they live in."
    )
    st.write(
        "This project compared five lifestyle factors (sleep, exercise, fruit, vegetables, and smoking) with "
        "nine circumstances: income, food insecurity, housing bills, transportation, education, employment, "
        "neighborhood safety, cost of care, and health coverage."
    )

    model = load_association_results()
    if model is not None and not model["results"].empty:
        show_headline(model, numbers=(1, 2))
        predicted = model["predicted"]
        spans = []
        for factor, rows in predicted.groupby("Factor", sort=False):
            low = rows.loc[rows["Predicted % healthy"].idxmin()]
            high = rows.loc[rows["Predicted % healthy"].idxmax()]
            spans.append((high["Predicted % healthy"] - low["Predicted % healthy"], factor, rows["Side"].iloc[0], low, high))
        spans = sorted(spans, key=lambda item: item[0], reverse=True)[:5]
        if spans:
            kicker("The factors with the biggest gaps", 3)
            for gap, factor, side, low, high in spans:
                pill = "pill-life" if side == "Lifestyle" else "pill-circ"
                st.markdown(
                    f"<p><span class='pill {pill}'>{side.upper()}</span> <strong>{html_safe(factor)}:</strong> "
                    f"{low['Predicted % healthy']:.0f}% predicted good health for <em>{html_safe(low['Group'])}</em> "
                    f"vs. {high['Predicted % healthy']:.0f}% for <em>{html_safe(high['Group'])}</em>, "
                    f"a gap of <strong>{gap:.0f} points</strong>.</p>",
                    unsafe_allow_html=True)

    st.markdown(
        "<div class='footer'><div class='kicker'>So, is it your choice?</div>"
        "<h2>Health is personal, but it is also shaped by the opportunities and resources available to us.</h2>"
        "<ul><li><strong>Both sides matter</strong>, and together they explain the most.</li>"
        "<li><strong>Opportunity is not equal</strong>: circumstances set the wider range.</li>"
        "<li><strong>Association, not causation</strong>: these are patterns, not proof.</li></ul>"
        "<div class='limits'><strong>Limits:</strong> observational, cross-sectional, self-reported; poor health "
        "can also shape circumstances. <strong>Source:</strong> CDC Behavioral Risk Factor Surveillance System "
        "(BRFSS), 2025.</div></div>",
        unsafe_allow_html=True,
    )


def _navigate_to_page(target_page):
    st.session_state["page_navigation"] = target_page
    st.session_state["scroll_to_top"] = True
    st.session_state["scroll_count"] = st.session_state.get("scroll_count", 0) + 1
 
 
if page in PAGE_ORDER and page != PAGE_ORDER[-1]:
    next_page = PAGE_ORDER[PAGE_ORDER.index(page) + 1]
    st.divider()
    nav_spacer, nav_button_col = st.columns([5, 1])
    with nav_button_col:
        st.button(
            f"Next page →",
            key=f"next_page_{PAGE_ORDER.index(page)}",
            type="primary",
            help=f"Continue to {next_page}",
            on_click=_navigate_to_page,
            args=(next_page,),
            width="stretch",
        )


# After "Next page", jump to the top of the new page. Streamlit keeps the old
# scroll position on its own, so a tiny script scrolls the page back up.
if st.session_state.pop("scroll_to_top", False):  # only right after the click
    import streamlit.components.v1 as components
    components.html(
        f"""<script>
        // run {st.session_state.get("scroll_count", 0)}
        const doc = window.parent.document;
        const targets = [doc.querySelector('[data-testid="stMain"]'), doc.querySelector('section.main'),
                         doc.querySelector('[data-testid="stAppViewContainer"]'), doc.scrollingElement];
        const up = () => {{ targets.forEach(t => t && t.scrollTo({{top: 0, behavior: "auto"}}));
                           window.parent.scrollTo(0, 0); }};
        up(); setTimeout(up, 50); setTimeout(up, 250);
        </script>""",
        height=0,
    )


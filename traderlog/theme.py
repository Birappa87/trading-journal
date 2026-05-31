THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,300&family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --bg:       #0b0e17;
    --surf:     #131825;
    --surf2:    #181e2e;
    --border:   #1c2235;
    --border2:  #242c42;
    --green:    #39d98a;
    --red:      #ff5b5b;
    --gold:     #f5c842;
    --blue:     #4a9eff;
    --purple:   #a78bfa;
    --text:     #dce1f0;
    --muted:    #4a5270;
    --muted2:   #6b7490;
}

/* ── Global ─────────────────────────────────────────── */
html, body, [class*="css"], .stApp {
    font-family: 'DM Sans', sans-serif !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}
.stApp { background: var(--bg) !important; }
.main .block-container { padding-top: 1.5rem !important; max-width: 1400px !important; }

/* ── Sidebar ─────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: var(--surf) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }
section[data-testid="stSidebar"] .stRadio label {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: var(--muted2) !important;
    padding: 0.5rem 0.25rem !important;
    cursor: pointer;
    transition: color 0.15s;
}
section[data-testid="stSidebar"] .stRadio label:hover { color: var(--green) !important; }
[data-testid="stSidebarNav"] { display: none !important; }

/* ── Headers ─────────────────────────────────────────── */
h1, h2, h3, h4 { 
    font-family: 'Playfair Display', serif !important; 
    color: var(--text) !important; 
}

/* ── Metric cards ────────────────────────────────────── */
.metric-card {
    background: var(--surf);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s, transform 0.2s;
}
.metric-card:hover { border-color: var(--border2); transform: translateY(-1px); }
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent-color, var(--green));
    opacity: 0.6;
}
.metric-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--muted2);
    margin-bottom: 0.5rem;
}
.metric-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.9rem;
    font-weight: 900;
    line-height: 1;
    margin-bottom: 0.25rem;
}
.metric-sub {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: var(--muted2);
}

/* ── Trade cards ─────────────────────────────────────── */
.trade-card {
    background: var(--surf);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
    border-left: 3px solid var(--border);
    transition: border-color 0.15s;
}
.trade-card.win  { border-left-color: var(--green); }
.trade-card.loss { border-left-color: var(--red);   }
.trade-card:hover { border-color: var(--border2); }

/* ── Buttons ─────────────────────────────────────────── */
.stButton > button {
    background: var(--green) !important;
    color: #080b11 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.6rem !important;
    transition: opacity 0.15s, transform 0.1s !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }
.stButton > button:active { transform: translateY(0) !important; }

/* ── Danger button ─────────────────────────────────── */
.btn-danger > button {
    background: rgba(255,91,91,0.15) !important;
    color: var(--red) !important;
    border: 1px solid rgba(255,91,91,0.3) !important;
}

/* ── Form inputs ─────────────────────────────────────── */
.stTextInput input, .stTextArea textarea,
.stNumberInput input, .stSelectbox > div > div {
    background: var(--surf2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: rgba(57,217,138,0.5) !important;
    box-shadow: 0 0 0 3px rgba(57,217,138,0.1) !important;
}
label { color: var(--muted2) !important; font-size: 0.8rem !important; }

/* ── Select slider ───────────────────────────────────── */
.stSlider [data-testid="stSlider"] > div > div { background: var(--green) !important; }

/* ── Tabs ────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surf);
    border-radius: 10px;
    gap: 2px;
    padding: 4px;
    border-bottom: none !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    border-radius: 8px !important;
    color: var(--muted2) !important;
    border: none !important;
    padding: 0.5rem 1rem !important;
}
.stTabs [aria-selected="true"] {
    background: var(--border) !important;
    color: var(--green) !important;
}

/* ── Expanders ───────────────────────────────────────── */
details { border: 1px solid var(--border) !important; border-radius: 10px !important; }
summary {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.06em !important;
    padding: 0.7rem 1rem !important;
    color: var(--muted2) !important;
}

/* ── Dataframe ───────────────────────────────────────── */
.stDataFrame { border-radius: 10px; overflow: hidden; }
.stDataFrame table { background: var(--surf) !important; }
.stDataFrame th { 
    background: var(--surf2) !important; 
    font-family: 'DM Mono', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: var(--muted2) !important;
}
.stDataFrame td { font-size: 0.82rem !important; color: var(--text) !important; }

/* ── Info / Warning / Error ──────────────────────────── */
.stAlert { border-radius: 10px !important; border: none !important; }
[data-testid="stNotification"] { background: var(--surf2) !important; }

/* ── Divider ─────────────────────────────────────────── */
hr { border-color: var(--border) !important; margin: 1.2rem 0 !important; }

/* ── Insight cards ───────────────────────────────────── */
.insight-high {
    background: rgba(255,91,91,0.06);
    border: 1px solid rgba(255,91,91,0.25);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
}
.insight-medium {
    background: rgba(245,200,66,0.06);
    border: 1px solid rgba(245,200,66,0.2);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
}
.insight-low {
    background: rgba(57,217,138,0.06);
    border: 1px solid rgba(57,217,138,0.2);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
}

/* ── Page header ─────────────────────────────────────── */
.page-header {
    display: flex;
    align-items: baseline;
    gap: 1rem;
    margin-bottom: 1.8rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid var(--border);
}
.page-title {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    font-weight: 900;
    color: var(--text);
    margin: 0;
}
.page-sub {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--muted);
}

/* ── Tag pills ───────────────────────────────────────── */
.tag {
    display: inline-block;
    background: var(--border);
    color: var(--muted2);
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border-radius: 20px;
    padding: 2px 9px;
    margin-right: 4px;
}
.tag-green { background: rgba(57,217,138,0.12); color: var(--green); }
.tag-red   { background: rgba(255,91,91,0.12);  color: var(--red);   }
.tag-gold  { background: rgba(245,200,66,0.12); color: var(--gold);  }

/* ── Scrollbar ───────────────────────────────────────── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 10px; }

/* ── Multiselect ─────────────────────────────────────── */
.stMultiSelect > div { background: var(--surf2) !important; border-radius: 8px !important; }
.stMultiSelect span { font-size: 0.75rem !important; }

/* ── File uploader ───────────────────────────────────── */
[data-testid="stFileUploader"] {
    border: 1px dashed var(--border2) !important;
    border-radius: 10px !important;
    background: var(--surf2) !important;
}

/* ── Screenshot gallery ──────────────────────────────── */
.screenshot-frame {
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
    background: var(--surf2);
}

/* ── Sidebar stat row ────────────────────────────────── */
.stat-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.3rem 0;
    border-bottom: 1px solid var(--border);
}
.stat-row:last-child { border-bottom: none; }
</style>
"""

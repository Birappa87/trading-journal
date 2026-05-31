"""
TraderLog — Professional Trading Journal & Analytics
Run with:  uv run streamlit run traderlog/app.py
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime
from pathlib import Path
from PIL import Image

from traderlog.data import (
    load_data, save_data, save_screenshot, get_screenshot_path,
    delete_trade, new_trade_id,
)
from traderlog.analytics import (
    compute_stats, fig_equity_curve, fig_pnl_bars, fig_win_donut,
    fig_setup_breakdown, fig_emotion_pnl, fig_day_of_week,
    fig_monthly_heatmap, mistake_analysis,
)
from traderlog.theme import THEME_CSS

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TraderLog",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(THEME_CSS, unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "data" not in st.session_state:
    st.session_state.data = load_data()
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

data = st.session_state.data


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def page_header(title: str, sub: str):
    st.markdown(f"""
    <div class="page-header">
        <span class="page-title">{title}</span>
        <span class="page-sub">{sub}</span>
    </div>
    """, unsafe_allow_html=True)


def metric_card(label, value, sub="", color="var(--green)"):
    st.markdown(f"""
    <div class="metric-card" style="--accent-color:{color};">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="color:{color};">{value}</div>
        <div class="metric-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def fmt_pnl(v: float) -> str:
    sign = "+" if v >= 0 else ""
    return f"{sign}₹{v:,.0f}"


def pnl_color(v: float) -> str:
    return "var(--green)" if v >= 0 else "var(--red)"


def json_str(d: dict) -> str:
    import json
    return json.dumps(d, default=str)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""
    <div style="padding:1.2rem 0 1.6rem;">
        <div style="font-family:'Playfair Display',serif;font-size:1.6rem;font-weight:900;color:#dce1f0;">
            TraderLog
        </div>
        <div style="font-family:'DM Mono',monospace;font-size:0.62rem;letter-spacing:0.18em;
                    color:#4a5270;text-transform:uppercase;margin-top:3px;">
            Professional Journal System
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "nav",
        ["Dashboard", "Log Trade", "Daily Journal", "Mistake Analysis", "Insights Library", "Trade History"],
        label_visibility="collapsed",
    )

    st.markdown("<hr style='margin:1.2rem 0;'>", unsafe_allow_html=True)

    trades = data["trades"]
    stats  = compute_stats(trades)

    def sidebar_stat(label, value, color="#dce1f0"):
        st.markdown(f"""
        <div class="stat-row">
            <span style="font-family:'DM Sans',sans-serif;font-size:0.78rem;color:#4a5270;">{label}</span>
            <span style="font-family:'DM Mono',monospace;font-size:0.78rem;color:{color};font-weight:500;">{value}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.62rem;letter-spacing:0.14em;color:#4a5270;text-transform:uppercase;margin-bottom:0.7rem;'>Performance</div>", unsafe_allow_html=True)
    sidebar_stat("Total Trades",    stats["total_trades"])
    sidebar_stat("Win Rate",        f"{stats['win_rate']:.1f}%",       "#39d98a")
    sidebar_stat("Total P&L",       fmt_pnl(stats["total_pnl"]),       pnl_color(stats["total_pnl"]))
    sidebar_stat("Profit Factor",   f"{min(stats['profit_factor'], 99):.2f}", "#f5c842")
    sidebar_stat("Avg R:R",         f"{stats['rr_ratio']:.2f}")
    sidebar_stat("Best Setup",      stats["best_setup"],                "#4a9eff")
    sidebar_stat("Win Streak",      f"{stats['streak']}  trades",       "#39d98a")
    sidebar_stat("Journal Entries", len(data["journal"]))

    if stats["worst_emotion"] != "—":
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background:rgba(255,91,91,0.08);border:1px solid rgba(255,91,91,0.2);
                    border-radius:8px;padding:0.6rem 0.8rem;margin-top:0.5rem;">
            <div style="font-family:'DM Mono',monospace;font-size:0.62rem;letter-spacing:0.12em;
                        color:#ff5b5b;text-transform:uppercase;margin-bottom:3px;">⚠ Danger Emotion</div>
            <div style="font-size:0.8rem;color:#dce1f0;">{stats['worst_emotion']}</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

if page == "Dashboard":
    page_header("Dashboard", "Your trading command centre")

    if not trades:
        st.info("No trades yet. Head to **Log Trade** to add your first entry.")
        st.stop()

    # ── Top KPIs ──────────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: metric_card("Total P&L",       fmt_pnl(stats["total_pnl"]),             color=pnl_color(stats["total_pnl"]))
    with c2: metric_card("Win Rate",        f"{stats['win_rate']:.1f}%",              sub=f"{stats['wins']}W / {stats['losses']}L")
    with c3: metric_card("Profit Factor",   f"{min(stats['profit_factor'],99):.2f}",  sub="gross profit / gross loss", color="var(--gold)")
    with c4: metric_card("Avg R:R",         f"{stats['rr_ratio']:.2f}",               sub=f"avg win ₹{stats['avg_win']:,.0f}", color="var(--blue)")
    with c5: metric_card("Max Win",         fmt_pnl(stats["max_win"]),                sub=f"Max loss {fmt_pnl(stats['max_loss'])}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts row 1 ─────────────────────────────────────────────────────────
    col1, col2 = st.columns([2, 1])
    with col1:
        st.plotly_chart(fig_equity_curve(trades), use_container_width=True, config={"displayModeBar": False})
    with col2:
        st.plotly_chart(fig_win_donut(stats), use_container_width=True, config={"displayModeBar": False})

    # ── Charts row 2 ─────────────────────────────────────────────────────────
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(fig_pnl_bars(trades), use_container_width=True, config={"displayModeBar": False})
    with col4:
        st.plotly_chart(fig_day_of_week(trades), use_container_width=True, config={"displayModeBar": False})

    # ── Charts row 3 ─────────────────────────────────────────────────────────
    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(fig_setup_breakdown(trades), use_container_width=True, config={"displayModeBar": False})
    with col6:
        st.plotly_chart(fig_monthly_heatmap(trades), use_container_width=True, config={"displayModeBar": False})

    # ── Quick mistake alert ───────────────────────────────────────────────────
    mistakes = mistake_analysis(trades)
    if mistakes:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("### ⚠️ Flagged Issues")
        for m in mistakes[:3]:
            cls = f"insight-{m['severity']}"
            st.markdown(f"""
            <div class="{cls}">
                <div style="font-weight:600;font-size:0.9rem;margin-bottom:4px;">{m['icon']}  {m['title']}</div>
                <div style="font-size:0.82rem;color:#6b7490;">{m['detail']}</div>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE — LOG TRADE
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Log Trade":
    page_header("Log Trade", "Record your execution")

    with st.form("trade_form", clear_on_submit=True):
        st.markdown("#### Trade Details")
        c1, c2, c3 = st.columns(3)
        with c1:
            trade_date = st.date_input("Date", value=date.today())
            instrument = st.text_input("Instrument / Symbol", placeholder="NIFTY, RELIANCE, BTCUSDT…")
        with c2:
            direction = st.selectbox("Direction", ["Long", "Short"])
            setup     = st.text_input("Setup / Strategy", placeholder="Breakout, Mean Reversion, Gap Fill…")
        with c3:
            timeframe = st.selectbox("Timeframe", [
                "Scalp (< 5 min)", "Intraday (15m – 1H)", "Swing (Daily)", "Positional (Weekly+)"])
            market_condition = st.selectbox("Market Condition", [
                "Trending Up", "Trending Down", "Ranging / Sideways", "Volatile / News-driven", "Pre/Post-Market"])

        st.markdown("#### Prices & Size")
        c4, c5, c6, c7 = st.columns(4)
        with c4: entry_price = st.number_input("Entry Price ₹",  min_value=0.0, format="%.2f")
        with c5: exit_price  = st.number_input("Exit Price ₹",   min_value=0.0, format="%.2f")
        with c6: stop_loss   = st.number_input("Stop Loss ₹",    min_value=0.0, format="%.2f")
        with c7: target      = st.number_input("Target ₹",       min_value=0.0, format="%.2f")

        c8, c9, c10 = st.columns(3)
        with c8:  quantity = st.number_input("Qty / Lots", min_value=0.0, format="%.2f", value=1.0)
        with c9:  pnl      = st.number_input("P&L ₹ (actual, after charges)", format="%.2f")
        with c10: charges  = st.number_input("Brokerage & Charges ₹", min_value=0.0, format="%.2f")

        st.markdown("#### Psychology & Process")
        emotions = st.multiselect(
            "Emotional State During Trade",
            ["Calm & Focused", "FOMO", "Overconfident", "Anxious / Nervous",
             "Revenge Trading", "Patient", "Greedy", "Disciplined",
             "Hesitant", "Tired / Distracted", "Euphoric", "Fearful"],
        )
        rule_followed = st.radio("Did you follow your trading rules?", ["Yes ✅", "Partially ⚠️", "No ❌"], horizontal=True)

        c11, c12 = st.columns(2)
        with c11:
            pre_analysis = st.text_area("Pre-Trade Analysis / Thesis",
                placeholder="Why did you enter? What was the edge? Key levels / confluences?", height=110)
            execution_notes = st.text_area("Execution & Management Notes",
                placeholder="How did you manage the trade? Scale in/out? Did you move stop?", height=110)
        with c12:
            what_went_right = st.text_area("What Went Right ✅",
                placeholder="Any part of execution you're proud of?", height=110)
            what_went_wrong = st.text_area("What Went Wrong / Lessons ❌",
                placeholder="Mistakes, missed exits, impulsive entries…", height=110)

        rating = st.slider("Trade Quality (process, NOT P&L) — 1 poor · 10 perfect", 1, 10, 7)

        st.markdown("#### Screenshots")
        screenshots = st.file_uploader(
            "Upload chart screenshots (before / during / after)",
            type=["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
        )

        submitted = st.form_submit_button("💾  Save Trade", use_container_width=False)
        if submitted:
            if not instrument.strip():
                st.error("Instrument / Symbol is required.")
            else:
                tid = new_trade_id()
                screenshot_paths = []
                for i, ss in enumerate(screenshots or []):
                    # give each screenshot a unique id: tradeid_0, tradeid_1…
                    class _fake_file:
                        pass
                    fake = type("F", (), {"name": f"_{i}{Path(ss.name).suffix}", "getbuffer": ss.getbuffer})()
                    p = save_screenshot(f"{tid}_{i}", fake)
                    screenshot_paths.append(p)

                trade = {
                    "id": tid,
                    "date": str(trade_date),
                    "instrument": instrument.strip().upper(),
                    "direction": direction,
                    "setup": setup,
                    "timeframe": timeframe,
                    "market_condition": market_condition,
                    "entry_price": entry_price,
                    "exit_price": exit_price,
                    "stop_loss": stop_loss,
                    "target": target,
                    "quantity": quantity,
                    "pnl": pnl,
                    "charges": charges,
                    "emotions": emotions,
                    "rule_followed": rule_followed,
                    "pre_analysis": pre_analysis,
                    "execution_notes": execution_notes,
                    "what_went_right": what_went_right,
                    "what_went_wrong": what_went_wrong,
                    "rating": rating,
                    "screenshots": screenshot_paths,
                }
                data["trades"].append(trade)
                save_data(data)
                st.session_state.data = data
                color = "var(--green)" if pnl >= 0 else "var(--red)"
                sign  = "+" if pnl >= 0 else ""
                st.success(f"✓  Trade saved — {instrument.upper()} {direction}  |  {sign}₹{pnl:,.0f}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE — DAILY JOURNAL
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Daily Journal":
    page_header("Daily Journal", "Market narrative & mindset")

    tab_write, tab_read = st.tabs(["Write Today's Entry", "Past Entries"])

    with tab_write:
        with st.form("journal_form", clear_on_submit=True):
            c1, c2 = st.columns([1, 2])
            with c1:
                j_date = st.date_input("Date", value=date.today())
                mood   = st.select_slider(
                    "Mindset / Energy",
                    options=["Burnt Out", "Low", "Neutral", "Focused", "In the Zone"],
                    value="Focused",
                )
                overall_market = st.selectbox("Overall Market Today",
                    ["Bullish", "Bearish", "Mixed / Sideways", "Volatile", "Holiday / Half-day"])
            with c2:
                market_summary = st.text_area("Market Summary", height=130,
                    placeholder="What happened today across indices, sectors, global cues?")

            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                key_observations = st.text_area("Key Observations / Edge Spotted", height=110,
                    placeholder="Patterns, anomalies, sector rotation, FII/DII data…")
                mindset_notes = st.text_area("Mindset & Discipline Notes", height=110,
                    placeholder="Were you patient? Did fear or greed influence any decision?")
            with col2:
                plan_tomorrow = st.text_area("Plan for Tomorrow", height=110,
                    placeholder="Setups on watchlist, key levels, earnings, events to watch…")
                lessons = st.text_area("Key Lessons Today", height=110,
                    placeholder="What did the market teach you today?")

            st.markdown("---")
            c3, c4 = st.columns(2)
            with c3: gratitude = st.text_input("One thing done well ✅", placeholder="Small wins matter…")
            with c4: improve   = st.text_input("One thing to fix tomorrow 🎯", placeholder="Specific and actionable…")

            if st.form_submit_button("💾  Save Journal Entry", use_container_width=False):
                entry = {
                    "id": datetime.now().isoformat(),
                    "date": str(j_date),
                    "mood": mood,
                    "overall_market": overall_market,
                    "market_summary": market_summary,
                    "key_observations": key_observations,
                    "mindset_notes": mindset_notes,
                    "plan_tomorrow": plan_tomorrow,
                    "lessons": lessons,
                    "gratitude": gratitude,
                    "improve": improve,
                }
                data["journal"].append(entry)
                save_data(data)
                st.success("✓  Journal entry saved.")

    with tab_read:
        if not data["journal"]:
            st.info("No journal entries yet.")
        else:
            search_j = st.text_input("Search entries", placeholder="keyword…")
            entries  = sorted(data["journal"], key=lambda x: x["date"], reverse=True)
            if search_j:
                entries = [e for e in entries if search_j.lower() in json_str(e).lower()]

            for e in entries:
                mood_icon = {"Burnt Out": "😴", "Low": "😕", "Neutral": "😐",
                             "Focused": "🎯", "In the Zone": "🔥"}.get(e.get("mood",""), "📔")
                with st.expander(f"{mood_icon}  {e['date']}  ·  {e.get('mood','')}  ·  {e.get('overall_market','')}"):
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        if e.get("market_summary"):
                            st.markdown("**📰 Market Summary**")
                            st.write(e["market_summary"])
                        if e.get("key_observations"):
                            st.markdown("**🔍 Key Observations**")
                            st.write(e["key_observations"])
                        if e.get("mindset_notes"):
                            st.markdown("**🧠 Mindset Notes**")
                            st.write(e["mindset_notes"])
                    with cc2:
                        if e.get("plan_tomorrow"):
                            st.markdown("**📋 Plan for Tomorrow**")
                            st.write(e["plan_tomorrow"])
                        if e.get("lessons"):
                            st.markdown("**📚 Lessons**")
                            st.write(e["lessons"])
                    if e.get("gratitude") or e.get("improve"):
                        st.markdown("---")
                        if e.get("gratitude"): st.success(f"✅  {e['gratitude']}")
                        if e.get("improve"):   st.warning(f"🎯  {e['improve']}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE — MISTAKE ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Mistake Analysis":
    page_header("Mistake Analysis", "Where your edge breaks down")

    if not trades:
        st.info("No trades yet. Log some trades first.")
        st.stop()

    mistakes = mistake_analysis(trades)

    if not mistakes:
        st.success("🎉  No significant patterns of mistakes detected yet. Keep logging!")
    else:
        st.markdown(f"""
        <div style="background:rgba(255,91,91,0.06);border:1px solid rgba(255,91,91,0.2);
                    border-radius:12px;padding:1rem 1.4rem;margin-bottom:1.5rem;">
            <span style="font-family:'DM Mono',monospace;font-size:0.72rem;letter-spacing:0.12em;
                         color:#ff5b5b;text-transform:uppercase;">
                ⚠  {len(mistakes)} issue{'s' if len(mistakes)>1 else ''} detected — review carefully
            </span>
        </div>
        """, unsafe_allow_html=True)
        for m in mistakes:
            cls = f"insight-{m['severity']}"
            st.markdown(f"""
            <div class="{cls}">
                <div style="font-size:1rem;font-weight:600;margin-bottom:6px;">{m['icon']}  {m['title']}</div>
                <div style="font-size:0.84rem;color:#6b7490;line-height:1.5;">{m['detail']}</div>
                <div style="margin-top:8px;">
                    <span class="tag tag-{'red' if m['severity']=='high' else 'gold'}">{m['type']}</span>
                    <span class="tag tag-{'red' if m['severity']=='high' else 'gold'}">{m['severity']} priority</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Deep Dives")

    tab_e, tab_s, tab_d = st.tabs(["Emotion Analysis", "Setup Analysis", "Day / Time Analysis"])

    with tab_e:
        st.plotly_chart(fig_emotion_pnl(trades), use_container_width=True, config={"displayModeBar": False})
        st.markdown("#### Low-Rated Trade Analysis")
        df = pd.DataFrame(trades)
        if "rating" in df.columns:
            df["pnl"] = df["pnl"].astype(float)
            df["rating"] = df["rating"].astype(int)
            avg_by_rating = df.groupby("rating")["pnl"].mean().reset_index()
            import plotly.express as px
            fig = px.bar(avg_by_rating, x="rating", y="pnl",
                         color="pnl", color_continuous_scale=["#ff5b5b", "#4a5270", "#39d98a"],
                         labels={"rating": "Trade Quality Rating", "pnl": "Avg P&L ₹"},
                         title="Avg P&L by Trade Quality Rating")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font=dict(color="#dce1f0"), coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with tab_s:
        st.plotly_chart(fig_setup_breakdown(trades), use_container_width=True, config={"displayModeBar": False})

    with tab_d:
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(fig_day_of_week(trades), use_container_width=True, config={"displayModeBar": False})
        with col2:
            st.plotly_chart(fig_monthly_heatmap(trades), use_container_width=True, config={"displayModeBar": False})


# ══════════════════════════════════════════════════════════════════════════════
# PAGE — INSIGHTS LIBRARY
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Insights Library":
    page_header("Insights Library", "Your personal edge playbook")

    tab_add, tab_view = st.tabs(["Add Insight", "Browse Library"])

    with tab_add:
        with st.form("insight_form", clear_on_submit=True):
            i_title = st.text_input("Insight / Rule Title",
                placeholder="e.g. 'Never hold NIFTY positions through RBI announcements'")
            c1, c2 = st.columns(2)
            with c1:
                category = st.selectbox("Category", [
                    "Price Action", "Risk Management", "Psychology",
                    "Macro / Fundamental", "Sector / Stock Specific",
                    "Options Flow", "System Rule", "Other"])
            with c2:
                confidence = st.slider("Confidence (1=hypothesis, 5=proven edge)", 1, 5, 3)
            tags = st.text_input("Tags (comma-separated)", placeholder="gap, opening-range, NIFTY, intraday")
            body = st.text_area("Detail / Evidence", height=160,
                placeholder="Describe the pattern, when it works, sample size, exceptions…")
            if st.form_submit_button("💾  Save Insight", use_container_width=False):
                if not i_title or not body:
                    st.error("Title and detail are required.")
                else:
                    insight = {
                        "id": datetime.now().isoformat(),
                        "date": str(date.today()),
                        "title": i_title,
                        "category": category,
                        "tags": [t.strip() for t in tags.split(",") if t.strip()],
                        "body": body,
                        "confidence": confidence,
                    }
                    data["insights"].append(insight)
                    save_data(data)
                    st.success("✓  Insight saved.")

    with tab_view:
        if not data["insights"]:
            st.info("No insights saved yet.")
        else:
            col1, col2 = st.columns([3, 1])
            with col1: search_i = st.text_input("Search", placeholder="keyword or tag…")
            with col2:
                cat_f = st.selectbox("Category", ["All", "Price Action", "Risk Management",
                    "Psychology", "Macro / Fundamental", "Sector / Stock Specific",
                    "Options Flow", "System Rule", "Other"])

            filtered = data["insights"]
            if search_i:
                filtered = [i for i in filtered if
                    search_i.lower() in i.get("title","").lower() or
                    search_i.lower() in i.get("body","").lower() or
                    any(search_i.lower() in t.lower() for t in i.get("tags",[]))]
            if cat_f != "All":
                filtered = [i for i in filtered if i.get("category") == cat_f]

            st.markdown(f"<div style='font-family:DM Mono,monospace;font-size:0.68rem;color:#4a5270;margin-bottom:1rem;'>{len(filtered)} INSIGHTS</div>", unsafe_allow_html=True)

            stars = {1:"○○○○○", 2:"●○○○○", 3:"●●○○○", 4:"●●●○○", 5:"●●●●●"}
            for ins in sorted(filtered, key=lambda x: x.get("confidence",1), reverse=True):
                conf  = ins.get("confidence", 1)
                tags_html = " ".join(f"<span class='tag'>{t}</span>" for t in ins.get("tags",[]))
                with st.expander(f"💡  {ins['title']}"):
                    st.markdown(f"""
                    <div style="display:flex;gap:1rem;align-items:center;margin-bottom:0.8rem;flex-wrap:wrap;">
                        <span style="font-family:'DM Mono',monospace;font-size:0.78rem;color:#f5c842;">{stars.get(conf,'')}</span>
                        <span class="tag tag-gold">{ins.get('category','')}</span>
                        <span style="font-family:'DM Mono',monospace;font-size:0.65rem;color:#4a5270;">{ins['date']}</span>
                        {tags_html}
                    </div>
                    """, unsafe_allow_html=True)
                    st.write(ins["body"])


# ══════════════════════════════════════════════════════════════════════════════
# PAGE — TRADE HISTORY
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Trade History":
    page_header("Trade History", "Full ledger with screenshots")

    if not trades:
        st.info("No trades logged yet.")
        st.stop()

    df = pd.DataFrame(trades)
    df["date"] = pd.to_datetime(df["date"])
    df["pnl"]  = df["pnl"].astype(float)
    df_sorted  = df.sort_values("date", ascending=False)

    # Filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        syms = ["All"] + sorted(df["instrument"].unique().tolist())
        sym_f = st.selectbox("Instrument", syms)
    with col2:
        dir_f = st.selectbox("Direction", ["All", "Long", "Short"])
    with col3:
        res_f = st.selectbox("Result", ["All", "Win", "Loss", "Breakeven"])
    with col4:
        setup_opts = ["All"] + sorted(df["setup"].dropna().unique().tolist()) if "setup" in df.columns else ["All"]
        setup_f = st.selectbox("Setup", setup_opts)

    filtered = df_sorted.copy()
    if sym_f   != "All":       filtered = filtered[filtered["instrument"] == sym_f]
    if dir_f   != "All":       filtered = filtered[filtered["direction"]  == dir_f]
    if setup_f != "All":       filtered = filtered[filtered["setup"]      == setup_f]
    if res_f   == "Win":       filtered = filtered[filtered["pnl"] > 0]
    elif res_f == "Loss":      filtered = filtered[filtered["pnl"] < 0]
    elif res_f == "Breakeven": filtered = filtered[filtered["pnl"] == 0]

    st.markdown(f"""
    <div style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#4a5270;margin-bottom:1rem;">
        {len(filtered)} TRADES · FILTERED FROM {len(df)} TOTAL
        · P&L SUM: <span style="color:{'#39d98a' if filtered['pnl'].sum()>=0 else '#ff5b5b'};">
        {fmt_pnl(filtered['pnl'].sum())}</span>
    </div>
    """, unsafe_allow_html=True)

    # Table
    show_cols = {
        "date": "Date", "instrument": "Symbol", "direction": "Dir",
        "setup": "Setup", "entry_price": "Entry", "exit_price": "Exit",
        "quantity": "Qty", "pnl": "P&L ₹", "rating": "Rating",
    }
    existing = {k: v for k, v in show_cols.items() if k in filtered.columns}
    display_df = filtered[list(existing.keys())].rename(columns=existing).copy()
    if "Date" in display_df: display_df["Date"] = display_df["Date"].dt.strftime("%d %b %Y")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # CSV export
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇  Export CSV", csv, "traderlog_export.csv", "text/csv")

    st.markdown("---")
    st.markdown("### Trade Detail Viewer")

    if len(filtered):
        options = [
            f"{row['date'].strftime('%d %b %Y')} · {row['instrument']} · {row['direction']} · {fmt_pnl(row['pnl'])}"
            for _, row in filtered.iterrows()
        ]
        sel = st.selectbox("Select trade", range(len(options)), format_func=lambda i: options[i])
        row = filtered.iloc[sel]

        pnl_v = float(row["pnl"])
        cls   = "win" if pnl_v >= 0 else "loss"

        # Header card
        st.markdown(f"""
        <div class="trade-card {cls}" style="margin-top:1rem;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <span style="font-family:'Playfair Display',serif;font-size:1.4rem;font-weight:900;">
                        {row.get('instrument','—')}
                    </span>
                    <span class="tag {'tag-green' if row.get('direction')=='Long' else 'tag-red'}" style="margin-left:8px;">
                        {row.get('direction','—')}
                    </span>
                    <span class="tag">{row.get('setup','—')}</span>
                    <span class="tag">{row.get('timeframe','—')}</span>
                </div>
                <div style="text-align:right;">
                    <div style="font-family:'Playfair Display',serif;font-size:1.8rem;font-weight:900;
                                color:{'#39d98a' if pnl_v>=0 else '#ff5b5b'};">{fmt_pnl(pnl_v)}</div>
                    <div style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#4a5270;">
                        Quality Rating: {row.get('rating','—')}/10
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Prices grid
        col1, col2, col3, col4 = st.columns(4)
        with col1: metric_card("Entry",    f"₹{float(row.get('entry_price',0)):,.2f}", color="var(--blue)")
        with col2: metric_card("Exit",     f"₹{float(row.get('exit_price',0)):,.2f}",  color="var(--text)")
        with col3: metric_card("Stop",     f"₹{float(row.get('stop_loss',0)):,.2f}",   color="var(--red)")
        with col4: metric_card("Target",   f"₹{float(row.get('target',0)):,.2f}",      color="var(--green)")

        st.markdown("<br>", unsafe_allow_html=True)

        # Notes
        col1, col2 = st.columns(2)
        with col1:
            if row.get("pre_analysis"):
                st.markdown("**📊 Pre-Trade Analysis**")
                st.info(row["pre_analysis"])
            if row.get("what_went_right"):
                st.markdown("**✅ What Went Right**")
                st.success(row["what_went_right"])
            emot = row.get("emotions", [])
            if emot:
                tags_html = " ".join(f"<span class='tag'>{e}</span>" for e in emot)
                st.markdown(f"**🧠 Emotions:** {tags_html}", unsafe_allow_html=True)
        with col2:
            if row.get("execution_notes"):
                st.markdown("**⚙️ Execution Notes**")
                st.info(row["execution_notes"])
            if row.get("what_went_wrong"):
                st.markdown("**❌ What Went Wrong**")
                st.error(row["what_went_wrong"])
            if row.get("rule_followed"):
                st.markdown(f"**📋 Rules Followed:** {row['rule_followed']}")

        # Screenshots
        ss_paths = row.get("screenshots", [])
        valid_ss = [p for p in ss_paths if Path(p).exists()] if ss_paths else []

        # Also check legacy single screenshot
        single_ss = get_screenshot_path(row.get("id", ""))
        if single_ss and str(single_ss) not in valid_ss:
            valid_ss.append(str(single_ss))

        if valid_ss:
            st.markdown("---")
            st.markdown("**📸 Trade Screenshots**")
            cols = st.columns(min(len(valid_ss), 3))
            for i, p in enumerate(valid_ss):
                with cols[i % len(cols)]:
                    try:
                        img = Image.open(p)
                        st.image(img, use_container_width=True, caption=f"Screenshot {i+1}")
                    except Exception:
                        st.warning(f"Could not load screenshot: {Path(p).name}")

        # Add screenshot to existing trade
        st.markdown("---")
        st.markdown("**📎 Add More Screenshots to This Trade**")
        extra_ss = st.file_uploader(
            "Upload additional screenshots",
            type=["png","jpg","jpeg","webp"],
            accept_multiple_files=True,
            key=f"extra_{row.get('id','')}"
        )
        if extra_ss:
            if st.button("Attach Screenshots"):
                trade_id = row.get("id","")
                for i, ss in enumerate(extra_ss):
                    offset = len(valid_ss) + i
                    fake = type("F", (), {"name": f"_{offset}{Path(ss.name).suffix}", "getbuffer": ss.getbuffer})()
                    p = save_screenshot(f"{trade_id}_{offset}", fake)
                    # Update the trade record
                    for t in data["trades"]:
                        if t["id"] == trade_id:
                            t.setdefault("screenshots", []).append(p)
                            break
                save_data(data)
                st.success(f"✓  {len(extra_ss)} screenshot(s) attached.")
                st.rerun()

        # Delete trade
        st.markdown("---")
        with st.expander("🗑  Danger Zone"):
            if st.button("Delete this trade permanently", key="del_trade"):
                data = delete_trade(data, row.get("id",""))
                save_data(data)
                st.session_state.data = data
                st.success("Trade deleted.")
                st.rerun()


def main():
    """Entry point when run via uv run traderlog."""
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "streamlit", "run", __file__] + sys.argv[1:])


if __name__ == "__main__":
    pass

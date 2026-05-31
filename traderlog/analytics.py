"""
Analytics & chart building for TraderLog.
All Plotly figures built here, keeping app.py clean.
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import List

# ── Palette ───────────────────────────────────────────────────────────────────
BG       = "#0b0e17"
SURFACE  = "#131825"
BORDER   = "#1c2235"
GREEN    = "#39d98a"
RED      = "#ff5b5b"
GOLD     = "#f5c842"
BLUE     = "#4a9eff"
MUTED    = "#4a5270"
TEXT     = "#dce1f0"

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, sans-serif", color=TEXT, size=12),
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=BORDER),
    xaxis=dict(showgrid=False, zeroline=False, color=MUTED),
    yaxis=dict(showgrid=True, gridcolor=BORDER, zeroline=False, color=MUTED),
)


def compute_stats(trades: list) -> dict:
    if not trades:
        return {
            "total_trades": 0, "wins": 0, "losses": 0, "breakeven": 0,
            "win_rate": 0.0, "total_pnl": 0.0, "avg_win": 0.0,
            "avg_loss": 0.0, "rr_ratio": 0.0, "profit_factor": 0.0,
            "max_win": 0.0, "max_loss": 0.0, "avg_hold": 0,
            "best_setup": "—", "worst_emotion": "—", "streak": 0,
            "current_streak": 0,
        }

    df = pd.DataFrame(trades)
    pnl = df["pnl"].astype(float)
    wins    = pnl[pnl > 0]
    losses  = pnl[pnl < 0]
    be      = pnl[pnl == 0]

    avg_win  = wins.mean()   if len(wins)   else 0.0
    avg_loss = losses.mean() if len(losses) else 0.0
    rr       = abs(avg_win / avg_loss) if avg_loss != 0 else 0.0
    pf       = (wins.sum() / abs(losses.sum())) if losses.sum() != 0 else float("inf")

    # Streak
    results = [1 if p > 0 else -1 for p in pnl]
    max_w_streak = cur = 0
    for r in results:
        cur = cur + 1 if r == 1 else 0
        max_w_streak = max(max_w_streak, cur)
    cur_streak = 0
    for r in reversed(results):
        if r == 1:
            cur_streak += 1
        else:
            break

    # Best setup
    best_setup = "—"
    if "setup" in df.columns:
        setup_pnl = df.groupby("setup")["pnl"].sum().astype(float)
        if len(setup_pnl):
            best_setup = setup_pnl.idxmax()

    # Worst emotion
    worst_emotion = "—"
    if "emotions" in df.columns:
        emotion_map = {}
        for _, row in df.iterrows():
            for e in row.get("emotions", []):
                emotion_map[e] = emotion_map.get(e, 0) + float(row["pnl"])
        if emotion_map:
            worst_emotion = min(emotion_map, key=emotion_map.get)

    return {
        "total_trades":  len(df),
        "wins":          len(wins),
        "losses":        len(losses),
        "breakeven":     len(be),
        "win_rate":      len(wins) / len(df) * 100,
        "total_pnl":     float(pnl.sum()),
        "avg_win":       float(avg_win),
        "avg_loss":      float(avg_loss),
        "rr_ratio":      rr,
        "profit_factor": pf,
        "max_win":       float(wins.max())   if len(wins)   else 0.0,
        "max_loss":      float(losses.min()) if len(losses) else 0.0,
        "best_setup":    best_setup,
        "worst_emotion": worst_emotion,
        "streak":        max_w_streak,
        "current_streak": cur_streak,
    }


def fig_equity_curve(trades: list) -> go.Figure:
    df = pd.DataFrame(trades).sort_values("date")
    df["pnl"] = df["pnl"].astype(float)
    df["cumulative"] = df["pnl"].cumsum()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["cumulative"],
        mode="lines",
        line=dict(color=GREEN, width=2.5),
        fill="tozeroy",
        fillcolor="rgba(57,217,138,0.08)",
        name="Equity",
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="Equity Curve")
    return fig


def fig_pnl_bars(trades: list) -> go.Figure:
    df = pd.DataFrame(trades).sort_values("date")
    df["pnl"] = df["pnl"].astype(float)
    colors = [GREEN if v >= 0 else RED for v in df["pnl"]]

    fig = go.Figure(go.Bar(
        x=df["date"], y=df["pnl"],
        marker_color=colors,
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="Trade P&L")
    return fig


def fig_win_donut(stats: dict) -> go.Figure:
    labels = ["Wins", "Losses", "Breakeven"]
    values = [stats["wins"], stats["losses"], stats["breakeven"]]
    colors = [GREEN, RED, MUTED]

    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.65,
        marker=dict(colors=colors, line=dict(color=BG, width=2)),
        hovertemplate="%{label}: %{value}<extra></extra>",
    ))
    fig.update_layout(
        **{k: v for k, v in PLOTLY_LAYOUT.items() if k != "xaxis" and k != "yaxis"},
        showlegend=True,
        annotations=[dict(
            text=f"{stats['win_rate']:.0f}%",
            font=dict(size=22, color=TEXT, family="Playfair Display, serif"),
            showarrow=False,
        )],
        title="Win Rate",
    )
    return fig


def fig_setup_breakdown(trades: list) -> go.Figure:
    df = pd.DataFrame(trades)
    if "setup" not in df.columns or df.empty:
        return go.Figure()
    df["pnl"] = df["pnl"].astype(float)
    setup = df.groupby("setup").agg(
        total_pnl=("pnl", "sum"),
        count=("pnl", "count"),
        win_rate=("pnl", lambda x: (x > 0).mean() * 100)
    ).reset_index().sort_values("total_pnl", ascending=True)

    colors = [GREEN if v >= 0 else RED for v in setup["total_pnl"]]
    fig = go.Figure(go.Bar(
        x=setup["total_pnl"], y=setup["setup"],
        orientation="h",
        marker_color=colors,
        text=[f"₹{v:,.0f}" for v in setup["total_pnl"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>P&L: ₹%{x:,.0f}<br>Trades: %{customdata[0]}<br>WR: %{customdata[1]:.0f}%<extra></extra>",
        customdata=list(zip(setup["count"], setup["win_rate"])),
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="P&L by Setup", xaxis=dict(showgrid=True, gridcolor=BORDER))
    return fig


def fig_emotion_pnl(trades: list) -> go.Figure:
    rows = []
    for t in trades:
        for e in t.get("emotions", []):
            rows.append({"emotion": e, "pnl": float(t["pnl"])})
    if not rows:
        return go.Figure()
    df = pd.DataFrame(rows)
    agg = df.groupby("emotion")["pnl"].sum().reset_index().sort_values("pnl")
    colors = [GREEN if v >= 0 else RED for v in agg["pnl"]]

    fig = go.Figure(go.Bar(
        x=agg["pnl"], y=agg["emotion"],
        orientation="h",
        marker_color=colors,
        hovertemplate="<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="P&L by Emotional State", xaxis=dict(showgrid=True, gridcolor=BORDER))
    return fig


def fig_day_of_week(trades: list) -> go.Figure:
    df = pd.DataFrame(trades)
    if df.empty:
        return go.Figure()
    df["date"] = pd.to_datetime(df["date"])
    df["pnl"]  = df["pnl"].astype(float)
    df["day"]  = df["date"].dt.day_name()

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    agg = df.groupby("day")["pnl"].sum().reindex(order, fill_value=0)
    colors = [GREEN if v >= 0 else RED for v in agg.values]

    fig = go.Figure(go.Bar(
        x=agg.index, y=agg.values,
        marker_color=colors,
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="P&L by Day of Week")
    return fig


def fig_monthly_heatmap(trades: list) -> go.Figure:
    df = pd.DataFrame(trades)
    if df.empty:
        return go.Figure()
    df["date"] = pd.to_datetime(df["date"])
    df["pnl"]  = df["pnl"].astype(float)
    df["month"] = df["date"].dt.strftime("%b %Y")
    monthly = df.groupby("month")["pnl"].sum().reset_index()

    colors = [GREEN if v >= 0 else RED for v in monthly["pnl"]]
    fig = go.Figure(go.Bar(
        x=monthly["month"], y=monthly["pnl"],
        marker_color=colors,
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="Monthly P&L")
    return fig


def mistake_analysis(trades: list) -> list[dict]:
    """Identify patterns where trader consistently lost money."""
    insights = []
    df = pd.DataFrame(trades)
    if df.empty:
        return insights

    df["pnl"] = df["pnl"].astype(float)

    # Worst emotion
    rows = []
    for t in trades:
        for e in t.get("emotions", []):
            rows.append({"emotion": e, "pnl": float(t["pnl"])})
    if rows:
        edf = pd.DataFrame(rows)
        worst = edf.groupby("emotion")["pnl"].sum()
        bad_emotions = worst[worst < 0].sort_values()
        for em, pnl in bad_emotions.head(3).items():
            insights.append({
                "type": "psychology",
                "icon": "🧠",
                "title": f"Trading while '{em}' is costing you",
                "detail": f"Trades tagged with '{em}' have a cumulative P&L of ₹{pnl:,.0f}. Consider pausing or sizing down when this emotion is present.",
                "severity": "high" if pnl < -5000 else "medium",
            })

    # Worst setup
    if "setup" in df.columns:
        setup_pnl = df.groupby("setup")["pnl"].sum()
        bad_setups = setup_pnl[setup_pnl < 0].sort_values()
        for s, pnl in bad_setups.head(2).items():
            if s:
                insights.append({
                    "type": "setup",
                    "icon": "📉",
                    "title": f"Setup '{s}' is consistently losing",
                    "detail": f"Total loss from this setup: ₹{pnl:,.0f}. Review your entry criteria or remove it from your playbook.",
                    "severity": "high" if pnl < -5000 else "medium",
                })

    # Worst day of week
    if "date" in df.columns:
        df["day"] = pd.to_datetime(df["date"]).dt.day_name()
        day_pnl = df.groupby("day")["pnl"].sum()
        worst_day = day_pnl.idxmin()
        if day_pnl[worst_day] < 0:
            insights.append({
                "type": "timing",
                "icon": "📅",
                "title": f"{worst_day} is your worst trading day",
                "detail": f"You've lost ₹{day_pnl[worst_day]:,.0f} on {worst_day}s. Consider reducing size or skipping trading on this day.",
                "severity": "medium",
            })

    # Overtrading check
    if "date" in df.columns:
        trades_per_day = df.groupby(pd.to_datetime(df["date"]).dt.date).size()
        heavy_days = trades_per_day[trades_per_day > 5]
        if len(heavy_days):
            avg_pnl_heavy = df[pd.to_datetime(df["date"]).dt.date.isin(heavy_days.index)]["pnl"].mean()
            if avg_pnl_heavy < 0:
                insights.append({
                    "type": "risk",
                    "icon": "⚠️",
                    "title": "Overtrading detected",
                    "detail": f"On days with 5+ trades your avg P&L is ₹{avg_pnl_heavy:,.0f}. Quality over quantity.",
                    "severity": "high",
                })

    # Low-rated trades with big losses
    if "rating" in df.columns:
        low_rated_losses = df[(df["rating"] <= 4) & (df["pnl"] < 0)]
        if len(low_rated_losses) > 2:
            insights.append({
                "type": "discipline",
                "icon": "🎯",
                "title": "Low-quality trade setups are your biggest risk",
                "detail": f"{len(low_rated_losses)} low-rated trades (≤4/10) resulted in losses totalling ₹{low_rated_losses['pnl'].sum():,.0f}. Raise your entry bar.",
                "severity": "high",
            })

    return insights

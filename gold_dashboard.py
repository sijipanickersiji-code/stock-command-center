import streamlit as st
from streamlit_autorefresh import st_autorefresh
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import feedparser
from datetime import datetime

st.set_page_config(page_title="Gold & Silver Live Strategy + Simple News Guide", page_icon="🥇", layout="wide")

st.markdown("""
<style>
    header[data-testid="stHeader"] { height: 2rem !important; background: transparent !important; }
    .block-container { padding-top: 0.75rem !important; padding-bottom: 0.5rem !important; max-width: 98.5% !important; }
    [data-testid="stVerticalBlock"] { gap: 0.45rem !important; }
    h1 { font-size: 1.25rem !important; margin: 0 0 0.25rem 0 !important; padding: 0 !important; line-height: 1.35 !important; }
    h2, h3 { font-size: 1.0rem !important; margin: 0.35rem 0 0.2rem 0 !important; line-height: 1.3 !important; }
    p, li, .stMarkdown { font-size: 12px !important; line-height: 1.35 !important; }
    [data-testid="stMetric"] {
        background-color: #161b22;
        border: 1px solid #2e3440;
        border-radius: 6px;
        padding: 8px 12px !important;
        min-height: 62px !important;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.72rem !important;
        line-height: 1.3 !important;
        margin-bottom: 4px !important;
        white-space: nowrap !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.08rem !important;
        line-height: 1.3 !important;
        padding-top: 1px !important;
    }
    [data-testid="stMetricDelta"] {
        font-size: 0.72rem !important;
        line-height: 1.25 !important;
        margin-top: 2px !important;
    }
    .sig-box-success { background: #132a1e; border-left: 4px solid #52b788; border-radius: 6px; padding: 8px 12px; margin: 2px 0; }
    .sig-box-warning { background: #2b2112; border-left: 4px solid #f4a261; border-radius: 6px; padding: 8px 12px; margin: 2px 0; }
    .sig-box-error   { background: #2b141a; border-left: 4px solid #ef476f; border-radius: 6px; padding: 8px 12px; margin: 2px 0; }
    .sig-box-info    { background: #142230; border-left: 4px solid #00d4ff; border-radius: 6px; padding: 8px 12px; margin: 2px 0; }
    .sig-title { font-size: 12.5px; font-weight: 700; color: #f8f9fa; margin-bottom: 4px; line-height: 1.3; }
    .sig-list { margin: 0; padding-left: 16px; color: #d8dee9; font-size: 11.5px; line-height: 1.35; }
    .sig-list li { margin-bottom: 2px; }
    .news-card { border-left: 4px solid #d4af37; background-color: #161b22; padding: 7px 10px; border-radius: 5px; margin-bottom: 5px; }
    .news-urgent { border-left: 4px solid #ef476f; background-color: #1f161c; padding: 7px 10px; border-radius: 5px; margin-bottom: 5px; }
    .bull { color: #52b788; font-weight: 700; }
    .bear { color: #ef476f; font-weight: 700; }
    .neut { color: #f4a261; font-weight: 700; }
    .urgent-tag { background-color: #ef476f; color: #ffffff; padding: 1px 5px; border-radius: 3px; font-size: 9.5px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

METALS = {
    "🥇 Gold Spot (XAU/USD)": {
        "tickers": ["GC=F", "GLD"],
        "etf_mult": 10.85,
        "short_name": "Gold",
        "default_buf": 2.00,
        "min_buf": 0.50,
        "max_buf": 5.00,
        "step_buf": 0.50,
        "retest_pad": 3.50,
        "news_query": "gold+price+XAUUSD+OR+Federal+Reserve+OR+CPI+inflation",
        "yahoo_sym": "GC=F"
    },
    "🥈 Silver Spot (XAG/USD)": {
        "tickers": ["SI=F", "SLV"],
        "etf_mult": 1.09,
        "short_name": "Silver",
        "default_buf": 0.25,
        "min_buf": 0.05,
        "max_buf": 1.00,
        "step_buf": 0.05,
        "retest_pad": 0.35,
        "news_query": "silver+price+XAGUSD+OR+Federal+Reserve+OR+solar+silver+demand",
        "yahoo_sym": "SI=F"
    }
}

@st.cache_data(ttl=25, show_spinner=False)
def load_metal_intraday(metal_key, tf="5m"):
    is_gold = "Gold" in metal_key
    spot_sym = "XAUUSD=X" if is_gold else "XAGUSD=X"
    fut_sym = "GC=F" if is_gold else "SI=F"
    etf_sym = "GLD" if is_gold else "SLV"

    # 1. Get exact latest Spot Price (XAUUSD=X / XAGUSD=X, fallback to GC=F / SI=F)
    true_spot = None
    for s in [spot_sym, fut_sym]:
        try:
            hist_1d = yf.Ticker(s).history(period="5d", interval="1d")
            if hist_1d is not None and not hist_1d.empty:
                true_spot = float(hist_1d["Close"].iloc[-1])
                break
        except Exception:
            continue

    # 2. Load intraday candles and align cleanly to the exact Spot Price
    for sym in [spot_sym, fut_sym, etf_sym]:
        try:
            df = yf.Ticker(sym).history(period="5d", interval=tf)
            if df is not None and not df.empty and len(df) >= 20:
                last_c = float(df["Close"].iloc[-1])
                if true_spot and last_c > 0:
                    ratio = true_spot / last_c
                    for col in ["Open", "High", "Low", "Close"]:
                        df[col] = df[col] * ratio
                return df, sym
        except Exception:
            continue
    return None, None

@st.cache_data(ttl=120, show_spinner=False)
def fetch_simple_news(metal_key, or_high, or_low, avwap, vah, val):
    cfg = METALS[metal_key]
    name = cfg["short_name"]
    feeds = [
        f"https://google.com{cfg['news_query']}&hl=en-US&gl=US&ceid=US:en",
        f"https://yahoo.com{cfg['yahoo_sym']}&region=US&lang=en-US"
    ]
    articles = []
    high_impact_words = ["cpi", "inflation", "fed", "fomc", "powell", "interest rate", "rate cut", "rate hike", "jobs", "payroll", "nfp", "war", "attack", "tariff", "recession", "emergency"]
    bull_words = ["surge", "rally", "rise", "rises", "jump", "cut", "dovish", "war", "conflict", "tariff", "weak dollar", "dollar falls", "safe haven", "central bank", "record high", "uncertainty", "solar", "shortage", "deficit"]
    bear_words = ["drop", "drops", "fall", "falls", "plunge", "hawkish", "rate hike", "strong dollar", "dollar rises", "yields rise", "yields surge", "ceasefire", "peace", "profit taking", "slump", "cool"]

    for url in feeds:
        try:
            parsed = feedparser.parse(url)
            for entry in parsed.entries[:10]:
                title = entry.get("title", "").strip()
                pub = entry.get("published", "Live")[:22]
                if not title or any(a["title"] == title for a in articles):
                    continue
                low = title.lower()
                is_urgent = any(w in low for w in high_impact_words)
                b_score = sum(1 for w in bull_words if w in low)
                s_score = sum(1 for w in bear_words if w in low)

                if b_score > s_score:
                    mood = f"POSITIVE FOR {name.upper()} (Likely to Go UP ↑)"
                    css = "bull"
                    simple_why = f"When news like this happens, big investors get nervous about cash/stocks or expect lower bank interest rates—so they rush to buy {name}."
                    action_rule = f"Watch **${or_high:.2f}** (today's Opening High): If {name} stays **ABOVE ${or_high:.2f}** and AVWAP (**${avwap:.2f}**), buyers are in control and price can climb toward **${vah:.2f}**. If it fails and drops **BELOW ${avwap:.2f}**, the news bounce is fading."
                elif s_score > b_score:
                    mood = f"NEGATIVE FOR {name.upper()} (Likely to Go DOWN ↓)"
                    css = "bear"
                    simple_why = f"This makes the US Dollar stronger or keeps bank interest rates high. Since {name} doesn't pay monthly interest, traders sell {name} to hold Dollars instead."
                    action_rule = f"Watch **${or_low:.2f}** (today's Opening Low): If {name} breaks **BELOW ${or_low:.2f}** and stays under AVWAP (**${avwap:.2f}**), sellers are in control and price can slide toward **${val:.2f}**. If it bounces back **ABOVE ${avwap:.2f}**, do not sell."
                else:
                    mood = f"MIXED / NEUTRAL NEWS (Wait for Price Breakout ↔)"
                    css = "neut"
                    simple_why = f"This headline doesn't give a clear push on its own, so {name} will follow the big chart levels instead of reacting wildly."
                    action_rule = f"Let the chart decide: **ABOVE ${or_high:.2f}** = look for a Buy retest toward **${vah:.2f}** | **BELOW ${or_low:.2f}** = look for a Sell retest toward **${val:.2f}**."

                articles.append({
                    "title": title, "pub": pub, "urgent": is_urgent,
                    "mood": mood, "css": css, "simple_why": simple_why, "action_rule": action_rule
                })
                if len(articles) >= 6:
                    return articles
        except Exception:
            continue
    return articles
with st.sidebar:
        st.title("🪙 Commodity Switcher")
with st.sidebar:
    auto_live = st.toggle("🟢 Live Auto-Refresh (30s)", value=True)
    if auto_live:
        st_autorefresh(interval=30000, key="live_metal_tick")
    selected_metal = st.radio("Select Spot Metal:", list(METALS.keys()), index=0)
    m_cfg = METALS[selected_metal]
    st.divider()
    tf = st.radio("Chart Timeframe:", ["5m", "15m", "1m"], index=0)
    atr_buf = st.slider(
        f"Stop-Loss {m_cfg['short_name']} Buffer ($):",
        min_value=float(m_cfg["min_buf"]),
        max_value=float(m_cfg["max_buf"]),
        value=float(m_cfg["default_buf"]),
        step=float(m_cfg["step_buf"])
    )
    st.divider()
    st.markdown("**Simple 4-Step Checklist:**")
    st.caption("1. Check Prior Day VAH, POC & VAL")
    st.caption("2. Mark first 15-min Opening High & Low")
    st.caption("3. Check if price is above/below blue AVWAP line")
    st.caption("4. Never chase—wait for 1m pullback retest!")
    if st.button("🔄 Refresh Live Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

c1, c2 = st.columns(2)
c1.title(f"{selected_metal} — Live Strategy Terminal")
c1.caption(f"Last Live Sync: **{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (Dubai UTC+4)** • FRVP + 15m Opening Range + AVWAP")

df, src_sym = load_metal_intraday(selected_metal, tf)
if df is None or df.empty:
    st.error("Unable to reach live market data right now. Check your internet connection and click Refresh.")
    st.stop()

dates = sorted(list(set(df.index.date)))
curr_day = dates[-1]
prev_day = dates[-2] if len(dates) >= 2 else curr_day

prev_df = df[df.index.date == prev_day]
curr_df = df[df.index.date == curr_day].copy()
if len(curr_df) < 5:
    curr_df = df.tail(45).copy()

prices = prev_df["Close"].values
vols = prev_df["Volume"].replace(0, 1).values
hist_counts, bin_edges = np.histogram(prices, bins=24, weights=vols)
poc_idx = int(np.argmax(hist_counts))
poc = round(float((bin_edges[poc_idx] + bin_edges[poc_idx + 1]) / 2), 2)
vah = round(float(np.percentile(prices, 84)), 2)
val = round(float(np.percentile(prices, 16)), 2)

or_bars = 3 if tf == "5m" else (15 if tf == "1m" else 1)
or_slice = curr_df.iloc[:max(1, min(or_bars, len(curr_df)))]
or_high = round(float(or_slice["High"].max()), 2)
or_low = round(float(or_slice["Low"].min()), 2)

tp = (curr_df["High"] + curr_df["Low"] + curr_df["Close"]) / 3.0
vol_s = curr_df["Volume"].replace(0, 1)
curr_df["AVWAP"] = (tp * vol_s).cumsum() / vol_s.cumsum()

curr_price = round(float(curr_df["Close"].iloc[-1]), 2)
curr_avwap = round(float(curr_df["AVWAP"].iloc[-1]), 2)
pad = m_cfg["retest_pad"]
name = m_cfg["short_name"]

if curr_price > or_high and curr_price > curr_avwap and curr_price > poc:
    entry_price = round(max(or_high, curr_avwap), 2)
    sl_price = round(min(or_low, curr_avwap) - atr_buf, 2)
    risk = max(entry_price - sl_price, atr_buf)
    tp1 = round(max(vah, entry_price + risk * 1.5), 2)
    tp2 = round(entry_price + risk * 3.0, 2)
    if curr_price <= entry_price + pad:
        signal_title = f"🟢 BUY ZONE ACTIVE NOW — Enter on 1m Bounce Between ${entry_price:.2f} and ${entry_price + pad*0.7:.2f}"
        signal_type = "success"
    else:
        signal_title = f"🟡 UPTREND ACTIVE — Do Not Chase! Wait for {name} to Dip Back to ${entry_price:.2f}"
        signal_type = "warning"
    reasons = [
        f"**Why Bullish:** {name} (**${curr_price:.2f}**) is ABOVE the blue AVWAP line (**${curr_avwap:.2f}**) and yesterday's busiest price (**POC ${poc:.2f}**)—meaning big buyers are winning.",
        f"**Exact Entry Rule:** Price broke above today's 15-min Opening High (**${or_high:.2f}**). Wait for a gentle dip back to **${entry_price:.2f}** and enter BUY when a 1-min green candle bounces off it.",
        f"**Safety Net & Targets:** Put Stop Loss at **${sl_price:.2f}** (if it drops below here, exit safely). Take first profit at **${tp1:.2f}** and second profit at **${tp2:.2f}**."
    ]
elif curr_price < or_low and curr_price < curr_avwap and curr_price < poc:
    entry_price = round(min(or_low, curr_avwap), 2)
    sl_price = round(max(or_high, curr_avwap) + atr_buf, 2)
    risk = max(sl_price - entry_price, atr_buf)
    tp1 = round(min(val, entry_price - risk * 1.5), 2)
    tp2 = round(entry_price - risk * 3.0, 2)
    if curr_price >= entry_price - pad:
        signal_title = f"🔴 SELL ZONE ACTIVE NOW — Enter on 1m Rejection Between ${entry_price - pad*0.7:.2f} and ${entry_price:.2f}"
        signal_type = "error"
    else:
        signal_title = f"🟡 DOWNTREND ACTIVE — Do Not Chase! Wait for {name} to Bounce Up to ${entry_price:.2f}"
        signal_type = "warning"
    reasons = [
        f"**Why Bearish:** {name} (**${curr_price:.2f}**) is BELOW the blue AVWAP line (**${curr_avwap:.2f}**) and yesterday's busiest price (**POC ${poc:.2f}**)—meaning sellers are in control.",
        f"**Exact Entry Rule:** Price broke below today's 15-min Opening Low (**${or_low:.2f}**). Wait for a small bounce up to **${entry_price:.2f}** and enter SELL when a 1-min red candle rejects it.",
        f"**Safety Net & Targets:** Put Stop Loss at **${sl_price:.2f}** (if it rises above here, exit safely). Take first profit at **${tp1:.2f}** and second profit at **${tp2:.2f}**."
    ]
else:
    signal_title = f"🟠 WAIT / NO TRADE YET — {name} Is Stuck Between ${or_low:.2f} and ${or_high:.2f}"
    signal_type = "info"
    reasons = [
        f"**Why Wait:** {name} (**${curr_price:.2f}**) hasn't picked a clear direction yet—it is either inside today's first 15-min box (**${or_low:.2f} – ${or_high:.2f}**) or fighting the blue AVWAP line (**${curr_avwap:.2f}**).",
        f"**When to BUY:** Only look to buy if a 5-min candle closes **ABOVE ${or_high:.2f}** (while staying above AVWAP **${curr_avwap:.2f}**), then buy on the pullback retest.",
        f"**When to SELL:** Only look to sell if a 5-min candle closes **BELOW ${or_low:.2f}** (while staying below AVWAP **${curr_avwap:.2f}**), then sell on the pullback retest."
    ]

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric(f"{name} Spot Price", f"${curr_price:,.2f}")
m2.metric("Blue AVWAP Line", f"${curr_avwap:,.2f}", f"{curr_price - curr_avwap:+.2f}")
m3.metric("15m Opening Box", f"${or_low:,.2f} - ${or_high:,.2f}")
m4.metric("Yesterday Busiest (POC)", f"${poc:,.2f}")
m5.metric("Top / Bottom Range", f"${vah:,.2f} / ${val:,.2f}")

bullets_html = "".join([f"<li>{r.replace('**', '')}</li>" for r in reasons])
st.markdown(f"""
<div class="sig-box-{signal_type}">
    <div class="sig-title">{signal_title}</div>
    <ul class="sig-list">{bullets_html}</ul>
</div>
""", unsafe_allow_html=True)

fig = go.Figure()
fig.add_trace(go.Candlestick(
    x=curr_df.index, open=curr_df["Open"], high=curr_df["High"],
    low=curr_df["Low"], close=curr_df["Close"], name=name
))
fig.add_trace(go.Scatter(
    x=curr_df.index, y=curr_df["AVWAP"], mode="lines",
    line=dict(color="#00d4ff", width=2.2), name="Blue AVWAP"
))
fig.add_hline(y=or_high, line_dash="dash", line_color="#52b788", annotation_text=f"Buy Break (${or_high:.2f})")
fig.add_hline(y=or_low, line_dash="dash", line_color="#ef476f", annotation_text=f"Sell Break (${or_low:.2f})")
fig.add_hline(y=poc, line_dash="dot", line_color="#ffd166", annotation_text=f"POC (${poc:.2f})")
fig.add_hline(y=vah, line_dash="dot", line_color="#a3b1c6", annotation_text=f"VAH (${vah:.2f})")
fig.add_hline(y=val, line_dash="dot", line_color="#a3b1c6", annotation_text=f"VAL (${val:.2f})")
fig.add_hrect(y0=or_low, y1=or_high, fillcolor="rgba(255, 209, 102, 0.08)", line_width=0)
fig.update_layout(
    template="plotly_dark",
    height=460,
    margin=dict(l=6, r=6, t=12, b=0),
    xaxis_rangeslider_visible=False,
    legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, font=dict(size=10))
)
st.plotly_chart(fig, use_container_width=True)

st.markdown(f"<div style='margin-top:2px; margin-bottom:4px; font-size:13px; font-weight:700; color:#f8f9fa;'>📰 Live {name} News — Simple Explanation & Exact Price Triggers</div>", unsafe_allow_html=True)
news_items = fetch_simple_news(selected_metal, or_high, or_low, curr_avwap, vah, val)
if news_items:
    news_items.sort(key=lambda x: x["urgent"], reverse=True)
    n_cols = st.columns(2)
    for idx, n in enumerate(news_items[:4]):
        card_cls = "news-urgent" if n["urgent"] else "news-card"
        urgent_badge = '<span class="urgent-tag">🚨 HIGH-IMPACT</span> ' if n["urgent"] else ""
        clean_rule = n["action_rule"].replace("**", "")
        with n_cols[idx % 2]:
            st.markdown(f"""
            <div class="{card_cls}" style="padding:7px 10px; margin-bottom:5px;">
                <div style="font-size:12px; font-weight:700; color:#eceff4; line-height:1.25;">{urgent_badge}{n['title']} <span style="font-size:10px; color:#88c0d0;">({n['pub']})</span></div>
                <div style="font-size:11.5px; margin-top:3px; line-height:1.25;"><span class="{n['css']}">{n['mood']}</span> — {n['simple_why']}</div>
                <div style="font-size:11.5px; margin-top:3px; color:#d8dee9; line-height:1.25;">🎯 <strong>Watch Chart:</strong> {clean_rule}</div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.caption("Fetching latest headlines—click 'Refresh Live Chart & News' in the sidebar.")







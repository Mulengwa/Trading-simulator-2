"""
LuSE Paper Trading Simulator
============================
A realistic, educational stock market simulator based on the
Lusaka Securities Exchange (LuSE).

Learn investing risk-free using simulated historical price data.
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# -----------------------------------------------------------------------------
# CONFIG
# -----------------------------------------------------------------------------
STARTING_CASH = 100_000.0          # ZMW
BROKERAGE_FEE_PCT = 0.005          # 0.5% per trade (realistic teaching tool)
DATA_FILE = "luse_prices.csv"

STOCK_INFO = {
    "CECZ": {"name": "Copperbelt Energy", "sector": "Energy"},
    "ZCCM": {"name": "ZCCM Investments", "sector": "Mining"},
    "ZSUG": {"name": "Zambia Sugar", "sector": "Consumer / Agriculture"},
    "ZNCO": {"name": "Zanaco", "sector": "Financials"},
    "SCBL": {"name": "Standard Chartered Zambia", "sector": "Financials"},
    "CHIL": {"name": "Chilanga Cement", "sector": "Materials"},
    "PUMA": {"name": "Puma Energy", "sector": "Energy"},
    "REIZ": {"name": "Real Estate Investments Zambia", "sector": "Real Estate"},
}

# -----------------------------------------------------------------------------
# DATA LOADING
# -----------------------------------------------------------------------------
@st.cache_data
def load_price_data():
    df = pd.read_csv(DATA_FILE)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["date", "ticker"]).reset_index(drop=True)
    return df

def get_trading_days(df):
    return sorted(df["date"].unique())

def get_prices_on_day(df, day):
    """Return a dict of ticker -> close price for a given day."""
    day_df = df[df["date"] == day]
    return dict(zip(day_df["ticker"], day_df["close"]))

def get_full_day_data(df, day):
    return df[df["date"] == day].set_index("ticker")

# -----------------------------------------------------------------------------
# PORTFOLIO HELPERS
# -----------------------------------------------------------------------------
def init_session_state(trading_days):
    if "initialized" not in st.session_state:
        st.session_state.initialized = True
        st.session_state.cash = STARTING_CASH
        st.session_state.holdings = {t: 0 for t in STOCK_INFO}          # shares
        st.session_state.avg_cost = {t: 0.0 for t in STOCK_INFO}        # avg cost basis
        st.session_state.day_index = 0                                  # current day index
        st.session_state.transactions = []                              # list of dicts
        st.session_state.portfolio_history = []                         # daily snapshots
        st.session_state.trading_days = trading_days
        # Record starting portfolio value
        record_portfolio_snapshot()

def current_day():
    return st.session_state.trading_days[st.session_state.day_index]

def is_last_day():
    return st.session_state.day_index >= len(st.session_state.trading_days) - 1

def portfolio_value(prices):
    """Total portfolio value = cash + market value of holdings."""
    mv = sum(st.session_state.holdings[t] * prices.get(t, 0) for t in STOCK_INFO)
    return st.session_state.cash + mv

def record_portfolio_snapshot():
    day = current_day()
    prices = get_prices_on_day(st.session_state.price_df, day)
    total = portfolio_value(prices)
    st.session_state.portfolio_history.append({
        "date": day,
        "cash": st.session_state.cash,
        "market_value": total - st.session_state.cash,
        "total_value": total,
    })

def execute_buy(ticker, shares, price):
    cost = shares * price
    fee = cost * BROKERAGE_FEE_PCT
    total = cost + fee
    if total > st.session_state.cash:
        return False, "Insufficient cash (including 0.5% brokerage fee)."
    # Update average cost
    current_shares = st.session_state.holdings[ticker]
    current_avg = st.session_state.avg_cost[ticker]
    new_shares = current_shares + shares
    if new_shares > 0:
        new_avg = ((current_shares * current_avg) + cost) / new_shares
    else:
        new_avg = 0.0
    st.session_state.holdings[ticker] = new_shares
    st.session_state.avg_cost[ticker] = new_avg
    st.session_state.cash -= total
    st.session_state.transactions.append({
        "date": current_day(),
        "action": "BUY",
        "ticker": ticker,
        "shares": shares,
        "price": price,
        "fee": fee,
        "total": total,
    })
    return True, f"Bought {shares} shares of {ticker} @ ZMW {price:.2f}"

def execute_sell(ticker, shares, price):
    if shares > st.session_state.holdings[ticker]:
        return False, "You don't own that many shares."
    proceeds = shares * price
    fee = proceeds * BROKERAGE_FEE_PCT
    net = proceeds - fee
    st.session_state.holdings[ticker] -= shares
    if st.session_state.holdings[ticker] == 0:
        st.session_state.avg_cost[ticker] = 0.0
    st.session_state.cash += net
    st.session_state.transactions.append({
        "date": current_day(),
        "action": "SELL",
        "ticker": ticker,
        "shares": shares,
        "price": price,
        "fee": fee,
        "total": net,
    })
    return True, f"Sold {shares} shares of {ticker} @ ZMW {price:.2f}"

def advance_day():
    if is_last_day():
        return
    st.session_state.day_index += 1
    record_portfolio_snapshot()

def reset_simulation():
    for key in list(st.session_state.keys()):
        del st.session_state[key]

# -----------------------------------------------------------------------------
# UI
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="LuSE Paper Trading Simulator",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📈 LuSE Paper Trading Simulator")
st.caption("Learn investing on the Lusaka Securities Exchange — risk-free, no real money.")

# Load data
price_df = load_price_data()
trading_days = get_trading_days(price_df)
st.session_state.price_df = price_df

init_session_state(trading_days)

# Sidebar
with st.sidebar:
    st.header("Simulation Controls")
    day = current_day()
    st.metric("Current Date", day.strftime("%Y-%m-%d"))
    st.write(f"Day **{st.session_state.day_index + 1}** of **{len(trading_days)}**")

    if not is_last_day():
        if st.button("➡️ Advance to Next Day", type="primary", use_container_width=True):
            advance_day()
            st.rerun()
    else:
        st.success("🏁 End of available data reached.")
        st.info("You can still review your final portfolio and performance.")

    st.divider()
    if st.button("🔄 Reset Simulation", use_container_width=True):
        reset_simulation()
        st.rerun()

    st.divider()
    st.markdown("### How to play")
    st.markdown("""
1. Look at today's prices  
2. Buy or sell shares  
3. Click **Advance to Next Day**  
4. Watch your portfolio grow (or shrink!)  
5. Learn from the results  
    """)
    st.markdown(f"**Starting capital:** ZMW {STARTING_CASH:,.0f}")
    st.markdown(f"**Brokerage fee:** {BROKERAGE_FEE_PCT*100:.1f}% per trade")

# Current prices
prices = get_prices_on_day(price_df, day)
day_data = get_full_day_data(price_df, day)

# Top metrics
total_value = portfolio_value(prices)
start_value = STARTING_CASH
pnl = total_value - start_value
pnl_pct = (pnl / start_value) * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Portfolio Value", f"ZMW {total_value:,.2f}", f"{pnl_pct:+.2f}%")
col2.metric("Cash", f"ZMW {st.session_state.cash:,.2f}")
col3.metric("Invested", f"ZMW {total_value - st.session_state.cash:,.2f}")
col4.metric("Total P&L", f"ZMW {pnl:,.2f}", f"{pnl_pct:+.2f}%")

st.divider()

# Main tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Market & Trade",
    "💼 Portfolio",
    "📈 Performance",
    "📜 Transactions",
    "📚 Learn"
])

# ----- TAB 1: Market & Trade -----
with tab1:
    st.subheader(f"Market Prices — {day.strftime('%A, %d %B %Y')}")

    # Build market table
    market_rows = []
    for ticker in sorted(STOCK_INFO.keys()):
        info = STOCK_INFO[ticker]
        row = day_data.loc[ticker] if ticker in day_data.index else None
        if row is not None:
            market_rows.append({
                "Ticker": ticker,
                "Company": info["name"],
                "Sector": info["sector"],
                "Open": row["open"],
                "High": row["high"],
                "Low": row["low"],
                "Close": row["close"],
                "Volume": int(row["volume"]),
            })
    market_df = pd.DataFrame(market_rows)
    st.dataframe(
        market_df.style.format({
            "Open": "{:.2f}", "High": "{:.2f}", "Low": "{:.2f}", "Close": "{:.2f}",
            "Volume": "{:,}"
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Place an Order")
    c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
    with c1:
        selected_ticker = st.selectbox("Stock", options=sorted(STOCK_INFO.keys()),
                                       format_func=lambda t: f"{t} — {STOCK_INFO[t]['name']}")
    with c2:
        action = st.radio("Action", ["Buy", "Sell"], horizontal=True)
    with c3:
        max_affordable = int(st.session_state.cash / (prices[selected_ticker] * (1 + BROKERAGE_FEE_PCT))) if action == "Buy" else st.session_state.holdings[selected_ticker]
        shares = st.number_input("Shares", min_value=1, max_value=max(1, max_affordable), value=1, step=1)
    with c4:
        st.write("")  # spacer
        st.write("")
        confirm = st.button("Execute Order", type="primary")

    if confirm:
        price = prices[selected_ticker]
        if action == "Buy":
            ok, msg = execute_buy(selected_ticker, shares, price)
        else:
            ok, msg = execute_sell(selected_ticker, shares, price)
        if ok:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)

    # Quick info for selected stock
    if selected_ticker:
        held = st.session_state.holdings[selected_ticker]
        avg = st.session_state.avg_cost[selected_ticker]
        curr = prices[selected_ticker]
        st.info(
            f"**{selected_ticker}** | "
            f"You own: **{held}** shares @ avg cost ZMW {avg:.2f} | "
            f"Current price: **ZMW {curr:.2f}** | "
            f"Unrealised P&L: **ZMW {(curr - avg) * held:,.2f}**"
        )

# ----- TAB 2: Portfolio -----
with tab2:
    st.subheader("Your Holdings")
    hold_rows = []
    for ticker in sorted(STOCK_INFO.keys()):
        shares = st.session_state.holdings[ticker]
        if shares > 0:
            avg = st.session_state.avg_cost[ticker]
            curr = prices.get(ticker, 0)
            mv = shares * curr
            cost = shares * avg
            upl = mv - cost
            upl_pct = (upl / cost * 100) if cost > 0 else 0
            hold_rows.append({
                "Ticker": ticker,
                "Company": STOCK_INFO[ticker]["name"],
                "Shares": shares,
                "Avg Cost": avg,
                "Current Price": curr,
                "Market Value": mv,
                "Cost Basis": cost,
                "Unrealised P&L": upl,
                "P&L %": upl_pct,
            })
    if hold_rows:
        hold_df = pd.DataFrame(hold_rows)
        st.dataframe(
            hold_df.style.format({
                "Avg Cost": "{:.2f}",
                "Current Price": "{:.2f}",
                "Market Value": "{:,.2f}",
                "Cost Basis": "{:,.2f}",
                "Unrealised P&L": "{:+,.2f}",
                "P&L %": "{:+.2f}%",
            }).applymap(
                lambda v: "color: green" if isinstance(v, (int, float)) and v > 0 else ("color: red" if isinstance(v, (int, float)) and v < 0 else ""),
                subset=["Unrealised P&L", "P&L %"]
            ),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("You currently hold no shares. Go to the Market tab to start buying.")

    st.subheader("Asset Allocation")
    if hold_rows:
        labels = [r["Ticker"] for r in hold_rows] + ["Cash"]
        values = [r["Market Value"] for r in hold_rows] + [st.session_state.cash]
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=0.4)])
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=350)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.write("100% Cash")

# ----- TAB 3: Performance -----
with tab3:
    st.subheader("Portfolio Value Over Time")
    if len(st.session_state.portfolio_history) > 1:
        hist = pd.DataFrame(st.session_state.portfolio_history)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hist["date"], y=hist["total_value"],
            mode="lines+markers", name="Portfolio Value",
            line=dict(color="#1f77b4", width=2)
        ))
        fig.add_hline(y=STARTING_CASH, line_dash="dash", line_color="gray",
                      annotation_text="Starting Capital")
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Value (ZMW)",
            hovermode="x unified",
            height=400,
            margin=dict(t=30, b=40),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Simple stats
        final = hist["total_value"].iloc[-1]
        peak = hist["total_value"].max()
        trough = hist["total_value"].min()
        c1, c2, c3 = st.columns(3)
        c1.metric("Current Value", f"ZMW {final:,.2f}")
        c2.metric("Peak Value", f"ZMW {peak:,.2f}")
        c3.metric("Lowest Value", f"ZMW {trough:,.2f}")
    else:
        st.info("Advance at least one day to see performance history.")

    st.subheader("Benchmark Comparison (Simple)")
    st.caption("Equal-weighted buy-and-hold of all 8 stocks from the start of the simulation.")
    # Calculate a simple equal-weight benchmark return from day 0 to current day
    first_day = trading_days[0]
    first_prices = get_prices_on_day(price_df, first_day)
    curr_prices = prices
    bench_return = np.mean([(curr_prices[t] / first_prices[t] - 1) for t in STOCK_INFO])
    your_return = pnl_pct / 100
    st.write(f"Your return so far: **{your_return*100:+.2f}%**")
    st.write(f"Equal-weight buy & hold: **{bench_return*100:+.2f}%**")
    if your_return > bench_return:
        st.success("You are currently beating the simple benchmark! 🎉")
    elif your_return < bench_return:
        st.warning("The simple buy-and-hold benchmark is ahead of you right now.")
    else:
        st.info("You are matching the benchmark.")

# ----- TAB 4: Transactions -----
with tab4:
    st.subheader("Transaction History")
    if st.session_state.transactions:
        tx_df = pd.DataFrame(st.session_state.transactions)
        tx_df["date"] = pd.to_datetime(tx_df["date"]).dt.strftime("%Y-%m-%d")
        st.dataframe(
            tx_df.style.format({
                "price": "{:.2f}",
                "fee": "{:.2f}",
                "total": "{:,.2f}",
            }),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No transactions yet.")

# ----- TAB 5: Learn -----
with tab5:
    st.subheader("What this simulator teaches")
    st.markdown("""
**Core investing concepts you can practice here:**

- **Position sizing** — How much of your capital to put into one stock  
- **Diversification** — Spreading risk across different sectors  
- **Cost of trading** — Even small brokerage fees add up  
- **Paper gains vs realised gains** — Unrealised P&L only becomes real when you sell  
- **Time in the market** — Watching prices day by day builds intuition  
- **Benchmarking** — Measuring yourself against a simple strategy  

**Tips for beginners**

1. Don't put all your money into one stock on day 1.  
2. Look at the sector of each company — Energy, Mining, Banks, etc. behave differently.  
3. Notice volume — low-volume stocks can be harder to buy/sell in real life.  
4. Try one strategy, reset, then try another (e.g. “buy the dip” vs “buy winners”).  
5. At the end, ask yourself: *Why* did my portfolio go up or down?

**About the data**

This uses realistic *simulated* daily price data for 8 major LuSE-listed companies  
covering roughly June–August 2026 (65 trading days). It is designed for learning,  
not for making real trading decisions.
    """)

    st.subheader("The 8 stocks in this simulation")
    info_df = pd.DataFrame([
        {"Ticker": t, "Company": STOCK_INFO[t]["name"], "Sector": STOCK_INFO[t]["sector"]}
        for t in sorted(STOCK_INFO)
    ])
    st.dataframe(info_df, use_container_width=True, hide_index=True)

# Footer
st.divider()
st.caption("LuSE Paper Trading Simulator • Built for educational use • No real money involved")

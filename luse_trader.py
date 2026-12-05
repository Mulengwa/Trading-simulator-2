#!/usr/bin/env python3
"""
LuSE Paper Trading Simulator - Console Version
==============================================
Learn investing on the Lusaka Securities Exchange without real money.
"""

import pandas as pd
import os
from datetime import datetime

# ============================================================
# CONFIGURATION
# ============================================================
STARTING_CASH = 100_000.0
BROKERAGE_FEE = 0.005          # 0.5%
DATA_FILE = "luse_prices.csv"

STOCK_INFO = {
    "CECZ": "Copperbelt Energy (Energy)",
    "ZCCM": "ZCCM Investments (Mining)",
    "ZSUG": "Zambia Sugar (Consumer/Agriculture)",
    "ZNCO": "Zanaco (Financials)",
    "SCBL": "Standard Chartered Zambia (Financials)",
    "CHIL": "Chilanga Cement (Materials)",
    "PUMA": "Puma Energy (Energy)",
    "REIZ": "Real Estate Investments Zambia (Real Estate)",
}

# ============================================================
# DATA LOADING
# ============================================================
def load_data():
    if not os.path.exists(DATA_FILE):
        print(f"\n❌ Error: Cannot find '{DATA_FILE}'")
        print("Make sure luse_prices.csv is in the same folder as this script.\n")
        exit(1)
    df = pd.read_csv(DATA_FILE)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["date", "ticker"]).reset_index(drop=True)
    return df

def get_trading_days(df):
    return sorted(df["date"].unique())

def get_prices(df, day):
    day_df = df[df["date"] == day]
    return dict(zip(day_df["ticker"], day_df["close"]))

def get_day_data(df, day):
    return df[df["date"] == day].set_index("ticker")

# ============================================================
# PORTFOLIO CLASS
# ============================================================
class Portfolio:
    def __init__(self, cash=STARTING_CASH):
        self.cash = cash
        self.holdings = {t: 0 for t in STOCK_INFO}       # shares owned
        self.avg_cost = {t: 0.0 for t in STOCK_INFO}     # average cost per share
        self.transactions = []
        self.history = []                                # daily portfolio value

    def market_value(self, prices):
        return sum(self.holdings[t] * prices.get(t, 0) for t in STOCK_INFO)

    def total_value(self, prices):
        return self.cash + self.market_value(prices)

    def record_day(self, day, prices):
        self.history.append({
            "date": day,
            "cash": self.cash,
            "invested": self.market_value(prices),
            "total": self.total_value(prices)
        })

    def buy(self, ticker, shares, price, day):
        cost = shares * price
        fee = cost * BROKERAGE_FEE
        total = cost + fee

        if total > self.cash:
            return False, f"Not enough cash. You need ZMW {total:,.2f} (including fee)."

        # Update average cost
        old_shares = self.holdings[ticker]
        old_avg = self.avg_cost[ticker]
        new_shares = old_shares + shares
        if new_shares > 0:
            self.avg_cost[ticker] = ((old_shares * old_avg) + cost) / new_shares
        self.holdings[ticker] = new_shares
        self.cash -= total

        self.transactions.append({
            "date": day,
            "action": "BUY",
            "ticker": ticker,
            "shares": shares,
            "price": price,
            "fee": fee,
            "total": total
        })
        return True, f"✅ Bought {shares} {ticker} @ ZMW {price:.2f}  (Fee: ZMW {fee:.2f})"

    def sell(self, ticker, shares, price, day):
        if shares > self.holdings[ticker]:
            return False, f"You only own {self.holdings[ticker]} shares of {ticker}."

        proceeds = shares * price
        fee = proceeds * BROKERAGE_FEE
        net = proceeds - fee

        self.holdings[ticker] -= shares
        if self.holdings[ticker] == 0:
            self.avg_cost[ticker] = 0.0
        self.cash += net

        self.transactions.append({
            "date": day,
            "action": "SELL",
            "ticker": ticker,
            "shares": shares,
            "price": price,
            "fee": fee,
            "total": net
        })
        return True, f"✅ Sold {shares} {ticker} @ ZMW {price:.2f}  (Fee: ZMW {fee:.2f})"

# ============================================================
# DISPLAY HELPERS
# ============================================================
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_header(day, day_num, total_days, portfolio, prices):
    total = portfolio.total_value(prices)
    pnl = total - STARTING_CASH
    pnl_pct = (pnl / STARTING_CASH) * 100

    print("=" * 60)
    print("       LuSE PAPER TRADING SIMULATOR")
    print("=" * 60)
    print(f" Date      : {day.strftime('%A, %d %B %Y')}")
    print(f" Day       : {day_num} of {total_days}")
    print("-" * 60)
    print(f" Cash      : ZMW {portfolio.cash:>12,.2f}")
    print(f" Invested  : ZMW {portfolio.market_value(prices):>12,.2f}")
    print(f" Portfolio : ZMW {total:>12,.2f}")
    print(f" P&L       : ZMW {pnl:>+12,.2f}  ({pnl_pct:+.2f}%)")
    print("=" * 60)

def show_market(day_data):
    print("\n📊 TODAY'S MARKET PRICES")
    print("-" * 60)
    print(f"{'Ticker':<6} {'Close':>8} {'Volume':>10}  Company")
    print("-" * 60)
    for ticker in sorted(STOCK_INFO.keys()):
        if ticker in day_data.index:
            row = day_data.loc[ticker]
            print(f"{ticker:<6} {row['close']:>8.2f} {int(row['volume']):>10,}  {STOCK_INFO[ticker]}")
    print("-" * 60)

def show_holdings(portfolio, prices):
    print("\n💼 YOUR HOLDINGS")
    print("-" * 70)
    has_holdings = False
    print(f"{'Ticker':<6} {'Shares':>8} {'Avg Cost':>10} {'Price':>8} {'Value':>12} {'P&L':>12}")
    print("-" * 70)
    for ticker in sorted(STOCK_INFO.keys()):
        shares = portfolio.holdings[ticker]
        if shares > 0:
            has_holdings = True
            avg = portfolio.avg_cost[ticker]
            price = prices.get(ticker, 0)
            value = shares * price
            pnl = (price - avg) * shares
            print(f"{ticker:<6} {shares:>8} {avg:>10.2f} {price:>8.2f} {value:>12,.2f} {pnl:>+12,.2f}")
    if not has_holdings:
        print("  (No shares owned yet)")
    print("-" * 70)

def show_transactions(portfolio):
    print("\n📜 TRANSACTION HISTORY")
    print("-" * 70)
    if not portfolio.transactions:
        print("  No transactions yet.")
    else:
        for t in portfolio.transactions:
            date_str = t["date"].strftime("%Y-%m-%d")
            print(f"{date_str}  {t['action']:<4}  {t['shares']:>5} {t['ticker']:<5} "
                  f"@ {t['price']:.2f}   Fee: {t['fee']:.2f}   Total: {t['total']:,.2f}")
    print("-" * 70)

def show_performance(portfolio):
    print("\n📈 PERFORMANCE SUMMARY")
    print("-" * 50)
    if len(portfolio.history) < 2:
        print("  Advance at least one day to see performance.")
        return

    start = portfolio.history[0]["total"]
    current = portfolio.history[-1]["total"]
    peak = max(h["total"] for h in portfolio.history)
    low = min(h["total"] for h in portfolio.history)
    pnl = current - start
    pnl_pct = (pnl / start) * 100

    print(f" Starting Value : ZMW {start:>12,.2f}")
    print(f" Current Value  : ZMW {current:>12,.2f}")
    print(f" Peak Value     : ZMW {peak:>12,.2f}")
    print(f" Lowest Value   : ZMW {low:>12,.2f}")
    print(f" Total P&L      : ZMW {pnl:>+12,.2f}  ({pnl_pct:+.2f}%)")
    print("-" * 50)

# ============================================================
# MAIN MENU
# ============================================================
def main():
    df = load_data()
    trading_days = get_trading_days(df)
    total_days = len(trading_days)

    portfolio = Portfolio()
    day_index = 0

    # Record starting point
    first_prices = get_prices(df, trading_days[0])
    portfolio.record_day(trading_days[0], first_prices)

    while True:
        day = trading_days[day_index]
        prices = get_prices(df, day)
        day_data = get_day_data(df, day)

        clear_screen()
        print_header(day, day_index + 1, total_days, portfolio, prices)

        print("\nWhat would you like to do?")
        print("  1. View market prices")
        print("  2. Buy shares")
        print("  3. Sell shares")
        print("  4. View my holdings")
        print("  5. View transactions")
        print("  6. View performance")
        print("  7. Advance to next day")
        print("  8. Reset simulation")
        print("  9. Exit")

        choice = input("\nEnter choice (1-9): ").strip()

        if choice == "1":
            clear_screen()
            print_header(day, day_index + 1, total_days, portfolio, prices)
            show_market(day_data)
            input("\nPress Enter to continue...")

        elif choice == "2":
            clear_screen()
            print_header(day, day_index + 1, total_days, portfolio, prices)
            show_market(day_data)
            print("\n🛒 BUY SHARES")
            ticker = input("Enter ticker (e.g. ZCCM): ").strip().upper()
            if ticker not in STOCK_INFO:
                print("❌ Invalid ticker.")
                input("Press Enter...")
                continue
            try:
                shares = int(input("How many shares? "))
                if shares <= 0:
                    raise ValueError
            except ValueError:
                print("❌ Please enter a positive whole number.")
                input("Press Enter...")
                continue

            price = prices[ticker]
            success, msg = portfolio.buy(ticker, shares, price, day)
            print("\n" + msg)
            input("Press Enter to continue...")

        elif choice == "3":
            clear_screen()
            print_header(day, day_index + 1, total_days, portfolio, prices)
            show_holdings(portfolio, prices)
            print("\n💰 SELL SHARES")
            ticker = input("Enter ticker: ").strip().upper()
            if ticker not in STOCK_INFO:
                print("❌ Invalid ticker.")
                input("Press Enter...")
                continue
            try:
                shares = int(input("How many shares to sell? "))
                if shares <= 0:
                    raise ValueError
            except ValueError:
                print("❌ Please enter a positive whole number.")
                input("Press Enter...")
                continue

            price = prices[ticker]
            success, msg = portfolio.sell(ticker, shares, price, day)
            print("\n" + msg)
            input("Press Enter to continue...")

        elif choice == "4":
            clear_screen()
            print_header(day, day_index + 1, total_days, portfolio, prices)
            show_holdings(portfolio, prices)
            input("\nPress Enter to continue...")

        elif choice == "5":
            clear_screen()
            print_header(day, day_index + 1, total_days, portfolio, prices)
            show_transactions(portfolio)
            input("\nPress Enter to continue...")

        elif choice == "6":
            clear_screen()
            print_header(day, day_index + 1, total_days, portfolio, prices)
            show_performance(portfolio)
            input("\nPress Enter to continue...")

        elif choice == "7":
            if day_index >= total_days - 1:
                print("\n🏁 You have reached the last available day.")
                input("Press Enter...")
            else:
                day_index += 1
                new_day = trading_days[day_index]
                new_prices = get_prices(df, new_day)
                portfolio.record_day(new_day, new_prices)
                print(f"\n➡️  Advanced to {new_day.strftime('%Y-%m-%d')}")
                input("Press Enter...")

        elif choice == "8":
            confirm = input("Are you sure you want to reset? (yes/no): ").strip().lower()
            if confirm == "yes":
                portfolio = Portfolio()
                day_index = 0
                first_prices = get_prices(df, trading_days[0])
                portfolio.record_day(trading_days[0], first_prices)
                print("\n🔄 Simulation reset.")
                input("Press Enter...")

        elif choice == "9":
            print("\nThanks for playing! Keep learning.")
            print("Remember: This is practice. Real investing involves real risk.\n")
            break

        else:
            print("Invalid choice. Please enter 1-9.")
            input("Press Enter...")

if __name__ == "__main__":
    main()

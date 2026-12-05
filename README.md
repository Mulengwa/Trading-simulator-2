# LuSE Paper Trading Simulator

Learn how to invest on the **Lusaka Securities Exchange (LuSE)** without using real money.

You start with **ZMW 100,000** virtual cash and can buy/sell 8 major LuSE stocks over 65 trading days.

---

## Two Versions

### 1. Console / CLI Version (Recommended to start)

Simple text-based version. Works anywhere Python is installed. No internet needed after download.

**File:** `luse_trader.py`

### 2. Web Version (Streamlit)

Nice visual interface with charts. Requires Streamlit.

**File:** `app.py`

---

## How to Run the Console Version

1. Make sure you have Python installed.
2. Put these two files in the same folder:
   - `luse_trader.py`
   - `luse_prices.csv`
3. Open terminal / command prompt in that folder and run:

```bash
python luse_trader.py
```

or

```bash
python3 luse_trader.py
```

That’s it. The game will start.

---

## Menu Options (Console)

```
1. View market prices
2. Buy shares
3. Sell shares
4. View my holdings
5. View transactions
6. View performance
7. Advance to next day
8. Reset simulation
9. Exit
```

---

## Stocks Included

| Ticker | Company                        | Sector                  |
|--------|--------------------------------|-------------------------|
| CECZ   | Copperbelt Energy              | Energy                  |
| ZCCM   | ZCCM Investments               | Mining                  |
| ZSUG   | Zambia Sugar                   | Consumer / Agriculture  |
| ZNCO   | Zanaco                         | Financials              |
| SCBL   | Standard Chartered Zambia      | Financials              |
| CHIL   | Chilanga Cement                | Materials               |
| PUMA   | Puma Energy                    | Energy                  |
| REIZ   | Real Estate Investments Zambia | Real Estate             |

---

## Features

- Starting capital: ZMW 100,000
- 0.5% brokerage fee on every trade
- Day-by-day market progression
- Track cash, holdings, average cost, and profit/loss
- Full transaction history
- Performance summary (peak, lowest, total return)

---

## Tips for Learning

- Don’t put all your money into one stock on day 1
- Try different strategies and reset to compare
- Notice how fees reduce your profits
- Watch how different sectors move differently

---

Enjoy learning!

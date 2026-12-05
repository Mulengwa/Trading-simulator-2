# LuSE Paper Trading Simulator

**Learn how to invest on the Lusaka Securities Exchange (LuSE) without risking real money.**

This is a free educational tool that lets you practice buying and selling stocks using realistic simulated market data from the Lusaka Securities Exchange.

You start with **ZMW 100,000** in virtual cash and can trade 8 major Zambian companies over 65 trading days.

---

## Quick Start (Console Version)

### 1. Download the project
- Click the green **Code** button above
- Choose **Download ZIP**
- Extract the ZIP file

### 2. Install requirements
Open a terminal in the project folder and run:

```bash
pip install pandas
```

### 3. Start the game

```bash
python luse_trader.py
```

or

```bash
python3 luse_trader.py
```

That’s it — the simulator will start.

---

## How to Play

When the game starts you will see this menu:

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

**Recommended way to play:**
1. Press **1** to see today’s prices
2. Press **2** to buy some shares
3. Press **7** to move to the next day
4. Repeat and watch your portfolio grow (or shrink!)

---

## Stocks Available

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

- Starting capital: **ZMW 100,000**
- Realistic **0.5% brokerage fee** on every trade
- 65 days of simulated market data
- Full portfolio tracking (cash, holdings, average cost, profit & loss)
- Transaction history
- Performance summary
- Ability to reset and try different strategies

---

## Optional: Web Version (with charts)

If you prefer a visual interface:

```bash
pip install streamlit plotly pandas
streamlit run app.py
```

---

## Learning Tips

- Don’t put all your money into one stock on the first day
- Try different strategies (buy & hold vs active trading)
- Notice how brokerage fees affect your final profit
- Compare how different sectors (Mining, Energy, Banks, etc.) perform
- Reset the simulation often and experiment

---

## Disclaimer

This is an **educational project** only.  
The price data is simulated.  
It is not financial advice and should not be used for real investment decisions.

---

**Created for learning purposes.**  
Feel free to use, share, and improve it.

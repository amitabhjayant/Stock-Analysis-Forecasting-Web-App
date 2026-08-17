# 📈 Stock Analysis & Forecasting Web App

An end-to-end data analytics portfolio project built with **Python** and **Streamlit**. The app pulls live stock market data, visualizes historical performance with technical indicators, forecasts future prices using time-series modeling, and evaluates risk using financial theory (CAPM).

---

## What This Project Does

This isn't just a notebook — it's a working, interactive web application with three main modules:

1. **Stock Analysis** — live price data, candlestick/line charts, technical indicators (SMA, RSI, MACD), and company fundamentals (market cap, P/E, beta, sector)
2. **Stock Prediction** — a full time-series forecasting pipeline: stationarity testing, differencing, ARIMA modeling, honest backtesting, and a 30-day forward forecast
3. **CAPM Return Analysis** — calculates a stock's Beta relative to the S&P 500 and its expected return using the Capital Asset Pricing Model

---

## Tech Stack

| Purpose | Library |
|---|---|
| Web app / UI | `streamlit` |
| Data fetching | `yfinance` |
| Data handling | `pandas`, `numpy` |
| Charts | `plotly`, Streamlit native charts |
| Technical indicators | `pandas_ta_classic` |
| Time-series stationarity testing | `statsmodels` (Augmented Dickey-Fuller test) |
| Forecasting | `statsmodels` ARIMA, `pmdarima` auto_arima |
| Scaling & evaluation | `scikit-learn` (`StandardScaler`, RMSE) |

---

## Project Structure

```
stock_forecasting_app/
├── trading_app.py              # Landing page
├── pages/
│   ├── stock_analysis.py       # Historical data, charts, indicators, fundamentals
│   ├── stock_prediction.py     # ARIMA forecasting pipeline
│   └── capm_return.py          # Beta & CAPM expected return
└── utils/
    ├── __init__.py
    └── plotly_figure.py        # Reusable chart-building functions
```

---

## How to Run It Locally

```bash
# 1. Clone/navigate into the project folder
cd stock_forecasting_app

# 2. Create and activate a virtual environment
python3.11 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install streamlit yfinance pandas numpy plotly statsmodels scikit-learn pmdarima pandas-ta-classic

# 4. Run the app
streamlit run trading_app.py
```

The app will open automatically at `http://localhost:8501`.

---

## Key Concepts & Methodology

### Stock Analysis Page
- **SMA (Simple Moving Average):** smooths daily price noise to reveal the underlying trend.
- **RSI (Relative Strength Index):** momentum indicator (0–100) flagging overbought (>70) / oversold (<30) conditions.
- **MACD:** trend + momentum indicator based on the crossover of two exponential moving averages.
- Technical indicators are guarded against short time windows (e.g., MACD needs ≥26 days of data) to avoid silent failures.

### Stock Prediction Page
- **Stationarity (ADF Test):** ARIMA requires a time series whose statistical properties don't drift over time. Raw stock prices almost always fail this test (p-value > 0.05), so...
- **Differencing** is applied automatically and iteratively until the series becomes stationary — this determines ARIMA's `d` parameter.
- **Scaling:** data is standardized before training and inverse-transformed afterward to return real price values.
- **Train/Test Split:** respects chronological order (no shuffling) — the model is evaluated on the most recent 30 days, matching the actual 30-day forecast horizon used later, for an honest apples-to-apples evaluation.
- **Model Selection:** both a manually-specified ARIMA order and `auto_arima` (automated parameter search) were tested.

### ⚠️ A Key Finding
Both modeling approaches converge toward a **near-flat long-horizon forecast**. This isn't a bug — it reflects a well-documented property of stock prices: they closely resemble a **random walk**, meaning price history alone has limited power to predict specific future price movements over multi-week horizons. This is consistent with the **Efficient Market Hypothesis**. The forecast is best understood as "the model's best estimate of a stable price level," not a precise day-by-day prediction — and should be treated as one input among many, not a standalone trading signal.

### CAPM Page
- **Beta** is calculated directly from its statistical definition: `Cov(stock returns, market returns) / Var(market returns)`, using the S&P 500 (`^GSPC`) as the market benchmark.
- **Expected Return** uses the standard CAPM formula: `Risk-Free Rate + Beta × (Market Return − Risk-Free Rate)`.
- Daily returns (`% change`) are used rather than raw prices, since CAPM is about co-movement, not price level.

---

## Limitations & Honest Caveats

- ARIMA forecasts do not account for news, earnings announcements, macroeconomic events, or market sentiment — only historical price patterns.
- Long-horizon forecasts tend to flatten toward a stable estimate rather than capturing genuine future volatility.
- CAPM assumes a linear relationship between stock and market returns and a constant Beta — real-world relationships are more complex.
- This project is a demonstration of methodology and technical skill, not a trading system.

---

## Author's Note

Built as a hands-on portfolio project to combine applied time-series econometrics with practical software development — from live data ingestion through statistical modeling to an interactive, deployable web application.

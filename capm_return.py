import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import datetime

st.title("📐 CAPM Return & Beta Analysis")

ticker = st.text_input("Enter Stock Ticker", "AAPL")

# --- Fetch stock and market (S&P 500) data together ---
@st.cache_data
def fetch_capm_data(ticker):
    end = datetime.date.today()
    start = end - datetime.timedelta(days=365*2)
    
    stock_data = yf.download(ticker, start=start, end=end)
    stock_data.columns = stock_data.columns.get_level_values(0)
    
    market_data = yf.download("^GSPC", start=start, end=end)  # S&P 500 index
    market_data.columns = market_data.columns.get_level_values(0)
    
    combined = pd.DataFrame({
        "Stock": stock_data['Close'],
        "Market": market_data['Close']
    }).dropna()
    
    return combined

data = fetch_capm_data(ticker)

st.subheader("Price History (Stock vs Market)")
st.line_chart(data)

#  daily returns

st.subheader("Daily Returns")

returns = data.pct_change().dropna()
st.dataframe(returns.tail(10))

# calculating beta

st.subheader("Beta Calculation")

covariance = np.cov(returns['Stock'], returns['Market'])[0][1]
market_variance = np.var(returns['Market'])
beta = covariance / market_variance

st.write(f"**Beta for {ticker}:** {beta:.3f}")

if beta > 1:
    st.info(f"{ticker} is more volatile than the market (Beta > 1).")
elif beta < 1:
    st.info(f"{ticker} is less volatile than the market (Beta < 1).")
else:
    st.info(f"{ticker} moves in line with the market (Beta ≈ 1).")

#  expected return using CAPM formula

st.subheader("Expected Return (CAPM)")

risk_free_rate = st.number_input("Risk-Free Rate (annual, %)", value=4.0) / 100
market_return = returns['Market'].mean() * 252  # annualized

expected_return = risk_free_rate + beta * (market_return - risk_free_rate)

st.write(f"**Annualized Market Return:** {market_return*100:.2f}%")
st.write(f"**Expected Return for {ticker} (CAPM):** {expected_return*100:.2f}%")
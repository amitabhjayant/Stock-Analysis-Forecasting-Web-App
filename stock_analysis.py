import streamlit as st
import pandas as pd
import pandas_ta_classic as ta
import yfinance as yf
import datetime
from utils.plotly_figure import plot_line_chart, plot_candlestick_chart


def filter_by_period(data, period):
    end = data.index.max()
    
    if period == "5D":
        start = end - pd.Timedelta(days=5)
    elif period == "1M":
        start = end - pd.Timedelta(days=30)
    elif period == "6M":
        start = end - pd.Timedelta(days=182)
    elif period == "YTD":
        start = pd.Timestamp(year=end.year, month=1, day=1)
    elif period == "1Y":
        start = end - pd.Timedelta(days=365)
    elif period == "5Y":
        start = end - pd.Timedelta(days=365*5)
    else:  # MAX
        return data
    
    return data[data.index >= start]

def add_sma(data, window=50):
    data[f'SMA_{window}'] = data['Close'].rolling(window=window).mean()
    return data

def add_rsi(data, window=14):
    data['RSI'] = ta.rsi(data['Close'], length=window)
    return data

def add_macd(data):
    if len(data) < 26:
        st.warning("Not enough data to calculate MACD (needs at least 26 days). Try a longer time range.")
        return data
    macd = ta.macd(data['Close'])
    data['MACD'] = macd['MACD_12_26_9']
    data['MACD_signal'] = macd['MACDs_12_26_9']
    return data

def format_market_cap(value):
    if value == 0 or value == 'N/A':
        return "N/A"
    if value >= 1_000_000_000_000:  # Trillions
        return f"${value / 1_000_000_000_000:.2f}T"
    elif value >= 1_000_000_000:  # Billions
        return f"${value / 1_000_000_000:.2f}B"
    elif value >= 1_000_000:  # Millions
        return f"${value / 1_000_000:.2f}M"
    else:
        return f"${value:,}"

st.title("📊 Stock Analysis")

# --- User inputs ---
ticker = st.text_input("Enter Stock Ticker", "AAPL")

@st.cache_data
def get_company_info(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    return info

info = get_company_info(ticker)

st.subheader(f"{ticker} Company Overview")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Market Cap", format_market_cap(info.get('marketCap', 0)))
    st.metric("Sector", info.get('sector', 'N/A'))
with col2:
    st.metric("P/E Ratio", info.get('trailingPE', 'N/A'))
    st.metric("Beta", info.get('beta', 'N/A'))
with col3:
    st.metric("52-Week High", info.get('fiftyTwoWeekHigh', 'N/A'))
    st.metric("52-Week Low", info.get('fiftyTwoWeekLow', 'N/A'))

col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input("Start Date", datetime.date(2023, 1, 1))
with col2:
    end_date = st.date_input("End Date", datetime.date.today())

    # --- Fetch stock data ---
@st.cache_data

def fetch_data(ticker, start, end):
    stock_data = yf.download(ticker, start=start, end=end)
    stock_data.columns = stock_data.columns.get_level_values(0)  # flatten MultiIndex
    return stock_data

data = fetch_data(ticker, start_date, end_date)

st.subheader(f"Historical Data for {ticker}")
st.dataframe(data.tail(10))

st.subheader("Price Chart")

period = st.radio(
    "Select Time Range",
    ["5D", "1M", "6M", "YTD", "1Y", "5Y", "MAX"],
    index=6,  # default to MAX
    horizontal=True
)

filtered_data = filter_by_period(data, period)

st.subheader("Technical Indicators")
show_sma = st.checkbox("Show 50-Day SMA")
show_rsi = st.checkbox("Show RSI")
show_macd = st.checkbox("Show MACD")

if show_sma:
    filtered_data = add_sma(filtered_data)
    if f'SMA_50' in filtered_data.columns:
        st.line_chart(filtered_data[['Close', 'SMA_50']])

if show_rsi:
    filtered_data = add_rsi(filtered_data)
    if 'RSI' in filtered_data.columns:
        st.line_chart(filtered_data[['RSI', 'RSI']])

if show_macd:
    filtered_data = add_macd(filtered_data)
    if 'MACD' in filtered_data.columns:
        st.line_chart(filtered_data[['MACD', 'MACD_signal']])

chart_type = st.radio("Select Chart Type", ["Candlestick", "Line"], horizontal=True)

if chart_type == "Line":
    fig = plot_line_chart(filtered_data, ticker)
else:
    fig = plot_candlestick_chart(filtered_data, ticker)

st.plotly_chart(fig, use_container_width=True)








###### Errors that were improvised

# if show_sma:
#     filtered_data = add_sma(filtered_data)
#     st.line_chart(filtered_data[['Close', 'SMA_50']])

# if show_rsi:
#     filtered_data = add_rsi(filtered_data)
#     st.line_chart(filtered_data['RSI'])

# if show_macd:
#     filtered_data = add_macd(filtered_data)
#     st.line_chart(filtered_data[['MACD', 'MACD_signal']])   ------ was showing error for 5D and 1M filter because of less data

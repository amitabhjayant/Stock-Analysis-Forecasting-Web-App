import streamlit as st

st.set_page_config(
    page_title="Stock Analysis & Forecasting App",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Stock Analysis & Forecasting Web App")

st.markdown("""
Welcome! This app lets you:
- **Analyze** historical stock performance with interactive charts and technical indicators
- **Forecast** future stock prices using time-series modeling (ARIMA)
- Understand a stock's **risk profile** relative to the market

Use the sidebar to navigate between pages.
""")
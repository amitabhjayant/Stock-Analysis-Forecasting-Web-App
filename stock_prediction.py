import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import datetime
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.arima.model import ARIMA
from pmdarima import auto_arima
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error

st.title("🔮 Stock Price Prediction")

ticker = st.text_input("Enter Stock Ticker for Prediction", "AAPL")

@st.cache_data
def fetch_close_prices(ticker):
    end = datetime.date.today()
    start = end - datetime.timedelta(days=365*2)  # 2 years of history
    data = yf.download(ticker, start=start, end=end)
    data.columns = data.columns.get_level_values(0)
    close_prices = data['Close']
    return close_prices

close_prices = fetch_close_prices(ticker)

st.subheader(f"Recent Closing Prices for {ticker}")
st.line_chart(close_prices)

st.subheader("Stationarity Check")

# Layer 2 — Stationarity Testing (ADF Test)
def check_stationarity(series):
    result = adfuller(series.dropna())
    p_value = result[1]
    return p_value

p_value = check_stationarity(close_prices)

st.write(f"ADF Test p-value: **{p_value:.4f}**")

if p_value < 0.05:
    st.success("The data is stationary. No differencing needed.")
else:
    st.warning("The data is NOT stationary. Differencing will be applied before modeling.")

st.subheader("Making the Data Stationary")

# Layer 3 — Automatic Differencing Loop
def make_stationary(series):
    d = 0
    current_series = series.copy()
    
    while check_stationarity(current_series) >= 0.05:
        current_series = current_series.diff().dropna()
        d += 1
        if d > 5:  # safety limit
            break
    
    return current_series, d

stationary_series, d_value = make_stationary(close_prices)

st.write(f"Differencing applied: **{d_value}** time(s)")
st.write(f"Final ADF p-value: **{check_stationarity(stationary_series):.4f}**")

st.line_chart(stationary_series)

# Layer 4 — Scaling, Train/Test Split, and Training the ARIMA Model
st.subheader("Model Training")

# --- Scale the original close price series ---
close_prices = close_prices.dropna()  # safety: ensure no NaNs before scaling
scaler = StandardScaler()
scaled_prices = scaler.fit_transform(close_prices.values.reshape(-1, 1)).flatten()
scaled_series = pd.Series(scaled_prices, index=close_prices.index)

# --- Train/test split (80/20, respecting time order) ---
# --- Train/test split: reserve the LAST 30 days as test set ---
forecast_horizon = 30
train, test = scaled_series[:-forecast_horizon], scaled_series[-forecast_horizon:]

st.write(f"Training samples: **{len(train)}** | Testing samples: **{len(test)}**")

# --- Train ARIMA using the d value we found ---
@st.cache_resource
def train_arima(train_data):
    model = auto_arima(train_data, seasonal=False, stepwise=True, suppress_warnings=True)
    return model

model_fit = train_arima(train)


st.success("ARIMA model trained successfully.")

# Layer 5 — Generating Predictions on Test Set + Calculating RMSE
st.subheader("Model Evaluation")

# --- Forecast on the test period ---
forecast_scaled = pd.Series(model_fit.predict(n_periods=len(test)))

# --- Inverse transform back to real price scale ---
forecast_actual = scaler.inverse_transform(forecast_scaled.values.reshape(-1, 1)).flatten()
test_actual = scaler.inverse_transform(test.values.reshape(-1, 1)).flatten()

# --- Safety: drop any NaN pairs before evaluating ---
mask = ~np.isnan(forecast_actual) & ~np.isnan(test_actual)
forecast_actual = forecast_actual[mask]
test_actual_clean = test_actual[mask]

if len(forecast_actual) == 0:
    st.error("Forecast produced no valid values to evaluate. Try a different ticker or date range.")
else:
    rmse = np.sqrt(mean_squared_error(test_actual_clean, forecast_actual))
    st.write(f"Model RMSE: **${rmse:.2f}**")

    comparison_df = pd.DataFrame({
        "Actual": test_actual_clean,
        "Predicted": forecast_actual
    })
    st.line_chart(comparison_df)

# Layer 6 — Forecasting Future Prices

st.subheader(f"{ticker} — Next 30 Day Forecast")

# --- Retrain on the FULL dataset (no holdout) for the real forecast ---
@st.cache_resource
def train_final_model(full_series):
    model = auto_arima(full_series, seasonal=False, stepwise=True, suppress_warnings=True)
    return model

final_model = train_final_model(scaled_series)

# --- Forecast 30 days beyond the last known date ---
future_forecast_scaled = pd.Series(final_model.predict(n_periods=forecast_horizon))

future_forecast_actual = scaler.inverse_transform(
    future_forecast_scaled.values.reshape(-1, 1)
).flatten()

# --- Build future date index (skipping weekends, matching trading days) ---
last_date = close_prices.index[-1]
future_dates = pd.bdate_range(start=last_date + pd.Timedelta(days=1), periods=forecast_horizon)

forecast_df = pd.DataFrame({
    "Date": future_dates,
    "Forecasted Close": future_forecast_actual
})
forecast_df.set_index("Date", inplace=True)

# --- Display as table ---
st.dataframe(forecast_df)

# --- Display as chart: historical + forecast together ---
combined_df = pd.concat([
    close_prices.rename("Historical Close").to_frame(),
    forecast_df.rename(columns={"Forecasted Close": "Historical Close"})
])
st.line_chart(combined_df)
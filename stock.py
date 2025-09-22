# pip install streamlit fbprophet yfinance plotly
'''import streamlit as st
from datetime import date

import yfinance as yf
from prophet import Prophet
from prophet.plot import plot_plotly
from plotly import graph_objs as go

START = "2015-01-01"
TODAY = date.today().strftime("%Y-%m-%d")

st.title('Stock Forecast App')

stocks = ('GOOG', 'AAPL', 'MSFT', 'GME')
selected_stock = st.selectbox('Select dataset for prediction', stocks)

n_years = st.slider('Years of prediction:', 1, 4)
period = n_years * 365


@st.cache_data
def load_data(ticker):
    data = yf.download(ticker, START, TODAY)
    data.reset_index(inplace=True)
    return data

	
data_load_state = st.text('Loading data...')
data = load_data(selected_stock)
data_load_state.text('Loading data... done!')

st.subheader('Raw data')
st.write(data.tail())

# Plot raw data
def plot_raw_data():
	fig = go.Figure()
	fig.add_trace(go.Scatter(x=data['Date'], y=data['Open'], name="stock_open"))
	fig.add_trace(go.Scatter(x=data['Date'], y=data['Close'], name="stock_close"))
	fig.layout.update(title_text='Time Series data with Rangeslider', xaxis_rangeslider_visible=True)
	st.plotly_chart(fig)
	
plot_raw_data()

# Predict forecast with Prophet.
df_train = data[['Date','Close']]
df_train = df_train.rename(columns={"Date": "ds", "Close": "y"})

m = Prophet()
m.fit(df_train)

future = m.make_future_dataframe(periods=period)
forecast = m.predict(future)

# Show and plot forecast
st.subheader('Forecast data')
st.write(forecast.tail())
    
st.write(f'Forecast plot for {n_years} years')
fig1 = plot_plotly(m, forecast)
st.plotly_chart(fig1)

st.write("Forecast components")
fig2 = m.plot_components(forecast)
st.write(fig2)'''

import streamlit as st
from datetime import date
import yfinance as yf
from prophet import Prophet
from prophet.plot import plot_plotly
from plotly import graph_objs as go
import pandas as pd

START = "2015-01-01"
TODAY = date.today().strftime("%Y-%m-%d")

st.title('Stock Forecast App')

#stocks = ('GOOG', 'AAPL', 'MSFT', 'GME')
stocks = ( 'RELIANCE.NS','TCS.NS','INFY.NS','HDFCBANK.NS','ICICIBANK.NS','LT.NS','SBIN.NS','BAJFINANCE.NS','HINDUNILVR.NS')
selected_stock = st.selectbox('Select dataset for prediction', stocks)

n_years = st.slider('Years of prediction:', 1, 4)
period = n_years * 365

@st.cache_data
def load_data(ticker):
    data = yf.download(ticker, START, TODAY)
    data.reset_index(inplace=True)
    return data

# --- Load data ---
data_load_state = st.text('Loading data...')
data = load_data(selected_stock)
data_load_state.text('Loading data... done!')

# --- Flatten multi-index columns if present ---
if isinstance(data.columns, pd.MultiIndex):
    data.columns = ['_'.join([str(c) for c in col if c]).strip() for col in data.columns.values]

# --- Detect columns dynamically ---
date_col = next((c for c in data.columns if 'date' in str(c).lower()), None)
close_col = next((c for c in data.columns if 'close' in str(c).lower()), None)
open_col = next((c for c in data.columns if 'open' in str(c).lower()), None)

# --- Validate ---
if data.empty or close_col is None or open_col is None or date_col is None:
    st.error("No valid data fetched from Yahoo Finance. Please try again.")
    st.stop()

st.subheader('Raw data')
st.write(data.tail())

# --- Plot raw data ---
def plot_raw_data():
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=data[date_col], y=data[open_col], name="stock_open"))
    fig.add_trace(go.Scatter(x=data[date_col], y=data[close_col], name="stock_close"))
    fig.layout.update(title_text='Time Series data with Rangeslider', xaxis_rangeslider_visible=True)
    st.plotly_chart(fig)

plot_raw_data()

# --- Prepare data for Prophet ---
df_train = data[[date_col, close_col]].rename(columns={date_col: "ds", close_col: "y"})
df_train['y'] = pd.to_numeric(df_train['y'], errors='coerce')
df_train = df_train.dropna()

if df_train.empty:
    st.error("No valid numeric data available for training. Please try again with another stock.")
    st.stop()

# --- Train Prophet ---
m = Prophet()
m.fit(df_train)

# --- Forecast ---
future = m.make_future_dataframe(periods=period)
forecast = m.predict(future)

# --- Show forecast ---
st.subheader('Forecast data')
st.write(forecast.tail())

st.write(f'Forecast plot for {n_years} years')
fig1 = plot_plotly(m, forecast)
st.plotly_chart(fig1)

st.write("Forecast components")
fig2 = m.plot_components(forecast)
st.write(fig2)

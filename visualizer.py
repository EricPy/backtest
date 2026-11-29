import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import yfinance as yf
from lets_plot import *

# Import data
TICKERS = ["SPY"]

data = yf.download(TICKERS, start="2024-01-01")

closes = data.Close
sma =\
(
    closes
    .rolling(window=5)
    .mean()
    .rename(columns = {"SPY":"sma5"})
    .assign(
        sma20 = closes.rolling(window=20).mean()
    )
)

candlestick = go.Candlestick(
    x = list(data.index),
    open = list(map(lambda x: float(x), data.Open.to_numpy().flatten())),
    high = list(map(lambda x: float(x), data.High.to_numpy().flatten())),
    low = list(map(lambda x: float(x), data.Low.to_numpy().flatten())),
    close = list(map(lambda x: float(x), data.Close.to_numpy().flatten())),
    name = "SPY"
)

layout = go.Layout(title = "Candlestick Chart of SPY",
                    xaxis=dict(title = "Date"),
                    yaxis=dict(title = "Price"))

fig = go.Figure(data = [candlestick], layout=layout)
fig.add_trace(
    go.Scatter(
        x = list(sma.index),
        y = list(map(lambda x: float(x), sma.sma5.to_numpy().flatten())),
        name = "Simple Moving Average 5",
        line=dict(
            color = "#D1EEEA",
        )
    ))

fig.add_trace(
    go.Scatter(
        x = list(sma.index),
        y = list(map(lambda x: float(x), sma.sma20.to_numpy().flatten())),
        name = "Simple Moving Average 20",
        line=dict(
            color = "#FFFF00",
        )
    ))


st.plotly_chart(fig)

st.write(data)
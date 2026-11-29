import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import yfinance as yf
import numpy as np

# Import data
TICKERS = ["SPY"]

data = yf.download(TICKERS, start="2024-01-01")

# Make position series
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

sma_position =\
(
    pd
    .DataFrame(
        data = np.where(sma.sma5 > sma.sma20, 1.0, 0.0),
        index = sma.index,
        columns=["position"]
    )
    .assign(signals = lambda df_: df_.diff())
    .fillna(0)
)

sma_book =\
(
    (closes / closes.shift(1) - 1)
    .rename(columns = {"SPY" : "simple_returns"})
    .fillna(0.0)
    .assign(executed = sma_position.position.shift(1).fillna(0.0))
    .assign(sma_returns = lambda df_: df_.simple_returns * df_.executed)
    .assign(sma_equity = lambda df_: (df_.sma_returns + 1).cumprod() - 1)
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

equity =\
(
    go.Scatter(
        x = list(sma_book.index),
        y = list(map(lambda x: float(x) * 100, sma_book.sma_equity.to_numpy().flatten()))
    )
)

st.markdown("## Pulled OHLC Data")
st.plotly_chart(fig)
st.write(data)

st.markdown("## Simulated Trading book")
st.markdown("Execution shifting to the next day")
st.plotly_chart(go.Figure(data = [equity]))
st.write(sma_book)

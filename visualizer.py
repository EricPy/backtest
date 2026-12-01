import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import yfinance as yf
import numpy as np

# Import data
TICKERS = ["SPY"]

data =\
(
    yf
    .download(TICKERS, start="2024-01-01")
    .droplevel("Ticker", 1)
)

# Make position series
closes = data.Close

sma =\
(
    closes
    .rolling(window=5)
    .mean()
    .rename("sma5")
    .to_frame()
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
    .rename("simple_returns")
    .fillna(0.0)
    .to_frame()
    .assign(executed = sma_position.position.shift(1).fillna(0.0))
    .assign(sma_returns = lambda df_: df_.simple_returns * df_.executed)
    .assign(sma_equity = lambda df_: (df_.sma_returns + 1).cumprod() - 1)
)

candlestick = go.Candlestick(
    x = list(data.index),
    open = list(data.Open),
    high = list(data.High),
    low = list(data.Low),
    close = list(data.Close),
    name = "SPY"
)

layout = go.Layout(title = "Candlestick Chart of SPY",
                    xaxis=dict(title = "Date"),
                    yaxis=dict(title = "Price"))

fig = go.Figure(data = [candlestick], layout=layout)

fig.add_trace(
    go.Scatter(
        x = list(sma.index),
        y = list(sma.sma5),
        name = "Simple Moving Average 5",
        line=dict(
            color = "#D1EEEA",
        )
    ))

fig.add_trace(
    go.Scatter(
        x = list(sma.index),
        y = list(sma.sma20),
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

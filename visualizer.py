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

#=========================================================================================================

# DATA PROCESSING
# < I know this looks like AI but I have no better idea of how to keep things organized >

#=========================================================================================================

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

entry_exit = sma_position.signals.shift(1).fillna(0.0).rename("signal").to_frame()
entry_prices = closes.loc[entry_exit.signal == 1].rename("entry_price")
exit_prices = closes.loc[entry_exit.signal == -1].rename("exit_price")

entry_exit =\
(
    entry_exit
    .join(entry_prices, how="left")
    .join(exit_prices)
)

#=========================================================================================================

# VISUAL FORMATTING
# < I know this looks like AI but I have no better idea of how to keep things organized >

#=========================================================================================================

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
            color = "#00FFFF",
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

fig.add_trace(
    go.Scatter(
        x=list(entry_exit.index),
        y=list(entry_exit.entry_price),
        mode="markers",
        name="Buy Signal",

        # Properties associated with points 
        marker=dict(
            size=12,
            color="#2ED225",
            symbol="triangle-up",
            line=dict(width=1, color="#000000")
        )
    )
)

fig.add_trace(
    go.Scatter(
        x=list(entry_exit.index),
        y=list(entry_exit.exit_price),
        mode="markers",
        name="Sell Signal",

        # Properties associated with points 
        marker=dict(
            size=12,
            color="#FF0000",
            symbol="triangle-down",
            line=dict(width=1, color="#000000")
        )
    )
)

equity =\
(
    go.Scatter(
        x = list(sma_book.index),
        y = list(sma_book.sma_equity)
    )
)

#=========================================================================================================

# DISPLAY CONFIG
# < I know this looks like AI but I have no better idea of how to keep things organized >

#=========================================================================================================

st.set_page_config(layout="wide")
c = st.container()

c.markdown("## SMA Crossover on SPY")
c.markdown("#### Buy when 5 period SMA crosses over 20 period SMA")
left, right = c.columns([2, 1])
left.plotly_chart(fig)
right.write(data.sort_index(ascending=False))

c.markdown("## Simulated Trading PnL")
c.markdown("#### Capital growth with this strategy")
left2, right2 = c.columns([2,1])
left2.plotly_chart(go.Figure(data = [equity]))
right2.write(sma_book.sort_index(ascending=False))

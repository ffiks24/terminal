import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import feedparser

st.set_page_config(
    page_title="My Investment Terminal",
    layout="wide"
)

st.title("My Investment Terminal")

# Load portfolio
portfolio = pd.read_csv("portfolio.csv")

st.sidebar.title("Menu")
page = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Stock Detail", "News"]
)

def get_stock_price(ticker):
    stock = yf.Ticker(ticker)
    data = stock.history(period="2d")

    if data.empty:
        return None, None

    current_price = data["Close"].iloc[-1]

    if len(data) > 1:
        previous_price = data["Close"].iloc[-2]
        daily_change = current_price - previous_price
    else:
        daily_change = 0

    return current_price, daily_change


def show_price_chart(ticker):
    stock = yf.Ticker(ticker)
    data = stock.history(period="6mo")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["Close"],
            mode="lines",
            name=ticker
        )
    )

    fig.update_layout(
        title=f"{ticker} 6-Month Price Chart",
        xaxis_title="Date",
        yaxis_title="Price",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


def get_stock_news(ticker):
    url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US"
    feed = feedparser.parse(url)
    return feed.entries[:10]


if page == "Dashboard":
    st.header("Portfolio Dashboard")

    rows = []

    for _, row in portfolio.iterrows():
        ticker = row["Ticker"]
        shares = row["Shares"]
        avg_buy = row["Average Buy Price"]

        current_price, daily_change = get_stock_price(ticker)

        if current_price is None:
            continue

        cost = shares * avg_buy
        market_value = shares * current_price
        profit_loss = market_value - cost
        profit_loss_percent = (profit_loss / cost) * 100

        rows.append({
            "Ticker": ticker,
            "Shares": shares,
            "Average Buy Price": round(avg_buy, 2),
            "Current Price": round(current_price, 2),
            "Daily Change": round(daily_change, 2),
            "Cost": round(cost, 2),
            "Market Value": round(market_value, 2),
            "Profit/Loss": round(profit_loss, 2),
            "Profit/Loss %": round(profit_loss_percent, 2)
        })

    dashboard = pd.DataFrame(rows)

    total_cost = dashboard["Cost"].sum()
    total_value = dashboard["Market Value"].sum()
    total_profit_loss = dashboard["Profit/Loss"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Cost", f"${total_cost:,.2f}")
    col2.metric("Total Value", f"${total_value:,.2f}")
    col3.metric("Total Profit/Loss", f"${total_profit_loss:,.2f}")

    st.dataframe(dashboard, use_container_width=True)


elif page == "Stock Detail":
    st.header("Stock Detail")

    ticker = st.selectbox("Choose a stock", portfolio["Ticker"])

    current_price, daily_change = get_stock_price(ticker)

    if current_price:
        col1, col2 = st.columns(2)
        col1.metric("Current Price", f"${current_price:,.2f}")
        col2.metric("Daily Change", f"${daily_change:,.2f}")

        show_price_chart(ticker)

        st.subheader(f"Latest News for {ticker}")
        news_items = get_stock_news(ticker)

        for item in news_items:
            st.write(f"**{item.title}**")
            st.write(item.link)
            st.write("---")


elif page == "News":
    st.header("Portfolio News")

    for ticker in portfolio["Ticker"]:
        st.subheader(ticker)
        news_items = get_stock_news(ticker)

        for item in news_items[:3]:
            st.write(f"**{item.title}**")
            st.write(item.link)

        st.write("---")
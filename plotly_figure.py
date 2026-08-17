import plotly.graph_objects as go


def plot_line_chart(data, ticker):
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data['Close'],
            mode='lines',
            name='Close Price'
        )
    )

    fig.update_layout(
        title=f"{ticker} Closing Price Over Time",
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        template="plotly_white"
    )

    return fig

def plot_candlestick_chart(data, ticker):
    fig = go.Figure()

    fig.add_trace(
        go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name=ticker
        )
    )

    fig.update_layout(
        title=f"{ticker} Candlestick Chart",
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        template="plotly_white",
        xaxis_rangeslider_visible=False
    )

    return fig
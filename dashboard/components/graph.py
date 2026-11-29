import pandas as pd
import plotly.graph_objects as go
import streamlit as st

def _prepare_graph_data(data: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(data)

    if df.empty:
        return df

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df = df.sort_values("date").reset_index(drop=True)

    return df

def render_price_sentiment_chart(data: list[dict]):
    st.subheader("주가 vs 감성 추이")

    df = _prepare_graph_data(data)

    if df.empty:
        st.info("주가 및 감성 추이 데이터가 없습니다.")
        return

    fig = go.Figure()

    # 종가
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["close"],
            name="종가",
            mode="lines+markers",
            line=dict(color="#2563EB", width=3),
            marker=dict(size=6),
        )
    )

    # 감성 점수
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["sentiment_score"],
            name="감성 점수",
            mode="lines+markers",
            line=dict(color="#F59E0B", width=3),
            marker=dict(size=6),
            yaxis="y2",
            connectgaps=False,
        )
    )

    fig.update_layout(
        xaxis=dict(title="날짜"),
        yaxis=dict(title="종가"),
        yaxis2=dict(
            title="감성 점수",
            overlaying="y",
            side="right",
            range=[-1, 1],
            zeroline=True,
            zerolinecolor="gray",
        ),
        hovermode="x unified",
        legend=dict(orientation="h", y=1.1),
        margin=dict(l=60, r=70, t=60, b=50),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False},
    )

def render_lagged_returns_chart(data: list[dict]):
    st.subheader("시차별 감성 vs 주가 등락률")

    df = pd.DataFrame(data)

    if df.empty:
        st.info("시차별 분석 데이터가 없습니다.")
        return

    fig = go.Figure()

    lag_configs = [
        ("return_d1", "D+1 등락률", "#2563EB"),
        ("return_d2", "D+2 등락률", "#16A34A"),
        ("return_d3", "D+3 등락률", "#F59E0B"),
    ]

    for column, name, color in lag_configs:
        plot_df = df[
            df["sentiment_score"].notna()
            & df[column].notna()
        ]

        fig.add_trace(
            go.Scatter(
                x=plot_df["sentiment_score"],
                y=plot_df[column],
                name=name,
                mode="markers",
                marker=dict(
                    color=color,
                    size=9,
                    opacity=0.7,
                ),
                text=plot_df["date"],
                hovertemplate=(
                    "감성 점수: %{x:.3f}<br>"
                    "등락률: %{y:.2f}%<br>"
                    "날짜: %{text}<extra>%{fullData.name}</extra>"
                ),
            )
        )

    fig.update_layout(
        xaxis=dict(
            title="당일 감성 점수",
            range=[-1, 1],
            zeroline=True,
            zerolinecolor="gray",
        ),
        yaxis=dict(
            title="이후 주가 등락률 (%)",
            zeroline=True,
            zerolinecolor="gray",
        ),
        hovermode="closest",
        legend=dict(orientation="h", y=1.1),
        margin=dict(l=60, r=40, t=60, b=50),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False},
    )

def render_moving_average_chart(data: list[dict]):
    st.subheader("이동평균 감성 vs 주가")

    df = _prepare_graph_data(data)

    if df.empty:
        st.info("이동평균 분석 데이터가 없습니다.")
        return

    fig = go.Figure()

    # 종가
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["close"],
            name="종가",
            mode="lines+markers",
            line=dict(color="#2563EB", width=3),
            marker=dict(size=6),
        )
    )

    # 3거래일 이동평균 감성
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["sentiment_ma3"],
            name="3일 이동평균 감성",
            mode="lines+markers",
            line=dict(color="#F59E0B", width=3),
            marker=dict(size=6),
            yaxis="y2",
            connectgaps=False,
        )
    )

    fig.update_layout(
        xaxis=dict(title="날짜"),
        yaxis=dict(title="종가"),
        yaxis2=dict(
            title="3일 이동평균 감성 점수",
            overlaying="y",
            side="right",
            range=[-1, 1],
            zeroline=True,
            zerolinecolor="gray",
        ),
        hovermode="x unified",
        legend=dict(orientation="h", y=1.1),
        margin=dict(l=60, r=70, t=60, b=50),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False},
    )
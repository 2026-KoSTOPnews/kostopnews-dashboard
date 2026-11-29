import pandas as pd
import numpy as np
from scipy.stats import pearsonr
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

    with st.expander("📖 그래프 설명 및 해석 방법"):
        st.markdown("""
        주가와 뉴스 감성 점수의 날짜별 변화 추이를 비교합니다.

        **그래프 구성**
        - **X축:** 날짜
        - **왼쪽 Y축:** 주가 종가
        - **오른쪽 Y축:** 뉴스 감성 점수 (-1 ~ 1)
        - **파란색 선:** 기업의 주가 종가
        - **주황색 선:** 뉴스 감성 점수

        **그래프 해석**
        - 감성 점수가 상승하고 주가도 상승하는 경우
          → 긍정적인 뉴스 감성과 주가 상승이 함께 나타나는 경향
        - 감성 점수가 하락하고 주가도 하락하는 경우
          → 부정적인 뉴스 감성과 주가 하락이 함께 나타나는 경향
        - 감성 점수와 주가가 서로 다른 방향으로 움직이는 경우
          → 뉴스 감성과 주가 흐름이 일치하지 않는 상황

        ※ 뉴스 감성 점수가 없는 날짜는 그래프에 연결되지 않습니다.
        
        ※ 두 지표의 변화 추이를 비교하는 것으로, 감성 점수가 주가 변동의 원인임을 의미하지는 않습니다.
        """)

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

    with st.expander("📖 그래프 설명 및 해석 방법"):
        st.markdown("""
        뉴스 감성 점수와 이후 주가 변동 간의 관계를 분석합니다.

        **그래프 구성**
        - **X축:** 당일(D)의 뉴스 감성 점수
        - **Y축:** 이후 1\~3거래일(D+1\~D+3)의 주가 등락률
        - **점 하나:** 특정 날짜의 감성 점수와 이후 주가 등락률
        - **추세선:** 전체 데이터의 전반적인 변화 방향
        - **상관계수(r):** 두 변수 사이의 선형적인 관계와 강도

        **추세선 해석**
        - **양의 상관관계:** 오른쪽 위로 올라가는 추세선
          → 긍정적인 감성일수록 이후 주가가 상승하는 경향
        - **음의 상관관계:** 오른쪽 아래로 내려가는 추세선
          → 긍정적인 감성일수록 이후 주가 등락률이 낮아지는 경향
        - **상관관계가 약함:** 거의 수평인 추세선
          → 뚜렷한 선형 관계가 나타나지 않음

        **상관계수(r) 해석**
        - 1에 가까울수록 강한 양의 상관관계
        - -1에 가까울수록 강한 음의 상관관계
        - 0에 가까울수록 약한 선형 상관관계

        **시차별 비교**
        D+1, D+2, D+3의 추세선과 상관계수를 비교하여
        뉴스 감성과 이후 주가 변동 간의 관계가
        어느 시점에서 상대적으로 강하게 나타나는지 확인할 수 있습니다.

        ※ 상관관계가 인과관계를 의미하지는 않습니다.
        주가에는 뉴스 감성 외에도 다양한 요인이 영향을 미칩니다.
        """)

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
        ].copy()

        if plot_df.empty:
            continue

        x = plot_df["sentiment_score"].astype(float)
        y = plot_df[column].astype(float)

        # 산점도
        fig.add_trace(
            go.Scatter(
                x=x,
                y=y,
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

        # 데이터가 2개 이상이고 X값이 다양할 때 추세선 계산
        if len(plot_df) >= 2 and x.nunique() >= 2:
            slope, intercept = np.polyfit(x, y, 1)

            trend_x = np.linspace(x.min(), x.max(), 100)
            trend_y = slope * trend_x + intercept

            # 피어슨 상관계수
            correlation = pearsonr(x, y).statistic

            fig.add_trace(
                go.Scatter(
                    x=trend_x,
                    y=trend_y,
                    name=f"{name} 추세선 (r={correlation:.2f})",
                    mode="lines",
                    line=dict(
                        color=color,
                        width=3,
                        dash="solid",
                    ),
                    hoverinfo="skip",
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

    with st.expander("📖 그래프 설명 및 해석 방법"):
        st.markdown("""
        최근 3거래일의 뉴스 감성 점수 평균과 주가 종가의 변화 추이를 비교합니다.

        **그래프 구성**
        - **X축:** 날짜
        - **왼쪽 Y축:** 주가 종가
        - **오른쪽 Y축:** 3거래일 이동평균 감성 점수 (-1 ~ 1)
        - **파란색 선:** 주가 종가
        - **주황색 선:** 3거래일 이동평균 감성 점수

        **3거래일 이동평균이란?**

        해당 거래일을 포함한 최근 3거래일의 감성 점수를 평균한 값입니다.

        예를 들어 11월 27일의 이동평균 감성 점수는 다음과 같이 계산합니다.

        (11월 25일 감성 + 11월 26일 감성 + 11월 27일 감성) / 3

        **그래프 해석**
        - 이동평균 감성 점수가 상승하는 경우
          → 최근 뉴스 감성이 전반적으로 긍정적인 방향으로 변화
        - 이동평균 감성 점수가 하락하는 경우
          → 최근 뉴스 감성이 전반적으로 부정적인 방향으로 변화
        - 감성 점수와 주가가 비슷한 방향으로 움직이는 경우
          → 뉴스 감성 흐름과 주가 흐름이 함께 나타나는 경향
        - 서로 다른 방향으로 움직이는 경우
          → 뉴스 감성 흐름과 주가 흐름이 일치하지 않는 상황

        ※ 최근 3거래일 중 감성 데이터가 누락된 날짜가 있으면 이동평균을 계산하지 않습니다.
        
        ※ 이동평균은 단기적인 감성 변동을 완화하여 전반적인 흐름을 확인하기 위한 지표이며, 주가 변동의 원인을 의미하지는 않습니다.
        """)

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
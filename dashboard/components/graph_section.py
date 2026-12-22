from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import streamlit as st

from components.graph import render_price_sentiment_chart, render_lagged_returns_chart, render_moving_average_chart

def render_graph_section(company, get_company_graph, selected_date):
    st.subheader("주가 및 감성 추이 분석")

    today = datetime.now(ZoneInfo("Asia/Seoul")).date()

    date_range = st.date_input(
        "그래프 조회 기간",
        value=(
            selected_date - timedelta(days=30),
            selected_date,
        ),
        max_value=today,
        key="graph_date_range",
    )

    if len(date_range) != 2:
        return

    start_date, end_date = date_range

    company_id = (
        company.get("id", company.get("company_id"))
        if isinstance(company, dict)
        else company.id
    )

    try:
        graph_data = get_company_graph(
            company_id=company_id,
            start_date=start_date,
            end_date=end_date,
        )

        # 그래프 탭
        tab_price, tab_lagged, tab_moving = st.tabs([
            "주가 vs 감성 추이",
            "시차별 감성 vs 등락률",
            "이동평균 감성 vs 주가",
        ])

        with tab_price:
            render_price_sentiment_chart(
                graph_data["price_sentiment"]
            )

        with tab_lagged:
            render_lagged_returns_chart(
                graph_data["lagged_returns"]
            )

        with tab_moving:
            close_by_date = {
                item["date"]: item["close"]
                for item in graph_data["price_sentiment"]
            }

            moving_average_data = [
                {
                    **item,
                    "close": close_by_date.get(item["date"]),
                }
                for item in graph_data["moving_average"]
            ]

            render_moving_average_chart(
                moving_average_data
            )

    except Exception as e:
        st.error(f"그래프 데이터를 불러오지 못했습니다: {e}")
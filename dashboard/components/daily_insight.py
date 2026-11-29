import streamlit as st
import requests

def render_daily_insight(
    selected_date,
    company,
    get_company_daily_insight,
):
    st.subheader("📈 AI 종합 분석")

    try:
        result = get_company_daily_insight(
            company["id"],
            selected_date,
        )

        if not result or not result.get("integrated_analysis"):
            st.info("해당 날짜의 종합 분석 결과가 없습니다.")
            return

        st.markdown(result["integrated_analysis"])

    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            st.info("해당 날짜의 종합 분석 결과가 없습니다.")
        else:
            st.error("종합 분석 결과를 불러오지 못했습니다.")

    except requests.RequestException:
        st.error("서버와 통신하는 중 오류가 발생했습니다.")
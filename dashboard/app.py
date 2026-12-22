import streamlit as st

from api import get_companies, get_company_sentiment, get_company_keywords, get_company_word_cloud, get_company_daily_insight, get_company_graph

from components.company_selector import render_company_selector
from components.sentiment import render_sentiment_chart
from components.news import render_news
from components.keywords import render_keywords_chart
from components.wordcloud import render_word_cloud
from components.wordcloud_section import render_wordcloud_section
from components.analysis_section import render_sentiment_section
from components.news_section import render_news_section
from components.date_selector import render_date_selector
from components.daily_insight import render_daily_insight
from components.graph_section import render_graph_section

st.set_page_config(
    page_title="News Analysis",
    page_icon="📰",
    layout="wide",
)

st.html(
    """
    <div style="
        font-size: 2.5rem;
        font-weight: 700;
        line-height: 1.5;
        margin-bottom: 1.5rem;
    ">
        📰 KoSTOPnews | 기업별 뉴스 및 시장 분석 대시보드
    </div>
    """
)

# --------------------------------------------------
# 기업 선택
# --------------------------------------------------
companies = get_companies()
company = render_company_selector(companies)

st.write("")

# --------------------------------------------------
# 날짜 선택
# --------------------------------------------------
selected_date = render_date_selector()

st.write("")
st.divider()

# --------------------------------------------------
# 분석 메뉴
# --------------------------------------------------
selected_tab = st.segmented_control(
    "분석 메뉴",
    options=[
        "📋 뉴스",
        "📰 기사 분석",
        "📈 주가·감성 분석",
        "🤖 AI 종합 분석",
    ],
    default="📋 뉴스",
    label_visibility="collapsed",
    key="analysis_tab",
)

# --------------------------------------------------
# 선택된 영역만 실행
# --------------------------------------------------
if selected_tab == "📈 주가·감성 분석":
    render_graph_section(
        company,
        get_company_graph,
        selected_date,
    )

elif selected_tab == "🤖 AI 종합 분석":
    render_daily_insight(
        selected_date,
        company,
        get_company_daily_insight,
    )

elif selected_tab == "📰 기사 분석":
    render_sentiment_section(
        selected_date,
        company,
        get_company_sentiment,
        get_company_keywords,
        get_company_word_cloud,
        render_wordcloud_section,
        render_sentiment_chart,
        render_keywords_chart,
        render_word_cloud,
    )

elif selected_tab == "📋 뉴스":
    render_news_section(
        selected_date,
        company,
        render_news,
    )
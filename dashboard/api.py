import os
import streamlit as st

import requests

# API_URL = (
#     st.secrets.get("FASTAPI_URL", "")
#     if hasattr(st, "secrets")
#     else ""
# ) or os.getenv("FASTAPI_URL", "")
API_URL = os.getenv("FASTAPI_URL", "http://localhost:8000")
def get_companies():
    response = requests.get(f"{API_URL}/api/companies")
    response.raise_for_status()
    return response.json()

def get_company_sentiment(company_id: int, target_date):
    response = requests.get(
        f"{API_URL}/api/companies/{company_id}/sentiment",
        params={
            "target_date": target_date.isoformat(),
        },
    )
    response.raise_for_status()
    return response.json()

def get_company_keywords(company_id: int, target_date):
    response = requests.get(
        f"{API_URL}/api/companies/{company_id}/keywords",
        params={
            "target_date": target_date.isoformat(),
        },
    )
    response.raise_for_status()
    return response.json()

def get_news_by_date(company_id: int, target_date, page: int = 1, size: int = 5):
    response = requests.get(
        f"{API_URL}/api/companies/{company_id}/news",
        params={
            "target_date": target_date.isoformat(),
            "page": page,
            "size": size,
        },
    )
    response.raise_for_status()
    return response.json()

def get_company_word_cloud(company_id: int, target_date, period_type: str = "daily", text_type: str = "title", limit: int = 100):
    response = requests.get(
        f"{API_URL}/api/companies/{company_id}/word-cloud",
        params={
            "target_date": target_date.isoformat(),
            "period_type": period_type,
            "text_type": text_type,
            "limit": limit,
        },
    )
    response.raise_for_status()
    return response.json()

def get_company_daily_insight(company_id: int, target_date):
    response = requests.get(
        f"{API_URL}/api/companies/{company_id}/daily-insights",
        params={
            "target_date": target_date.isoformat(),
        },
    )
    response.raise_for_status()
    return response.json()

def get_company_graph(company_id: int, start_date, end_date):
    response = requests.get(
        f"{API_URL}/api/companies/{company_id}/graph",
        params={
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        },
    )
    response.raise_for_status()
    return response.json()
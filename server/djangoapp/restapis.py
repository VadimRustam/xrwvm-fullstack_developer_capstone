import os
import logging
import requests

from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()

logger = logging.getLogger(__name__)

backend_url = os.getenv(
    "backend_url", "http://localhost:3030"
).rstrip("/")

sentiment_analyzer_url = os.getenv(
    "sentiment_analyzer_url", "http://localhost:5050/"
).rstrip("/")


def get_request(endpoint, **kwargs):
    response = requests.get(
        backend_url + endpoint,
        params=kwargs,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def analyze_review_sentiments(text):
    request_url = (
        sentiment_analyzer_url + "/analyze/" + quote(text, safe="")
    )
    response = requests.get(request_url, timeout=60)
    response.raise_for_status()
    return response.json()


def post_review(data_dict):
    response = requests.post(
        backend_url + "/insert_review",
        json=data_dict,
        timeout=30
    )
    response.raise_for_status()
    return response.json()

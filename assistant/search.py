"""Online integrations. Never return raw HTTP errors or credential-bearing URLs."""

import os
import webbrowser
from urllib.parse import quote, urlencode

import requests

SEARCH = {
    "search google": ("https://www.google.com/search", "q"),
    "search youtube": ("https://www.youtube.com/results", "search_query"),
    "where is": ("https://www.google.com/maps/search/", "query"),
}


def browse(command, text):
    url, key = SEARCH[command]
    params = {key: text}
    if command == "where is":
        params["api"] = 1
    if webbrowser.open(url + "?" + urlencode(params)):
        return "Opened your browser."
    return "No browser available."


def lookup(command, query):
    try:
        if command == "news":
            key = os.getenv("NEWS_API_KEY", "").strip()
            if not key:
                return "Set NEWS_API_KEY in .env to enable headlines."
            response = requests.get(
                "https://newsapi.org/v2/top-headlines",
                params={"country": "us", "pageSize": 5},
                headers={"X-Api-Key": key},
                timeout=8,
            )
            response.raise_for_status()
            return (
                "\n".join(
                    item["title"]
                    for item in response.json()["articles"]
                    if item.get("title")
                )
                or "No headlines."
            )
        if command == "wikipedia":
            title = quote(query.replace(" ", "_"), safe="")
            response = requests.get(
                "https://en.wikipedia.org/api/rest_v1/page/summary/" + title,
                headers={
                    "User-Agent": "AcademicVoiceAssistant/1.0 (Python desktop assistant)"
                },
                timeout=8,
            )
            response.raise_for_status()
            return response.json().get("extract") or "No summary found."
        app_id = os.getenv("WOLFRAM_APP_ID", "").strip()
        if not app_id:
            return "Set WOLFRAM_APP_ID in .env to enable Wolfram queries."
        response = requests.get(
            "https://api.wolframalpha.com/v1/result",
            params={"appid": app_id, "i": query},
            timeout=8,
        )
        response.raise_for_status()
        return response.text.strip() or "No result."
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError):
        return "Lookup failed. Check connectivity, service access and your query."

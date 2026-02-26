import os
import time
import requests

API_KEY = os.getenv("API_KEY")
TG_TOKEN = os.getenv("TG_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}

MIN_TIME = 15
MAX_TIME = 75

segnalate = set()

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, data=payload)

def get_live_matches():
    url = f"{BASE_URL}/fixtures?live=all"
    r = requests.get(url, headers=HEADERS)
    return r.json().get("response", [])

def get_stats(fixture_id):
    url = f"{BASE_URL}/fixtures/statistics?fixture={fixture_id}"
    r = requests.get(url, headers=HEADERS)
    return r.json().get("response", [])

def check_rules(minute, stats):
    if minute < MIN_TIME or minute > MAX_TIME:
        return False

    for team in stats:
        values = {s["type"]: s["value"] for s in team["statistics"]}

        shots = int(values.get("Shots Total", 0) or 0)
        xg = float(values.get("Expected Goals", 0) or 0)
        goals = int(values.get("Goals", 0) or 0)
        dangerous = int(values.get("Dangerous Attacks", 0) or 0)

        if shots >= 13:
            return True
        if xg >= 1 and goals == 0:
            return True
        if dangerous >= 45:
            return True

    return False

while True:
    try:
        matches = get_live_matches()

        for match in matches:
            fixture_id = match["fixture"]["id"]
            minute = match["fixture"]["status"]["elapsed"]
            home = match["teams"]["home"]["name"]
            away = match["teams"]["away"]["name"]

            if fixture_id in segnalate:
                continue

            stats = get_stats(fixture_id)

            if check_rules(minute, stats):
                send_telegram(f"Segnale Live ⚽ {home} vs {away} - {minute}'")
                segnalate.add(fixture_id)

        time.sleep(60)

    except Exception as e:
        print("Errore:", e)
        time.sleep(60)

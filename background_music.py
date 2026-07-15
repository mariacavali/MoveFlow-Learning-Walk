import os
import requests
from dotenv import load_dotenv

load_dotenv()

EPIDEMIC_API_KEY = os.getenv("EPIDEMIC_SOUND_API_KEY")
BASE_URL = "https://partner-content-api.epidemicsound.com/v0"


def pick_search_term(study_text):
    text = study_text.lower()

    if any(word in text for word in ["history", "war", "century", "ancient", "revolution", "empire"]):
        return "epic"
    if any(word in text for word in ["biology", "chemistry", "physics", "science", "cell", "atom", "theory"]):
        return "ambient"
    if any(word in text for word in ["music", "art", "jazz", "harmony", "melody"]):
        return "jazz"
    if any(word in text for word in ["math", "economics", "finance", "business", "statistics"]):
        return "focus"
    return "calm"


def get_background_music(study_text, output_path="background_music.mp3"):
    if not EPIDEMIC_API_KEY:
        return None

    term = pick_search_term(study_text)

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {EPIDEMIC_API_KEY}",
        "x-partner-user-id": "moveflow-demo-user",
    }

    try:
        search_response = requests.get(
            f"{BASE_URL}/tracks/search",
            headers=headers,
            params={"term": term, "limit": 1},
            timeout=10,
        )
        search_response.raise_for_status()
        results = search_response.json().get("tracks", [])

        if not results:
            return None

        track_id = results[0]["id"]

        download_response = requests.get(
            f"{BASE_URL}/tracks/{track_id}/download",
            headers=headers,
            params={"format": "mp3", "quality": "normal"},
            timeout=10,
        )
        download_response.raise_for_status()
        audio_url = download_response.json().get("url")

        if not audio_url:
            return None

        audio_file_response = requests.get(audio_url, timeout=15)
        audio_file_response.raise_for_status()

        with open(output_path, "wb") as music_file:
            music_file.write(audio_file_response.content)

        return output_path

    except Exception:
        return None
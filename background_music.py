import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv()

EPIDEMIC_API_KEY = os.getenv("EPIDEMIC_SOUND_API_KEY")
BASE_URL = "https://partner-content-api.epidemicsound.com/v0"


def pick_search_term(study_text):
    text = study_text.lower()

    if any(
        word in text
        for word in [
            "history",
            "war",
            "century",
            "ancient",
            "revolution",
            "empire",
        ]
    ):
        return "epic"

    if any(
        word in text
        for word in [
            "biology",
            "chemistry",
            "physics",
            "science",
            "cell",
            "atom",
            "theory",
        ]
    ):
        return "ambient"

    if any(
        word in text
        for word in [
            "music",
            "art",
            "jazz",
            "harmony",
            "melody",
        ]
    ):
        return "jazz"

    if any(
        word in text
        for word in [
            "math",
            "economics",
            "finance",
            "business",
            "statistics",
        ]
    ):
        return "focus"

    return "calm"


def get_background_music(
    study_text,
    output_path="background_music.mp3",
):
    if not EPIDEMIC_API_KEY:
        print("BACKGROUND MUSIC ERROR: API key is missing.")
        return None

    term = pick_search_term(study_text)

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {EPIDEMIC_API_KEY}",
        "x-partner-user-id": "moveflow-demo-user",
    }

    try:
        print("BACKGROUND MUSIC SEARCH TERM:", term)

        search_response = requests.get(
            f"{BASE_URL}/tracks/search",
            headers=headers,
            params={
                "term": term,
                "limit": 1,
            },
            timeout=15,
        )

        print(
            "BACKGROUND MUSIC SEARCH STATUS:",
            search_response.status_code,
        )

        search_response.raise_for_status()

        results = search_response.json().get("tracks", [])

        if not results:
            print("BACKGROUND MUSIC ERROR: No tracks found.")
            return None

        track = results[0]
        track_id = track["id"]
        track_title = track.get("title", "Unknown track")

        print("BACKGROUND MUSIC TRACK:", track_title)
        print("BACKGROUND MUSIC TRACK ID:", track_id)

        download_response = requests.get(
            f"{BASE_URL}/tracks/{track_id}/download",
            headers=headers,
            params={
                "format": "mp3",
                "quality": "normal",
            },
            timeout=15,
        )

        print(
            "BACKGROUND MUSIC DOWNLOAD STATUS:",
            download_response.status_code,
        )

        download_response.raise_for_status()

        audio_url = download_response.json().get("url")

        if not audio_url:
            print("BACKGROUND MUSIC ERROR: No audio URL returned.")
            return None

        audio_file_response = requests.get(
            audio_url,
            timeout=30,
        )

        print(
            "BACKGROUND MUSIC FILE STATUS:",
            audio_file_response.status_code,
        )

        audio_file_response.raise_for_status()

        output_file = Path(output_path).expanduser().resolve()

        with open(output_file, "wb") as music_file:
            music_file.write(audio_file_response.content)

        if not output_file.is_file():
            print("BACKGROUND MUSIC ERROR: File was not created.")
            return None

        file_size = output_file.stat().st_size

        print("BACKGROUND MUSIC SAVED:", output_file)
        print("BACKGROUND MUSIC SIZE:", file_size)

        if file_size == 0:
            print("BACKGROUND MUSIC ERROR: File is empty.")
            return None

        return str(output_file)

    except requests.RequestException as error:
        print("BACKGROUND MUSIC REQUEST ERROR:", error)
        return None

    except Exception as error:
        print("BACKGROUND MUSIC ERROR:", error)
        return None
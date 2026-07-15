import re
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url):
    match = re.search(r"(?:v=|youtu\.be/|embed/)([A-Za-z0-9_-]{11})", url)
    if match:
        return match.group(1)
    return None


def get_youtube_transcript(url):
    """
    Returns (transcript_text, error_message).
    Exactly one of the two will be None.
    """
    if not url or not url.strip():
        return None, None

    video_id = extract_video_id(url.strip())
    if not video_id:
        return None, "⚠️ That doesn't look like a valid YouTube link."

    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        text = " ".join(segment["text"] for segment in transcript_list)
        return text, None
    except Exception:
        return None, "⚠️ Couldn't retrieve a transcript for this video. It may not have captions available."
import re

from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url):
    match = re.search(
        r"(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})",
        url,
    )

    if match:
        return match.group(1)

    return None


def get_youtube_transcript(url):
    if not url or not url.strip():
        return None, None

    video_id = extract_video_id(url.strip())

    if not video_id:
        return None, "⚠️ That doesn't look like a valid YouTube link."

    try:
        transcript = YouTubeTranscriptApi().fetch(video_id)

        text = " ".join(
            snippet.text.strip()
            for snippet in transcript.snippets
            if snippet.text.strip()
        )

        if not text:
            return None, (
                "⚠️ This video has no accessible transcript. "
                "Please upload a document or paste the text."
            )

        return text, None

    except Exception as error:
        return None, (
            "⚠️ This video has no accessible transcript. "
            "Please upload a document or paste the text. "
            f"Details: {error}"
        )

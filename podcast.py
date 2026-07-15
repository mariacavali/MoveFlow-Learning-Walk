from openai import OpenAI
from dotenv import load_dotenv
import os
import re

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def markdown_to_plain_text(markdown_text):
    """Strip markdown formatting so TTS doesn't read symbols aloud."""
    text = re.sub(r'#{1,6}\s*', '', markdown_text)
    text = re.sub(r'[*_`]', '', text)
    text = re.sub(r'[📖💭🚶✅]', '', text)
    return text.strip()


def generate_podcast_audio(markdown_text, output_path="output_podcast.mp3"):
    """Convert the learning walk markdown into an MP3 narration."""
    plain_text = markdown_to_plain_text(markdown_text)

    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=plain_text
    )

    with open(output_path, "wb") as audio_file:
        audio_file.write(response.content)

    return output_path

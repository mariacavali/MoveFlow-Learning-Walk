from pathlib import Path
from uuid import uuid4

import gradio as gr

from audio_mixer import mix_voice_and_music
from background_music import get_background_music
from document_reader import read_uploaded_file
from generator import generate_session
from moveflow_subject_feature import detect_subject
from podcast import generate_podcast_audio
from youtube_input import get_youtube_transcript


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

CHARACTER_IMAGES = {
    "science": ASSETS_DIR / "character_science.png",
    "music": ASSETS_DIR / "character_music.png",
    "business": ASSETS_DIR / "character_business.png",
    "psychology": ASSETS_DIR / "character_psychology.png",
    "language": ASSETS_DIR / "character_language.png",
    "miscellaneous": ASSETS_DIR / "character_general.png",
}

SUBJECT_MESSAGES = {
    "science": "🔬 Looks like you are learning something scientific today.",
    "music": "🎵 Your music learning walk is warming up.",
    "business": "💼 Your business learning walk is being prepared.",
    "psychology": "🧠 Let’s explore how the mind works.",
    "language": "🌍 Your language learning walk is being prepared.",
    "miscellaneous": "✨ Your learning walk is being prepared.",
}


def character_path(subject_key: str) -> str:
    path = CHARACTER_IMAGES.get(
        subject_key,
        CHARACTER_IMAGES["miscellaneous"],
    )

    if not path.is_file():
        return str(CHARACTER_IMAGES["miscellaneous"])

    return str(path)


def initial_character_path() -> str:
    return character_path("miscellaneous")


def loading_state():
    return (
        initial_character_path(),
        "✨ Reading your material and preparing your learning walk...",
    )


def valid_audio_path(audio_path) -> str:
    if not audio_path:
        raise RuntimeError("The podcast generator did not return an audio file.")

    path = Path(audio_path).expanduser()

    if not path.is_absolute():
        path = BASE_DIR / path

    path = path.resolve()

    if not path.is_file():
        raise RuntimeError(f"The podcast audio file was not created: {path}")

    if path.stat().st_size == 0:
        raise RuntimeError("The podcast audio file is empty.")

    return str(path)


def create_learning_walk(
    uploaded_file,
    pasted_text,
    youtube_url,
    music_enabled,
):
    try:
        print(
            f"Music toggle received: {music_enabled!r} "
            f"(type={type(music_enabled).__name__})"
        )

        if pasted_text and pasted_text.strip():
            study_material = pasted_text.strip()

        elif uploaded_file:
            study_material = read_uploaded_file(uploaded_file)

        elif youtube_url and youtube_url.strip():
            transcript, error = get_youtube_transcript(youtube_url)

            if error:
                return (
                    error,
                    gr.update(value=None, visible=False),
                    initial_character_path(),
                    "⚠️ YouTube transcript unavailable.",
                )

            study_material = transcript

        else:
            return (
                "⚠️ Please upload a document, paste text, or add a YouTube link first.",
                gr.update(value=None, visible=False),
                initial_character_path(),
                "Add study material to begin.",
            )

        if not study_material or not study_material.strip():
            return (
                "⚠️ No readable text was found. "
                "The PDF may contain scanned images instead of selectable text.",
                gr.update(value=None, visible=False),
                initial_character_path(),
                "⚠️ No readable study material found.",
            )

        subject_key = detect_subject(study_material)
        selected_character = character_path(subject_key)
        subject_message = SUBJECT_MESSAGES.get(
            subject_key,
            SUBJECT_MESSAGES["miscellaneous"],
        )

        result_text = generate_session(study_material)

        if not result_text or not str(result_text).strip():
            raise RuntimeError("The learning-walk generator returned no text.")

        podcast_text = str(result_text)[:4000]

        # Use a unique filename on every run.
        # This prevents the browser from replaying a previously cached mixed file.
        run_id = uuid4().hex[:10]
        voice_output_path = BASE_DIR / f"output_podcast_{run_id}.mp3"

        voice_audio_path = valid_audio_path(
            generate_podcast_audio(
                podcast_text,
                output_path=str(voice_output_path),
            )
        )

        final_audio_path = voice_audio_path
        final_status = f"{subject_message} ✅ Voice-only podcast ready."

        if music_enabled is True:
            try:
                music_path = get_background_music(study_material)

                if music_path:
                    music_file = Path(music_path).expanduser()

                    if not music_file.is_absolute():
                        music_file = BASE_DIR / music_file

                    music_file = music_file.resolve()

                    if music_file.is_file() and music_file.stat().st_size > 0:
                        mixed_output_path = (
                            BASE_DIR / f"moveflow_podcast_{run_id}.mp3"
                        )

                        mixed_path = mix_voice_and_music(
                            voice_path=voice_audio_path,
                            music_path=str(music_file),
                            output_path=str(mixed_output_path),
                        )
                        final_audio_path = valid_audio_path(mixed_path)
                        final_status = (
                            f"{subject_message} ✅ Podcast with background music ready."
                        )
                    else:
                        final_status = (
                            f"{subject_message} ✅ Podcast ready. "
                            "Background music was unavailable, so voice-only audio was used."
                        )
                else:
                    final_status = (
                        f"{subject_message} ✅ Podcast ready. "
                        "Background music was unavailable, so voice-only audio was used."
                    )

            except Exception as music_error:
                print(
                    "Background music failed; using voice-only audio:",
                    music_error,
                )
                final_audio_path = voice_audio_path
                final_status = (
                    f"{subject_message} ✅ Podcast ready. "
                    "Background music was unavailable, so voice-only audio was used."
                )

        final_audio_path = valid_audio_path(final_audio_path)

        return (
            result_text,
            gr.update(
                value=final_audio_path,
                visible=True,
            ),
            selected_character,
            final_status,
        )

    except Exception as error:
        print(f"ERROR in create_learning_walk: {error}")

        return (
            f"⚠️ Something went wrong: {error}",
            gr.update(value=None, visible=False),
            initial_character_path(),
            f"⚠️ {error}",
        )


def update_input_visibility(source_type):
    return (
        gr.update(visible=source_type == "Upload document"),
        gr.update(visible=source_type == "Paste text"),
        gr.update(visible=source_type == "YouTube link"),
    )


custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg-warm: #fdfcfa;
    --card-white: #ffffff;
    --border-soft: #ece8df;
    --pill-bg: #f6f5f0;
    --pink: #e7c2d6;
    --pink-soft: #fff3f8;
    --periwinkle: #c7d3f7;
    --text-dark: #211f1a;
    --text-muted: #76736c;
}

* {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

body {
    background: var(--bg-warm) !important;
}

.gradio-container {
    max-width: 1080px !important;
    margin: 0 auto !important;
    padding: 42px 28px 60px !important;
    background: var(--bg-warm) !important;
}

#header {
    text-align: center;
    margin-bottom: 14px;
}

#header .logo-chip {
    display: inline-block;
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: linear-gradient(135deg, var(--pink), var(--periwinkle));
    vertical-align: middle;
    margin-right: 10px;
}

#header h1 {
    display: inline;
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--text-dark);
    vertical-align: middle;
}

#header p {
    color: var(--text-muted);
    font-size: 16px;
    font-weight: 500;
    margin-top: 12px;
}

#working-box {
    max-width: 660px;
    margin: 0 auto 34px;
    background: var(--pill-bg);
    color: var(--text-muted);
    padding: 12px 18px;
    border-radius: 999px;
    text-align: center;
    font-weight: 700;
    font-size: 12.5px;
}

#input-panel,
#output-panel {
    border: 1px solid var(--border-soft) !important;
    border-radius: 28px !important;
    padding: 28px !important;
    background: var(--card-white) !important;
}

#output-panel {
    background: linear-gradient(180deg, #ffffff 0%, #fdf6fa 100%) !important;
}

#upload-box {
    border: 2px dashed #d77fa7 !important;
    border-radius: 22px !important;
    background: var(--pink-soft) !important;
}

/* BUG 2 FIX: force all upload-box text and icons to dark colors */
#upload-box,
#upload-box *,
#upload-box span,
#upload-box p,
#upload-box div,
#upload-box button,
#upload-box svg {
    color: #211f1a !important;
    fill: #211f1a !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

#paste-box textarea {
    min-height: 220px !important;
    border-radius: 22px !important;
    border: 1px solid var(--border-soft) !important;
    background: var(--pill-bg) !important;
    color: var(--text-dark) !important;
}

#youtube-box input {
    border-radius: 16px !important;
    border: 1px solid var(--border-soft) !important;
    background: var(--pill-bg) !important;
    color: var(--text-dark) !important;
}

#source-selector {
    margin-bottom: 14px !important;
}

#source-selector label {
    color: var(--text-dark) !important;
    font-weight: 700 !important;
}

#source-selector .wrap {
    gap: 8px !important;
}

#source-selector input + span {
    color: var(--text-dark) !important;
    font-weight: 700 !important;
}

#music-toggle {
    margin-top: 10px !important;
}

#generate-button {
    background: linear-gradient(135deg, var(--pink), var(--periwinkle)) !important;
    color: var(--text-dark) !important;
    border: none !important;
    border-radius: 999px !important;
    min-height: 56px !important;
    font-size: 16px !important;
    font-weight: 800 !important;
    margin-top: 14px !important;
}

#character-image {
    border-radius: 24px !important;
    overflow: hidden !important;
    border: 1px solid var(--border-soft) !important;
    background: #fffaf1 !important;
}

#status-card {
    margin: 8px 0 14px !important;
    padding: 12px 14px !important;
    border-radius: 16px !important;
    background: var(--pill-bg) !important;
    color: var(--text-dark) !important;
    font-weight: 700 !important;
}

#podcast-audio {
    border-radius: 22px !important;
    border: 1px solid var(--border-soft) !important;
    background: var(--card-white) !important;
    padding: 6px !important;
}

#result-card {
    padding: 18px !important;
    background: var(--card-white) !important;
    border: 1px solid var(--border-soft) !important;
    border-radius: 22px !important;
    color: var(--text-dark) !important;
}

@media (max-width: 768px) {
    .gradio-container {
        padding: 16px !important;
    }

    #input-panel,
    #output-panel {
        padding: 20px !important;
    }
}
"""


with gr.Blocks() as demo:
    gr.HTML(
        """
        <div id="header">
            <span class="logo-chip"></span>
            <h1>MoveFlow</h1>
            <p>Turn any study material into a 5-minute walking podcast.</p>
        </div>
        """
    )

    gr.HTML(
        """
        <div id="working-box">
            Text · PDF · DOCX · TXT · YouTube · AI learning walk · Podcast · Optional music
        </div>
        """
    )

    with gr.Row(equal_height=False):
        with gr.Column(elem_id="input-panel"):
            gr.Markdown("## Add study material")

            source_type = gr.Radio(
                choices=["Upload document", "Paste text", "YouTube link"],
                value="Upload document",
                label="Choose input type",
                elem_id="source-selector",
            )

            with gr.Group(visible=True) as upload_group:
                uploaded_file = gr.File(
                    label="Upload PDF, DOCX, or TXT",
                    file_types=[".pdf", ".docx", ".txt"],
                    type="filepath",
                    elem_id="upload-box",
                )

            with gr.Group(visible=False) as paste_group:
                pasted_text = gr.Textbox(
                    label="Paste your study material",
                    lines=10,
                    placeholder="Paste your notes, article, or study material here...",
                    elem_id="paste-box",
                )

            with gr.Group(visible=False) as youtube_group:
                youtube_url = gr.Textbox(
                    label="Paste YouTube URL",
                    placeholder="https://www.youtube.com/watch?v=...",
                    elem_id="youtube-box",
                )

            music_toggle = gr.Checkbox(
                label="🎵 Include background music",
                value=False,
                elem_id="music-toggle",
            )

            generate_button = gr.Button(
                "✨ Generate Learning Walk",
                elem_id="generate-button",
            )

        with gr.Column(elem_id="output-panel"):
            gr.Markdown("## Your learning walk")

            character_output = gr.Image(
                value=initial_character_path(),
                label=None,
                show_label=False,
                interactive=False,
                type="filepath",
                height=300,
                elem_id="character-image",
            )

            status_output = gr.Markdown(
                "Add study material to begin.",
                elem_id="status-card",
            )

            audio_output = gr.Audio(
                value=None,
                label="🎧 Listen as a podcast",
                type="filepath",
                visible=False,
                elem_id="podcast-audio",
            )

            with gr.Accordion("📄 View full text", open=False):
                result = gr.Markdown(
                    "Your generated session will appear here.",
                    elem_id="result-card",
                )

    source_type.change(
        fn=update_input_visibility,
        inputs=[source_type],
        outputs=[upload_group, paste_group, youtube_group],
        queue=False,
    )

    generation_event = generate_button.click(
        fn=loading_state,
        inputs=[],
        outputs=[character_output, status_output],
        queue=False,
    )

    generation_event.then(
        fn=create_learning_walk,
        inputs=[
            uploaded_file,
            pasted_text,
            youtube_url,
            music_toggle,
        ],
        outputs=[
            result,
            audio_output,
            character_output,
            status_output,
        ],
    )


if __name__ == "__main__":
    demo.launch(
        css=custom_css,
        max_file_size="200mb",
        share=True,
    )
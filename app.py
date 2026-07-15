import gradio as gr

from document_reader import read_uploaded_file
from generator import generate_session
from podcast import generate_podcast_audio
from background_music import get_background_music
from youtube_input import get_youtube_transcript


def create_learning_walk(uploaded_file, pasted_text, youtube_url, music_enabled):
    try:
        if pasted_text and pasted_text.strip():
            study_material = pasted_text.strip()

        elif uploaded_file:
            study_material = read_uploaded_file(uploaded_file)

        elif youtube_url and youtube_url.strip():
            transcript, error = get_youtube_transcript(youtube_url)
            if error:
                return error, None, None
            study_material = transcript

        else:
            return "⚠️ Please upload a document, paste text, or add a YouTube link first.", None, None

        if not study_material.strip():
            return (
                "⚠️ No readable text was found. "
                "The PDF may contain scanned images instead of selectable text."
            ), None, None

        result_text = generate_session(study_material)
        audio_path = generate_podcast_audio(result_text)

        music_path = None
        if music_enabled:
            music_path = get_background_music(study_material)

        return result_text, audio_path, music_path

    except Exception as error:
        return f"⚠️ Something went wrong: {error}", None, None


def toggle_music_player(is_enabled):
    return gr.update(visible=is_enabled)


custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg-cream: #f6f5f0;
    --card-bg: #fdfcfa;
    --primary: #5b4fc7;
    --accent-pink: #d1439a;
    --accent-pink-light: #fbe9ef;
    --accent-lavender-light: #eef1ff;
    --accent-green: #6fcf97;
    --accent-green-light: #e9f7ee;
    --accent-blue: #7b9ef0;
    --accent-blue-light: #eef2ff;
    --text-dark: #211f1a;
    --text-muted: #6b6a8a;
    --border-soft: #f0eee8;
}

* {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

body {
    background: var(--bg-cream);
}

.gradio-container {
    max-width: 1200px !important;
    margin: 0 auto !important;
    padding: 32px 24px !important;
}

#main-card {
    background: var(--card-bg) !important;
    border-radius: 32px !important;
    padding: 36px !important;
    box-shadow: 0 24px 70px rgba(61, 74, 143, 0.10) !important;
    border: 1px solid var(--border-soft) !important;
}

#header {
    text-align: center;
    margin-bottom: 28px;
}

#header h1 {
    font-size: 44px;
    font-weight: 800;
    margin-bottom: 6px;
    color: var(--text-dark);
    letter-spacing: -0.5px;
}

#header p {
    color: var(--text-muted);
    font-size: 17px;
    font-weight: 500;
}

#working-box {
    background: linear-gradient(90deg, var(--primary), var(--accent-pink));
    color: white;
    padding: 16px;
    border-radius: 22px;
    text-align: center;
    font-weight: 600;
    font-size: 14px;
}

#future-box {
    background: var(--border-soft);
    color: var(--text-muted);
    padding: 16px;
    border-radius: 22px;
    text-align: center;
    font-weight: 500;
    font-size: 14px;
}

#input-panel,
#output-panel {
    border: 1px solid var(--border-soft) !important;
    border-radius: 28px !important;
    padding: 22px !important;
    background: var(--card-bg) !important;
}

#upload-box {
    border: 2px dashed var(--accent-pink) !important;
    border-radius: 20px !important;
    background: var(--accent-pink-light) !important;
}

#paste-box textarea {
    min-height: 220px !important;
    border-radius: 18px !important;
}

#youtube-box input {
    border-radius: 14px !important;
}

#music-toggle {
    margin-top: 10px !important;
}

#generate-button {
    background: var(--accent-pink) !important;
    color: white !important;
    border: none !important;
    border-radius: 18px !important;
    min-height: 58px !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    margin-top: 14px !important;
}

#podcast-audio {
    border-radius: 18px !important;
    border-left: 5px solid var(--accent-blue) !important;
    background: var(--accent-blue-light) !important;
    padding: 4px !important;
}

#music-audio {
    border-radius: 18px !important;
    border-left: 5px solid var(--accent-green) !important;
    background: var(--accent-green-light) !important;
    padding: 4px !important;
}

#result-card {
    padding: 16px !important;
    background: var(--accent-lavender-light) !important;
    border-radius: 18px !important;
    color: var(--text-dark) !important;
}

.future-button {
    background: var(--border-soft) !important;
    color: var(--text-muted) !important;
    border: none !important;
    border-radius: 16px !important;
    opacity: 0.9;
}

@media (max-width: 768px) {
    .gradio-container { padding: 12px !important; }
    #main-card { padding: 18px !important; border-radius: 22px !important; }
    #header h1 { font-size: 32px; }
}
"""


with gr.Blocks() as demo:
    with gr.Column(elem_id="main-card"):

        gr.HTML(
            """
            <div id="header">
                <h1>🚶 MoveFlow</h1>
                <p>Turn study material into an active AI-powered learning walk.</p>
            </div>
            """
        )

        with gr.Row():
            gr.HTML(
                """
                <div id="working-box">
                    ✓ WORKING: Text · PDF · DOCX · TXT · YouTube · AI generation · Podcast audio · Background music
                </div>
                """
            )

            gr.HTML(
                """
                <div id="future-box">
                    FUTURE: Video transcription · Timers
                </div>
                """
            )

        with gr.Row(equal_height=False):

            with gr.Column(elem_id="input-panel"):
                gr.Markdown("## Add study material")

                with gr.Tabs():
                    with gr.Tab("📄 Upload document"):
                        uploaded_file = gr.File(
                            label="Upload PDF, DOCX, or TXT",
                            file_types=[".pdf", ".docx", ".txt"],
                            type="filepath",
                            elem_id="upload-box"
                        )

                    with gr.Tab("✍️ Paste text"):
                        pasted_text = gr.Textbox(
                            label="Study material",
                            lines=10,
                            placeholder="Paste your lesson, article, or notes here...",
                            elem_id="paste-box"
                        )

                    with gr.Tab("🎥 YouTube link"):
                        youtube_url = gr.Textbox(
                            label="YouTube URL",
                            placeholder="https://www.youtube.com/watch?v=...",
                            elem_id="youtube-box"
                        )

                music_toggle = gr.Checkbox(
                    label="🎵 Background music",
                    value=True,
                    elem_id="music-toggle"
                )

                generate_button = gr.Button(
                    "✨ Generate Learning Walk",
                    elem_id="generate-button"
                )

            with gr.Column(elem_id="output-panel"):
                gr.Markdown("## Your learning walk")

                audio_output = gr.Audio(
                    label="🎧 Listen as a podcast",
                    type="filepath",
                    elem_id="podcast-audio"
                )

                music_output = gr.Audio(
                    label="🎵 Background music (matched to topic)",
                    type="filepath",
                    elem_id="music-audio",
                    visible=True
                )

                with gr.Accordion("📄 View full text", open=False):
                    result = gr.Markdown(
                        "Your generated session will appear here.",
                        elem_id="result-card"
                    )

        gr.Markdown("## Future features — not active yet")

        with gr.Row():
            gr.Button("Video transcription", interactive=False, elem_classes=["future-button"])
            gr.Button("Walking timers", interactive=False, elem_classes=["future-button"])
            gr.Button("Mobile app", interactive=False, elem_classes=["future-button"])

    music_toggle.change(
        fn=toggle_music_player,
        inputs=[music_toggle],
        outputs=[music_output]
    )

    generate_button.click(
        fn=create_learning_walk,
        inputs=[uploaded_file, pasted_text, youtube_url, music_toggle],
        outputs=[result, audio_output, music_output]
    )


if __name__ == "__main__":
    demo.launch(css=custom_css, max_file_size="200mb", share=True)
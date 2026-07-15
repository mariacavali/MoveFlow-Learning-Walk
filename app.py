import gradio as gr

from document_reader import read_uploaded_file
from generator import generate_session


def load_document(file_path):
    """
    Read an uploaded PDF, DOCX, or TXT file
    and place its extracted text into the textbox.
    """
    if not file_path:
        return ""

    try:
        return read_uploaded_file(file_path)
    except Exception as error:
        return f"Could not read the document: {error}"


custom_css = """
body {
    background: linear-gradient(
        135deg,
        #ffd4ea 0%,
        #f7c7e8 45%,
        #f3d9ff 100%
    );
}

.gradio-container {
    max-width: 1100px !important;
    margin: 40px auto !important;
    padding: 32px !important;
    background: white !important;
    border-radius: 32px !important;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.12) !important;
}

#hero-title {
    text-align: center;
}

#hero-subtitle {
    text-align: center;
    color: #666666;
    margin-bottom: 28px;
}

#upload-box {
    border-radius: 22px !important;
    border: 2px dashed #ef83c4 !important;
    background: #fff8fc !important;
    padding: 12px !important;
}

#study-box textarea {
    border-radius: 22px !important;
    border: 2px solid #f0d7e7 !important;
    background: #fffafc !important;
    padding: 18px !important;
}

#generate-button {
    background: #ef83c4 !important;
    color: black !important;
    border: 2px solid black !important;
    border-radius: 18px !important;
    font-weight: 700 !important;
    min-height: 54px !important;
    box-shadow: 0 6px 0 black !important;
}

#generate-button:hover {
    transform: translateY(-1px);
}

#output-card {
    background: #f3f4ff !important;
    border: 2px solid black !important;
    border-radius: 24px !important;
    padding: 24px !important;
    box-shadow: 0 7px 0 black !important;
    min-height: 300px;
}

@media (max-width: 768px) {
    .gradio-container {
        margin: 0 !important;
        padding: 18px !important;
        border-radius: 0 !important;
        min-height: 100vh !important;
    }

    #hero-title h1 {
        font-size: 30px !important;
    }

    #study-box textarea {
        min-height: 240px !important;
    }

    #output-card {
        min-height: 240px !important;
    }
}
"""


with gr.Blocks(css=custom_css) as demo:
    gr.Markdown(
        "# 🧠 MoveFlow",
        elem_id="hero-title"
    )

    gr.Markdown(
        "Upload a document or paste study notes to create an active learning walk.",
        elem_id="hero-subtitle"
    )

    with gr.Row():
        with gr.Column():
            uploaded_file = gr.File(
                label="📄 Upload PDF, DOCX, or TXT",
                file_types=[".pdf", ".docx", ".txt"],
                type="filepath",
                elem_id="upload-box"
            )

            study_text = gr.Textbox(
                label="📚 Study material",
                lines=14,
                placeholder="Upload a document above or paste your study notes here...",
                elem_id="study-box"
            )

            generate_button = gr.Button(
                "Generate Learning Walk",
                elem_id="generate-button"
            )

        with gr.Column():
            output = gr.Markdown(
                "Your generated learning session will appear here.",
                elem_id="output-card"
            )

    uploaded_file.change(
        fn=load_document,
        inputs=uploaded_file,
        outputs=study_text
    )

    generate_button.click(
        fn=generate_session,
        inputs=study_text,
        outputs=output
    )


demo.launch()
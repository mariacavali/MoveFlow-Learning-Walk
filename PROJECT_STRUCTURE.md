cat > PROJECT_STRUCTURE.md << 'DOCEOF'
# MoveFlow — Project Structure

## What this app does
Turns study material (pasted text, PDF, DOCX, TXT, or a YouTube link) into an
AI-generated "learning walk": three learning sections, reflection questions,
movement activities, a recap — plus a podcast-style audio narration and
topic-matched background music.

## Files

| File | Purpose | Needs env var? |
|---|---|---|
| app.py | Gradio UI, wires everything together, launches the app | no |
| document_reader.py | Extracts text from PDF / DOCX / TXT | no |
| generator.py | Calls OpenAI to generate the learning walk text | OPENAI_API_KEY |
| podcast.py | Converts the generated text to speech (OpenAI TTS) | OPENAI_API_KEY |
| background_music.py | Searches Epidemic Sound for a matching track, downloads it | EPIDEMIC_SOUND_API_KEY |
| youtube_input.py | Pulls a transcript from a YouTube URL | no |
| .env | Holds both API keys (never commit this file) | — |

## Required .env contents
OPENAI_API_KEY=sk-...
EPIDEMIC_SOUND_API_KEY=epidemic_live_...

## How to run it
cd "/Users/mariacavali/Desktop/Iron-hack-LABS/MoveFlow-Learning-Walk /movement-learning-app"
source .venv/bin/activate
python app.py

Open the printed "Running on local URL:" address in your browser.

## Common pitfalls (learned the hard way today)
- Always paste multi-line code into VS Code, never directly into the terminal.
  Multi-line Python pasted into the terminal gets misread as shell commands.
- Use the VS Code terminal's "code filename.py" to open/create a file,
  then paste the content into that editor tab, not the terminal itself.
- After editing a file in VS Code, always scroll to the very bottom (Cmd+End)
  and confirm the last line matches before saving. Long pastes can silently
  truncate.
- This environment uses uv, not pip. Install packages with:
  uv pip install package-name
- Before running python app.py, always check for old running servers:
  lsof -i -P | grep LISTEN | grep python
  Kill any shown with kill -9 PID. Otherwise new commands just queue up
  behind the blocked terminal instead of running.
- Every restart gives a new URL. Old .gradio.live links die permanently
  once the server that created them stops. Always use the URL from the most
  recent python app.py run.
- Before running the app, always verify each changed file first:
  python -c "import ast; ast.parse(open('FILENAME.py').read()); print('OK')"

## Third-party API notes
- OpenAI: used for text generation (generator.py) and text-to-speech (podcast.py).
- Epidemic Sound: Free tier is prototyping-only (no commercial use, limited
  downloads). Fine for a demo, not for a public launch.
  Docs: https://developers.epidemicsite.com/docs/
DOCEOF
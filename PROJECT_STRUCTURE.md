# 🚶 MoveFlow – Project Structure

MoveFlow converts study material into an AI-powered walking learning experience.

---

# Current Features

## 1. Study Material Input

Users can learn from:

- ✅ PDF
- ✅ DOCX
- ✅ TXT
- ✅ Pasted text
- ✅ YouTube links (automatic transcript)

---

## 2. AI Learning Walk

The app sends the study material to GPT which generates:

- Learning blocks
- Reflection questions
- Walking prompts
- Summary

Main file:

generator.py

---

## 3. Podcast

The generated learning walk is converted into audio.

Main file:

podcast.py

Output:

output_podcast.mp3

---

## 4. Background Music

AI selects background music based on the topic.

Examples:

- Focus
- Calm
- Nature
- Ambient

Main file:

background_music.py

Output:

background_music.mp3

---

## 5. Audio Mixing

Mixes:

Podcast voice
+
Background music

into

One single audio file.

Main file:

audio_mixer.py

Output:

learning_walk_mix.mp3

Uses:

FFmpeg

---

## 6. YouTube Transcript

Extracts transcript from:

youtube.com
youtu.be
YouTube Shorts

Main file:

youtube_input.py

Library:

youtube-transcript-api

---

## 7. Document Reader

Reads uploaded files.

Supported:

- PDF
- DOCX
- TXT

Main file:

document_reader.py

---

## 8. Gradio Interface

Main UI.

Contains:

- Upload
- Paste text
- YouTube
- Background Music toggle
- Generate button
- Audio player
- Generated learning walk

Main file:

app.py

---

# Current Folder Structure

movement-learning-app/

├── app.py

├── generator.py

├── prompts.py

├── document_reader.py

├── podcast.py

├── background_music.py

├── audio_mixer.py

├── youtube_input.py

├── requirements.txt

├── README.md

├── assets/

├── output_podcast.mp3

├── background_music.mp3

└── learning_walk_mix.mp3

---

# User Flow

User
↓

Upload file
or

Paste text
or

Paste YouTube URL

↓

Read document

↓

Extract transcript (if YouTube)

↓

GPT generates Learning Walk

↓

Podcast audio

↓

Background music (optional)

↓

Audio Mixer

↓

Single final audio

↓

User listens while walking

---

# Future Features

- Video transcription
- Break timers
- Reflection reminders
- Memory mode
- Multiple podcast voices
- Music genres
- Learning goals
- Beginner / Intermediate / Expert modes
- Mobile app
- Spotify integration
- Apple Health integration

---

# Technologies

Frontend

- Gradio

Backend

- Python

AI

- OpenAI GPT

Speech

- OpenAI TTS

YouTube

- youtube-transcript-api

Audio

- FFmpeg

Version Control

- Git
- GitHub
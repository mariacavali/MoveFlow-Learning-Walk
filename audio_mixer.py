import subprocess
from pathlib import Path

import imageio_ffmpeg


def mix_voice_and_music(
    voice_path,
    music_path,
    output_path="moveflow_podcast.mp3",
    music_volume=0.18,
):
    voice_file = Path(voice_path).expanduser().resolve()
    music_file = Path(music_path).expanduser().resolve()
    output_file = Path(output_path).expanduser().resolve()

    if not voice_file.is_file():
        raise FileNotFoundError(f"Voice file not found: {voice_file}")

    if not music_file.is_file():
        raise FileNotFoundError(f"Music file not found: {music_file}")

    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

    command = [
        ffmpeg_path,
        "-y",
        "-i",
        str(voice_file),
        "-stream_loop",
        "-1",
        "-i",
        str(music_file),
        "-filter_complex",
        (
            f"[1:a]volume={music_volume}[music];"
            "[0:a][music]amix=inputs=2:duration=first:"
            "dropout_transition=2[audio]"
        ),
        "-map",
        "[audio]",
        "-c:a",
        "libmp3lame",
        "-q:a",
        "4",
        str(output_file),
    ]

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )

        if not output_file.is_file() or output_file.stat().st_size == 0:
            raise RuntimeError("The mixed audio file was not created.")

        return str(output_file)

    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Audio mixing failed: {error.stderr}"
        ) from error

<p align="center">
    <img width="256" height="256" alt="logo" src="https://github.com/user-attachments/assets/6d45754b-33d6-49d8-88a3-a454dff9a13e" />
</p>

<h1 align="center">Vocalis</h1>

<p align="center">
  Free desktop app that turns your videos into subtitles.
</p>

Free desktop app that turns your videos into **subtitles**, built for Shorts, Reels and TikTok. It transcribes speech with Whisper, lets you fix the text on a timeline, and exports an SRT file or the video with the subtitles burned in.

## Features

- Transcription with **faster-whisper**, **openai-whisper** or **WhisperX** (more precise word timings)
- Editor with timeline, live preview, and find & replace
- Subtitles split by sentence, by words, or by number of characters
- Styles with fonts, outline, shadow, glow and animations (including **Wavy**)
- Export to **SRT**, **ASS**, or video with burned-in subtitles (CPU or NVIDIA GPU)
- Subtitle translation (Argos Translate) and voice isolation (Demucs)
- Italian and English interface, light and dark theme

## Installation

You need [Python](https://www.python.org/downloads/) 3.10 or newer and [FFmpeg](https://ffmpeg.org/download.html).

```bash
git clone https://github.com/KestralCC/Vocalis.git
cd Vocalis
pip install -r requirements.txt
python vocalis.py
```

Installing FFmpeg:

| System | Command |
|---|---|
| Windows | `winget install ffmpeg` |
| macOS | `brew install ffmpeg` |
| Linux (Debian/Ubuntu) | `sudo apt install ffmpeg` |

Transcription models and optional components (WhisperX, Demucs, Argos) can be installed from inside the app, under **Settings → Components and models**.

## Status

Vocalis is developed and tested on **Windows**. It is written in Python and Qt, so it should also run on macOS and Linux, but that has not been verified yet. If you try it, please open an issue and tell me what breaks.

## Reporting a problem

Open an issue with your operating system, your Python version, and what you did before the error.

## Third-party licenses

Vocalis is released under the MIT license (see `LICENSE`). It relies on software and models by other authors, each with its own license:

- PySide6 (Qt), faster-whisper, Whisper, WhisperX, Demucs and Argos Translate
- FFmpeg, which is **not included** and must be installed separately
- Some models WhisperX uses to align words in certain languages have a non-commercial license: check the model's license before using it in paid work

## Support the project

Vocalis is and will stay free. If you find it useful, you can leave an optional donation 
https://ko-fi.com/kestralcc

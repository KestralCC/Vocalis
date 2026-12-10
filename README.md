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
- **Custom style editor** with keyframes, shapes and karaoke highlighting
- Export to **SRT**, **ASS**, or video with burned-in subtitles (CPU or NVIDIA GPU)
- Subtitle translation (Argos Translate) and voice isolation (Demucs)
- Guided setup on first launch
- Interface in 9 languages, light and dark theme

## Custom styles

Open the **Custom** tab and press **+** to build your own style, with a live preview on a sample text:

- Font, size, colors, outline and shadow
- Glow, background and karaoke
- Shapes behind the text (highlighter, underline, box, side bar), which can follow the spoken word
- Premiere Pro-style keyframes for scale, opacity and rotation, plus a starting position for the entrance

| Shortcut | Action |
|---|---|
| Space | Play / pause |
| ← → (with Shift) | Move by 1% (5%) |
| Home / End | Go to start / end |
| Delete | Delete the keyframe |
| Ctrl+C / Ctrl+V | Copy / paste the value |
| Ctrl+Z / Ctrl+Shift+Z | Undo / redo |
| Ctrl+wheel, + / - | Zoom the keyframe timeline |

## Interface languages

Italiano, English, Español, Français, Deutsch, Português, Русский, 中文, 日本語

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

Transcription models and optional components (WhisperX, Demucs, Argos) can be installed during the first-launch setup or later from **Settings → Components and models**.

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

Vocalis is and will stay free. If you find it useful, you can leave an optional donation:
https://ko-fi.com/kestralcc

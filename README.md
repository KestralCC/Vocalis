# Vocalis

<p align="center">
  <img src="https://github.com/user-attachments/assets/6d45754b-33d6-49d8-88a3-a454dff9a13e" alt="Vocalis Logo" width="160">
</p>

<h3 align="center">Subtitles for Shorts, Reels and TikTok, made on your own PC.</h3>

<p align="center">
  A free desktop app that turns your videos into subtitles: it transcribes the speech with Whisper, lets you fix the text on a timeline, and exports an SRT file or the video with the subtitles burned in.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Transcription-Whisper-412991" alt="Whisper">
  <img src="https://img.shields.io/badge/License-MIT-blue" alt="MIT License">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen" alt="Status">
</p>

---

## Overview

**Vocalis** is a desktop app built with Python and Qt, designed to make subtitles for short vertical videos quick to create and good-looking.

You load a video, Vocalis transcribes it, and you correct the text on a timeline with a live preview. Then you choose a style, or build your own, and export the result.

Transcription, translation and voice isolation run on your computer. Your videos are not uploaded anywhere.

## Features

- **Multiple transcription engines** – faster-whisper, openai-whisper or WhisperX (more precise word timings), in about 100 languages.
- **Editor with timeline** – Live preview, find & replace, and a glossary for names and terms that Whisper often gets wrong.
- **Flexible splitting** – Split subtitles by sentence, by words, or by number of characters.
- **Subtitle styles** – Fonts, outline, shadow, glow and animations, including **Wavy**.
- **Custom style editor** – Premiere Pro-style keyframes, shapes and karaoke highlighting.
- **Silence detection** – Find the silent parts of a video.
- **Flexible export** – SRT, ASS, or video with burned-in subtitles, using CPU or NVIDIA GPU.
- **Translation and voice isolation** – Argos Translate for subtitles, Demucs for the voice.
- **Guided setup** – Install models and components on first launch.
- **Multilingual interface** – 9 languages, with light and dark theme.

## Custom styles

Open the **Custom** tab and press **+** to build your own style, with a live preview on a sample text:

- Font, size, colors, outline and shadow
- Glow, background and karaoke
- Shapes behind the text (highlighter, underline, box, side bar), which can follow the spoken word
- Keyframes for scale, opacity and rotation, plus a starting position for the entrance

### Keyframe editor shortcuts

| Shortcut | Action |
|---|---|
| Space | Play / pause |
| ← → (with Shift) | Move by 1% (5%) |
| Home / End | Go to start / end |
| Delete | Delete the keyframe |
| Ctrl+C / Ctrl+V | Copy / paste the value |
| Ctrl+Z / Ctrl+Shift+Z | Undo / redo |
| Ctrl+wheel, + / - | Zoom the keyframe timeline |

## Components and models

| Component | Purpose |
|---|---|
| faster-whisper | Fast transcription, the default engine |
| openai-whisper | Original Whisper transcription |
| WhisperX | More precise word timings |
| Argos Translate | Subtitle translation |
| Demucs | Voice isolation |

Models and optional components can be installed during the first-launch setup, or later from **Settings → Components and models**.

Models are downloaded the first time you use them, so you need an internet connection at that point. Their size ranges roughly from 75 MB to 3 GB depending on the model.

### Privacy

- No account needed.
- No cloud service: transcription, translation and voice isolation run locally.
- Internet is only used to download models and components.

## Requirements

Vocalis is designed for:

- Windows 10
- Windows 11

An NVIDIA GPU is optional: it makes transcription and video export faster, but everything also works on the CPU.

For running from source:

- Python 3.10 or newer
- [FFmpeg](https://ffmpeg.org/download.html)

## Installation

### Windows Installer

Download the latest Vocalis installer from the [GitHub Releases](../../releases) page.

1. Download the latest installer.
2. Run the `.exe` installer.
3. Follow the installation instructions.
4. Launch Vocalis and follow the guided setup.

### Running from Source

Clone the repository:

```bash
git clone https://github.com/KestralCC/Vocalis.git
cd Vocalis
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\activate
```

On macOS / Linux: `source .venv/bin/activate`

Install FFmpeg:

| System | Command |
|---|---|
| Windows | `winget install ffmpeg` |
| macOS | `brew install ffmpeg` |
| Linux (Debian/Ubuntu) | `sudo apt install ffmpeg` |

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python vocalis.py
```

## Status

Vocalis is developed and tested on **Windows**. It is written in Python and Qt, so it should also run on macOS and Linux, but that has not been verified yet. If you try it, please open an issue and tell me what breaks.

## Interface look

<p align="center">
  <img src="https://github.com/user-attachments/assets/85531f9d-eb61-42eb-a252-a521d24b5270" width="32%" alt="Vocalis Editor">
  <img src="https://github.com/user-attachments/assets/1ae468b8-b45c-4b4d-935c-975a89596a48" width="32%" alt="Vocalis Styles">
  <img src="https://github.com/user-attachments/assets/ff038ab7-4db0-4b2b-a0d3-223e93c19725" width="32%" alt="Vocalis Custom Style Editor">
</p>
<p align="center">
  <sub>Editor · Styles · Custom Style Editor</sub>
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/e9e57e9b-4dfb-459f-90d6-fa39d3393c14" width="32%" alt="Vocalis Export">
  <img src="https://github.com/user-attachments/assets/7787f1ea-c3b0-46c9-897d-a93a0f33d66b" width="32%" alt="Vocalis First Launch Setup">
  <img src="https://github.com/user-attachments/assets/bbd55cd2-d772-4f92-baf4-e799a07ab9bb" width="32%" alt="Vocalis Settings">
</p>
<p align="center">
  <sub>Export · First Launch Setup · Components and Models</sub>
</p>

## Contributing

Vocalis is an independent project developed as a personal software project.

Suggestions, bug reports, and improvements are welcome.

If you encounter an issue, open a GitHub Issue with your operating system, your Python version, and what you did before the error. A screenshot or the error message helps a lot.

## Support the Project

Vocalis is and will stay free. If you find it useful and would like to support its development, you can contribute through Ko-fi.

<p align="center">
  <a href="https://ko-fi.com/kestralcc">
    <img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Support me on Ko-fi">
  </a>
</p>

Every contribution is appreciated and helps support the continued development of the project.

## License

Vocalis is released under the MIT license, see the [LICENSE](LICENSE) file.

It relies on software and models by other authors, each with its own license:

- PySide6 (Qt, LGPL), faster-whisper, Whisper, WhisperX, Demucs and Argos Translate
- FFmpeg, which is **not included** and must be installed separately
- Some models WhisperX uses to align words in certain languages have a non-commercial license: check the model's license before using it in paid work

---

<p align="center">
  Made by KestralCC.
  <br>
  <strong>Vocalis</strong>
</p>

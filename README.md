
# My AI Video Editor — Starter MVP

A free-first starter project using Google Colab, GitHub, Gradio and FFmpeg.

## What this first version does
- Accepts multiple video clips.
- Uses the uploaded order to join them.
- Center-crops each clip to vertical 9:16.
- Optionally adds a music track and adjusts its volume.
- Exports MP4 at 720x1280 or 1080x1920, at selectable FPS.

## What it does NOT do yet
This is an automatic editing pipeline, not an intelligent AI editor yet. It does not currently detect highlights, understand scenes, sync cuts to beats, generate subtitles, or create advanced transitions. Those are planned stages.

## Run in Google Colab
1. Upload this repository to your GitHub account.
2. Open a new Google Colab notebook.
3. Run:

```python
!git clone https://github.com/YOUR-USERNAME/ai-video-editor.git
%cd ai-video-editor
!apt-get -qq update
!apt-get -qq install -y ffmpeg
!pip -q install -r requirements.txt
!python app.py
```

4. Open the public Gradio link printed by Colab.
5. Upload your clips and optional music, choose settings, and click Create video.

## Important
- Colab free GPU/runtime availability and session duration are limited. This MVP uses FFmpeg and can run on CPU; GPU is not required.
- Do not upload copyrighted music unless you have permission to use it.
- Keep private footage private: a Gradio share link can be accessible to people who have it. Do not use it for sensitive videos.

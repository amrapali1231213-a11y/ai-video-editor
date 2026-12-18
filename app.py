
import os, subprocess, tempfile, shutil
from pathlib import Path
import gradio as gr

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode:
        raise RuntimeError(p.stdout[-5000:])
    return p.stdout

def edit_video(clips, music, clip_seconds, music_volume, resolution, fps, output_name):
    if not clips:
        raise gr.Error("Pehle kam se kam ek video clip upload karein.")
    work = tempfile.mkdtemp(prefix="ai_editor_")
    try:
        normalized = []
        for i, item in enumerate(clips):
            src = item if isinstance(item, str) else item.name
            out = os.path.join(work, f"clip_{i:03d}.mp4")
            # Portrait 9:16 output. Each source is center-cropped to fill.
            vf = (
                f"scale={resolution}:-2:force_original_aspect_ratio=increase,"
                f"crop={resolution}:{int(int(resolution)*16/9)},"
                f"fps={int(fps)},format=yuv420p"
            )
            # Keep full clip when clip_seconds is 0; otherwise take first N seconds.
            cmd = ["ffmpeg","-y","-i",src,"-an","-vf",vf,"-c:v","libx264",
                   "-preset","veryfast","-crf","21","-pix_fmt","yuv420p"]
            if clip_seconds and clip_seconds > 0:
                cmd += ["-t", str(float(clip_seconds))]
            cmd += [out]
            run(cmd)
            normalized.append(out)

        listfile = os.path.join(work, "clips.txt")
        with open(listfile, "w", encoding="utf-8") as f:
            for path in normalized:
                f.write("file '" + path.replace("'", "'\\''") + "'\n")
        joined = os.path.join(work, "joined.mp4")
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",listfile,"-c","copy",joined])

        final = os.path.join(work, (output_name or "edited_video").strip() or "edited_video")
        if not final.lower().endswith(".mp4"):
            final += ".mp4"

        if music:
            music_path = music if isinstance(music, str) else music.name
            run(["ffmpeg","-y","-i",joined,"-stream_loop","-1","-i",music_path,
                 "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac",
                 "-b:a","192k","-filter:a",f"volume={float(music_volume)}",
                 "-shortest","-movflags","+faststart",final])
        else:
            shutil.copy2(joined, final)
        return final
    except Exception as e:
        raise gr.Error(f"Editing mein error aaya: {e}")
    finally:
        # Keep final output outside the temporary folder before cleanup.
        pass

with gr.Blocks(title="My AI Video Editor") as demo:
    gr.Markdown("# 🎬 My AI Video Editor\nUpload multiple clips, arrange them in the order shown, add music and export a **9:16 vertical MP4**. This is the first working MVP; intelligent scene selection and beat-sync will be added in later stages.")
    clips = gr.File(label="Video clips (multiple files)", file_count="multiple",
                    file_types=[".mp4",".mov",".mkv",".webm"])
    music = gr.File(label="Background music (optional)", file_types=[".mp3",".wav",".m4a",".aac"])
    with gr.Row():
        clip_seconds = gr.Number(label="Max seconds per clip (0 = full clip)", value=0, minimum=0)
        music_volume = gr.Slider(label="Music volume", minimum=0, maximum=2, value=0.8, step=0.05)
    with gr.Row():
        resolution = gr.Dropdown(["720","1080"], value="720", label="Vertical video width (720x1280 or 1080x1920)")
        fps = gr.Dropdown([24,25,30,60], value=30, label="FPS")
    output_name = gr.Textbox(label="Output filename", value="my_edited_video.mp4")
    go = gr.Button("⚡ Create video", variant="primary")
    result = gr.Video(label="Your edited video")
    go.click(edit_video, inputs=[clips,music,clip_seconds,music_volume,resolution,fps,output_name],
             outputs=result)

if __name__ == "__main__":
    demo.launch(share=True)

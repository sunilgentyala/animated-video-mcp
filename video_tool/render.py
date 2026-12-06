import hashlib
import json
import math
import os
import shutil
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from .core import validate, frame_plan

FPS = 12
WIDTH, HEIGHT = 640, 360

def command(args, timeout=180):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    if result.returncode:
        raise RuntimeError("Media command failed: " + result.stderr.decode(errors="replace")[-1500:])
    return result

def metadata(path):
    return json.loads(command(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(path)]).stdout)

def digest_file(path):
    digest = hashlib.sha256()
    with open(path,"rb") as file:
        for block in iter(lambda:file.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()

def verify(path, target):
    path = Path(path)
    if path.stat().st_size > 1024**3:
        raise ValueError("Output exceeds 1 GiB")
    meta = metadata(path)
    duration = float(meta["format"]["duration"])
    kinds = {s["codec_type"] for s in meta["streams"]}
    if not math.isfinite(duration) or not 180 <= duration <= 240 or abs(duration-target)>0.2 or not {"audio","video"} <= kinds:
        raise ValueError("Output failed duration or stream validation")
    result = command(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(path),
                      "-map","0:v:0","-map","0:a:0","-f","null","-"], timeout=300)
    if result.stderr.strip():
        raise ValueError("Output decoding reported errors")
    return {"duration_seconds":duration,"bytes":path.stat().st_size,
            "sha256":digest_file(path),"full_decode_passed":True,
            "human_review":"not_performed","animation_quality_verified":False}

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
)

def font(size):
    configured = os.getenv("VIDEO_FONT")
    candidates = (configured,) if configured else FONT_CANDIDATES
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate,size)
    raise ValueError("Install DejaVu Sans or configure VIDEO_FONT")

def render(spec, directory):
    spec = validate(spec)
    directory = Path(directory).resolve()
    directory.mkdir(parents=True,exist_ok=True)
    work = directory / "work"
    if work.exists():
        raise ValueError("Working directory already exists")
    work.mkdir()
    counts = frame_plan(spec,FPS)
    clips = []
    for index,(scene,frames) in enumerate(zip(spec["scenes"], counts)):
        seconds = frames/FPS
        scene_dir = work / f"scene-{index:02d}"
        scene_dir.mkdir()
        (scene_dir/"speech.txt").write_text(scene["narration"], encoding="utf8")
        result = subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",
                 "flite=textfile=speech.txt:voice=slt","-ar","24000","-y","speech.wav"],
                 cwd=scene_dir,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
        if result.returncode:
            raise RuntimeError("Local speech synthesis failed; install FFmpeg with flite support")
        speech_seconds = float(metadata(scene_dir/"speech.wav")["format"]["duration"])
        if speech_seconds > seconds-0.25:
            raise ValueError(f"Scene {index+1} narration is too long; shorten it before rendering")
        bg = Image.new("RGB",(WIDTH,HEIGHT),"#101a30")
        draw=ImageDraw.Draw(bg)
        draw.rectangle((0,0,WIDTH,5),fill="#4de0ce")
        draw.text((28,22),f"{index+1:02d} / {len(counts):02d}",font=font(15),fill="#4de0ce")
        draw.text((28,59),scene["title"],font=font(23),fill="white")
        y=250
        for line in textwrap.wrap(scene["narration"],75):
            draw.text((28,y),line,font=font(14),fill="#d6deef");y+=19
        bg.save(scene_dir/"background.png")
        args=["ffmpeg","-v","error","-filter_complex_threads","1",
              "-loop","1","-framerate",str(FPS),"-i",str(scene_dir/"background.png")]
        for i,label in enumerate(scene["tokens"]):
            tile=Image.new("RGBA",(160,60),(0,0,0,0));td=ImageDraw.Draw(tile)
            td.rounded_rectangle((0,0,159,59),radius=12,fill=["#245d78","#536138","#694b79"][i])
            box=td.textbbox((0,0),label,font=font(18))
            td.text(((160-(box[2]-box[0]))/2,17),label,font=font(18),fill="white")
            tile.save(scene_dir/f"tile{i}.png")
            args += ["-loop","1","-framerate",str(FPS),"-i",str(scene_dir/f"tile{i}.png")]
        audio_index=1+len(scene["tokens"])
        args += ["-i",str(scene_dir/"speech.wav")]
        chain=[];last="0:v"
        for i in range(len(scene["tokens"])):
            name=f"v{i}"
            x=f"-180+({220+i*195})*min(t/1.5,1)"
            y=f"150+10*sin(2*t+{i})"
            chain.append(f"[{last}][{i+1}:v]overlay=x='{x}':y='{y}':eval=frame[{name}]")
            last=name
        clip=scene_dir/"clip.mp4"
        args += ["-filter_complex",";".join(chain),"-map",f"[{last}]","-map",f"{audio_index}:a",
                 "-af","apad","-t",str(seconds),"-r",str(FPS),"-c:v","libx264",
                 "-threads","1","-preset","ultrafast","-crf","24","-pix_fmt","yuv420p",
                 "-c:a","aac","-ar","24000","-b:a","64k","-y",str(clip)]
        command(args)
        clips.append(clip)
    concat=work/"concat.txt"
    concat.write_text("".join(f"file 'scene-{i:02d}/clip.mp4'\n" for i in range(len(clips))))
    partial=directory/"final.partial.mp4"
    command(["ffmpeg","-v","error","-f","concat","-safe","1","-i",str(concat),
             "-map","0:v:0","-map","0:a:0","-c","copy","-movflags","+faststart","-y",str(partial)])
    report=verify(partial,spec["target_seconds"])
    os.replace(partial,directory/"final.mp4")
    (directory/"report.json").write_text(json.dumps(report,indent=2))
    shutil.rmtree(work)
    return report

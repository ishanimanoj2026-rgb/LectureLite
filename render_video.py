"""Render the original narrated slides to MP4. Requires Pillow and FFmpeg."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont
from lessons import LESSONS

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
W, H = 960, 540

def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)

def wrap(draw, text, face, width):
    lines, line = [], ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if line and draw.textlength(candidate, font=face) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + [line]

def slide_image(lesson, index):
    image = Image.new("RGB", (W, H), "#242047")
    d = ImageDraw.Draw(image)
    accent = lesson["color"]
    for x in range(0, W, 28):
        d.line((x, 0, x, H), fill="#302b54")
    for y in range(0, H, 28):
        d.line((0, y, W, y), fill="#302b54")
    d.rounded_rectangle((32, 28, 928, 512), radius=24, fill="#2d2852", outline="#49416b", width=2)
    d.rounded_rectangle((58, 52, 108, 102), radius=14, fill=accent)
    d.text((83, 76), lesson["id"], font=font(22, True), fill="#242047", anchor="mm")
    d.text((124, 66), "LECTURELITE  /  COMPUTER SCIENCE", font=font(15, True), fill=accent)
    d.text((66, 125), lesson["title"], font=font(20), fill="#cbc4ef")
    title, body = lesson["slides"][index]
    title_face = font(38, True)
    for n, line in enumerate(wrap(d, title, title_face, 820)):
        d.text((64, 155 + n*45), line, font=title_face, fill="#ffffff")
    face = font(25)
    lines = wrap(d, body, face, 820)
    y = 218
    for line in lines:
        d.text((66, y), line, font=face, fill="#e0dcf4")
        y += 34
    concepts = {
        "01": ["Input", "Procedure", "Output"],
        "02": ["Values", "Container", "Lookup"],
        "03": ["Arguments", "Function", "Result"],
        "04": ["Rows", "Tables", "Relations"],
        "05": ["Request", "Connection", "Response"],
        "06": ["Input", "Test", "Expected result"]
    }[lesson["id"]]
    for n, label in enumerate(concepts):
        x = 66 + 285*n
        d.rounded_rectangle((x, 360, x+250, 426), radius=13, fill="#38315f", outline="#625889")
        d.text((x+125, 393), label, font=font(21, True), fill=accent, anchor="mm")
        if n < 2:
            d.line((x+256, 393, x+278, 393), fill=accent, width=2)
            d.line((x+273, 388, x+278, 393, x+273, 398), fill=accent, width=2)
    d.line((66, 466, 894, 466), fill="#514974", width=2)
    d.text((66, 477), f'LESSON {lesson["id"]}   /   SECTION {index+1:02d}', font=font(14, True), fill=accent)
    d.text((894, 487), f'{index+1:02d} / {len(lesson["slides"]):02d}', font=font(14), fill="#d4ceef", anchor="rm")
    return image

def render(encoder):
    timings = json.loads((ASSETS / "timings.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        for lesson in LESSONS:
            key = lesson["id"]
            info = timings[key]
            entries = []
            for i, start in enumerate(info["starts"]):
                file = folder / f"{key}_{i}.png"
                slide_image(lesson, i).save(file)
                end = info["starts"][i+1] if i+1 < len(info["starts"]) else info["seconds"]
                entries.extend([f"file '{file.as_posix()}'", f"duration {end-start:.3f}"])
            entries.append(f"file '{file.as_posix()}'")
            listing = folder / "slides.txt"
            listing.write_text("\n".join(entries) + "\n", encoding="utf-8")
            for quality, scale in [("540p", "960:540")] + ([("360p", "640:360")] if key == "01" else []):
                dest = ASSETS / f"{key}_{quality}.mp4"
                subprocess.run([str(encoder), "-hide_banner", "-loglevel", "error", "-y",
                                "-f", "concat", "-safe", "0", "-i", str(listing),
                                "-i", str(ASSETS / f"{key}.wav"),
                                "-vf", f"fps=2,scale={scale},format=yuv420p",
                                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
                                "-c:a", "aac", "-b:a", "64k", "-shortest",
                                "-movflags", "+faststart", str(dest)], check=True)
                print(dest.name, round(dest.stat().st_size/1e6, 1), "MB", flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ffmpeg", required=True, help="Path to the FFmpeg executable")
    render(parser.parse_args().ffmpeg)

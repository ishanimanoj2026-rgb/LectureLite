"""Create pitch-preserving playback-speed variants of the demo videos."""
import argparse
from pathlib import Path
import subprocess

ASSETS = Path(__file__).resolve().parent / "assets"

def main(encoder):
    for source in sorted(ASSETS.glob("*_?*p.mp4")):
        if "_speed" in source.stem:
            continue
        for speed in (0.5, 1.5, 2.0):
            destination = source.with_name(f"{source.stem}_speed{speed:g}.mp4")
            subprocess.run([
                str(encoder), "-hide_banner", "-loglevel", "error", "-y",
                "-itsscale", str(1 / speed), "-i", str(source),
                "-i", str(source), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-af", f"atempo={speed}", "-c:a", "aac",
                "-b:a", "64k", "-shortest", "-movflags", "+faststart",
                str(destination)
            ], check=True)
            print(destination.name, flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ffmpeg", required=True)
    main(parser.parse_args().ffmpeg)

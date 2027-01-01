"""Regenerate the original narration on Windows using the installed speech voice."""
import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile
import wave
from lessons import LESSONS

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

SPEAK = r"""
Add-Type -AssemblyName System.Speech
$ErrorActionPreference = 'Stop'
$voice = [System.Speech.Synthesis.SpeechSynthesizer]::new()
$voice.Rate = -1
$items = Get-Content -Raw -Encoding UTF8 $env:LECTURE_INPUT | ConvertFrom-Json
foreach ($item in $items) {
    $file = Join-Path $env:LECTURE_TEMP ($item.index.ToString() + '.wav')
    $voice.SetOutputToWaveFile($file)
    $voice.Speak([string]$item.text)
    $voice.SetOutputToNull()
}
$voice.Dispose()
"""

def main():
    manifest = {}
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        for lesson in LESSONS:
            items = [{"index": i, "text": title + ". " + body}
                     for i, (title, body) in enumerate(lesson["slides"])]
            source = folder / "input.json"
            source.write_text(json.dumps(items), encoding="utf-8")
            env = dict(os.environ, LECTURE_INPUT=str(source), LECTURE_TEMP=str(folder))
            subprocess.run([shutil.which("pwsh") or "powershell", "-NoProfile", "-Command", SPEAK],
                           check=True, env=env)
            starts = []
            elapsed = 0.0
            with wave.open(str(ASSETS / (lesson["id"] + ".wav")), "wb") as out:
                for item in items:
                    with wave.open(str(folder / (str(item["index"]) + ".wav")), "rb") as src:
                        if item["index"] == 0:
                            out.setparams(src.getparams())
                        starts.append(round(elapsed, 2))
                        frames = src.readframes(src.getnframes())
                        out.writeframesraw(frames)
                        elapsed += src.getnframes() / src.getframerate()
                        # Four guided eight-minute practice intervals.
                        pause = 480 if lesson["id"] == "01" and 7 <= item["index"] <= 10 else 1
                        frame_bytes = src.getnchannels() * src.getsampwidth()
                        silence = bytes(src.getframerate() * frame_bytes)
                        for _ in range(pause):
                            out.writeframesraw(silence)
                        elapsed += pause
            manifest[lesson["id"]] = {"seconds": round(elapsed, 2), "starts": starts}
            print(lesson["title"], round(elapsed / 60, 1), "minutes", flush=True)
    (ASSETS / "timings.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()

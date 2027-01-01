# LectureLite

A Python-first Streamlit learning studio for the VIT club application. The app includes six original narrated slide videos, a local offline library, playback speed variants, progress tracking and a data-budget planner.

## Run

Install Python 3.10 or newer. From PowerShell in this folder, run

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Open the local address printed in the terminal. On Windows you can also run `./run.ps1` after installing the dependencies. No JavaScript development is needed.

## Demo walkthrough

1. Open Studio and choose **Thinking in Algorithms**. The original guided lesson lasts about 35 minutes, including four eight-minute practice intervals.
2. Switch between 360p and 540p and try the 0.5×, 1×, 1.5× and 2× playback variants. Audio-only listening is also available.
3. Set a resume position or jump to a study section. Save the position and mark a lesson complete.
4. Open Offline, start a local copy, and try pause, resume or the simulated connection setting.
5. Open Data planner. The default two-hour scenario compares quality estimates against a 1.5 GB daily allowance. Adjust the reserve and choose any quality. The student makes the final choice.
6. Record usage from a lesson and view the history in Data planner.

## Project files

- `app.py` contains the Streamlit interface and local state handling.
- `lessons.py` contains the original lesson scripts.
- `assets/` contains the rendered MP4 videos, original narration WAV files and timing metadata.
- `generate_audio.py` regenerates narration using an installed Windows speech voice and PowerShell.
- `render_video.py` and `render_speeds.py` regenerate video assets with an FFmpeg executable. These are optional authoring tools. The app runs from the included media without FFmpeg.
- `.local/` is created on first launch for progress, usage history and offline copies.

## Scope and limitations

This is a local demonstration. The included lectures are original computer science teaching material with synthetic narration. Video is slide-based at a low frame rate, so its actual size is much smaller than a typical camera lecture. The planner uses illustrative video bitrates for its estimates.

The Streamlit player uses browser media controls. Position saving and mobile usage logging are manual. Background playback and lock-screen behavior depend on the browser and operating system. Calls and headphone changes are handled by the platform where supported. Offline copies reside on the computer running Streamlit, and the app must be running to browse them. Connection type is a manual simulation. The prototype does not provide paid-user access enforcement, expiring stream URLs, protected downloads or recording prevention. It is not ready for distributing paid lectures.

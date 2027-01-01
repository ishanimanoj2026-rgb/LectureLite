"""LectureLite — a local, Python-first learning workspace."""
import json
import os
from pathlib import Path
import shutil
import struct
from datetime import date
import wave

import streamlit as st
from lessons import LESSONS

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
DATA = Path(os.environ.get("LECTURELITE_DATA", str(ROOT / ".local")))
DATA.mkdir(exist_ok=True)
OFFLINE = DATA / "offline"
OFFLINE.mkdir(exist_ok=True)
STATE_FILE = DATA / "progress.json"
TIMINGS = json.loads((ASSETS / "timings.json").read_text(encoding="utf-8"))
BY_ID = {lesson["id"]: lesson for lesson in LESSONS}

st.set_page_config(page_title="LectureLite | Learning studio", page_icon="◈",
                   layout="wide", initial_sidebar_state="expanded")

def load_state():
    defaults = {"positions": {}, "completed": [], "copies": {}, "jobs": {},
                "budget": 1.5, "used": 0.0, "quality": "Balanced",
                "wifi_only": True, "network": "Wi-Fi", "logs": [],
                "usage": [], "usage_date": date.today().isoformat()}
    if STATE_FILE.exists():
        try:
            defaults.update(json.loads(STATE_FILE.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            pass
    if defaults["usage_date"] != date.today().isoformat():
        defaults["used"] = 0.0
        defaults["usage_date"] = date.today().isoformat()
    return defaults

def save():
    temp = STATE_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(st.session_state.store, indent=2), encoding="utf-8")
    temp.replace(STATE_FILE)

if "store" not in st.session_state:
    st.session_state.store = load_state()
if "page" not in st.session_state:
    st.session_state.page = "Studio"
if "selected" not in st.session_state:
    st.session_state.selected = "01"
store = st.session_state.store

def duration(key):
    return TIMINGS[key]["seconds"]

def clock(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"

def open_lecture(key):
    st.session_state.selected = key
    st.session_state.lesson_picker = key
    st.session_state.page = "Player"

def navigate(page):
    st.session_state.page = page

def resume_section(key, index):
    position = int(TIMINGS[key]["starts"][index])
    store["positions"][key] = position
    st.session_state["position_" + key] = position
    save()

CSS = """
<style>
html, body, [class*="css"] {font-family: 'Manrope', 'Segoe UI', sans-serif;}
.stApp {background:#f6f5f1;color:#22243b}
[data-testid="stHeader"] {background:rgba(246,245,241,.94)}
[data-testid="stSidebar"] {background:#eeede8;border-right:1px solid #deddd6}
[data-testid="stSidebar"] > div:first-child {padding-top:1.5rem}
.block-container {max-width:1450px;padding-top:2.5rem;padding-bottom:3rem}
.brand {display:flex;align-items:center;gap:12px;margin:0 0 30px}
.brandmark {width:42px;height:42px;display:grid;place-items:center;background:#5545d9;color:white;border-radius:14px;font-size:25px;font-weight:800}
.brandname {font-size:23px;font-weight:800;letter-spacing:-1.4px;color:#22243b}
.micro {font-size:10px;font-weight:800;letter-spacing:2px;text-transform:uppercase;color:#696782}
.sidefoot {margin-top:28px;padding:17px;border:1px solid #d7d5ce;border-radius:16px;color:#54546b;font-size:13px}
.topline {display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}
.pill {display:inline-block;border-radius:999px;padding:6px 11px;font-size:11px;font-weight:700;letter-spacing:.4px;background:#e7e3ff;color:#4937bd}
.hero {position:relative;overflow:hidden;background:#242047;color:#fff;border-radius:24px;min-height:265px;padding:30px 34px;display:flex;align-items:center}
.hero-copy {position:relative;z-index:2;max-width:59%}
.hero .eyebrow {color:#c2b9ff;font-size:11px;letter-spacing:2px;font-weight:800}
.hero h1 {font-size:clamp(30px,3.5vw,54px);line-height:1.08;letter-spacing:-2.8px;margin:12px 0;color:#fff;font-weight:800}
.hero p {color:#d2cfea;font-size:15px;line-height:1.55;margin:0 0 17px}
.hero-tag {display:inline-block;background:#ffffff1c;border:1px solid #ffffff30;color:#eeeaff;padding:6px 11px;border-radius:20px;font-size:11px;font-weight:700}
.hero-art {position:absolute;right:0;top:0;width:43%;height:100%;opacity:.98}
.section-title {font-size:25px;font-weight:800;letter-spacing:-1.2px;color:#25243b;margin:27px 0 4px}
.sub {font-size:14px;color:#69697c;margin-bottom:16px}
.metric {background:#fff;border:1px solid #e0dfd8;border-radius:17px;padding:17px 18px;min-height:95px}
.metric .label {font-size:11px;color:#66667c;font-weight:700;letter-spacing:.9px;text-transform:uppercase}
.metric .value {font-size:27px;letter-spacing:-1.3px;font-weight:800;color:#282641;margin-top:3px}
.metric .hint {font-size:11px;color:#727186}
.tile {border:1px solid #dfddd6;background:white;border-radius:18px;overflow:hidden;min-height:193px}
.tile-art {height:92px;position:relative;overflow:hidden}
.tile-body {padding:13px 15px 12px}
.tile-title {font-size:17px;font-weight:800;letter-spacing:-.6px;color:#25243b;line-height:1.3}
.tile-meta {font-size:11px;color:#66667a;margin-top:5px;font-weight:600}
.smallbar {height:4px;background:#e5e2da;border-radius:10px;overflow:hidden;margin-top:9px}
.smallbar b {display:block;height:100%;background:#6552e6;border-radius:10px}
.stButton button, .stDownloadButton button {border-radius:12px;border-color:#d7d4cc;font-weight:700}
.stButton button[kind="primary"] {background:#5545d9;color:white;border-color:#5545d9}
[data-testid="stRadio"] label {font-weight:600}
.note {padding:13px 16px;border-radius:14px;background:#eae7ff;color:#373065;font-size:14px;line-height:1.55;margin:10px 0}
.slide {background:#252047;color:#f7f5ff;border-radius:20px;padding:27px;min-height:170px}
.slide h2 {color:white;font-size:26px;letter-spacing:-1px;margin:8px 0}
.slide p {color:#dedaf4;line-height:1.6;margin:0}
.slide .micro {color:#bcb2ff}
@media(max-width:700px){.hero{padding:22px;min-height:220px}.hero-copy{max-width:75%}.hero-art{opacity:.45;width:50%}.block-container{padding-left:1rem;padding-right:1rem}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand"><div class="brandmark">◈</div><div><div class="brandname">LectureLite</div><div class="micro">Learning studio</div></div></div>', unsafe_allow_html=True)
    st.markdown('<div class="micro">Workspace</div>', unsafe_allow_html=True)
    for page, icon in [("Studio","◈"),("Library","▤"),("Player","▷"),("Offline","↓"),("Data planner","◫"),("Preferences","⚙")]:
        st.button(f"{icon}  {page}", key="nav_" + page, width="stretch",
                  type="primary" if st.session_state.page == page else "secondary",
                  on_click=navigate, args=(page,))
    st.markdown('<div class="sidefoot"><b>Student workspace</b><br>Original demo course<br><span style="font-size:11px">Local learning data</span></div>', unsafe_allow_html=True)

def art(color, symbol, large=False):
    if large:
        return """<svg class="hero-art" viewBox="0 0 360 280" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs><pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#9b8eff" stroke-opacity=".18"/></pattern>
        <linearGradient id="book" x2="1" y2="1"><stop stop-color="#c8baff"/><stop offset="1" stop-color="#7663e9"/></linearGradient></defs>
        <rect width="360" height="280" fill="url(#grid)"/>
        <g transform="translate(20 0) rotate(-12 180 140)">
        <ellipse cx="180" cy="231" rx="130" ry="19" fill="#15132c" opacity=".6"/>
        <path d="M62 177 L195 136 L300 171 L165 216 Z" fill="#715ce0" stroke="#d0c4ff" stroke-width="2"/>
        <path d="M62 177 L165 216 L165 233 L62 194 Z" fill="#5141ae"/>
        <path d="M165 216 L300 171 L300 188 L165 233 Z" fill="#b0a1f6"/>
        <path d="M75 148 L205 108 L310 143 L178 185 Z" fill="#a595ff" stroke="#e3dcff" stroke-width="2"/>
        <path d="M75 148 L178 185 L178 202 L75 165 Z" fill="#6652c9"/>
        <path d="M178 185 L310 143 L310 160 L178 202 Z" fill="#d6ceff"/>
        <path d="M88 115 L215 76 L315 110 L188 153 Z" fill="url(#book)" stroke="#e4dcff" stroke-width="2"/>
        <path d="M88 115 L188 153 L188 170 L88 132 Z" fill="#7561df"/>
        <path d="M188 153 L315 110 L315 127 L188 170 Z" fill="#dcd4ff"/>
        <path d="M137 114 L215 91 L268 109 L189 134 Z" fill="#7a65e3" opacity=".8"/>
        <path d="M153 114 L213 97 M168 120 L229 103 M183 125 L244 108" stroke="#c9bdff" stroke-width="3"/>
        </g><g fill="#c8baff"><path d="M43 56l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><circle cx="319" cy="55" r="3"/><circle cx="59" cy="224" r="3"/></g></svg>"""
    return f"""<div class="tile-art" style="background:{color}">
    <svg viewBox="0 0 320 100" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
    <g stroke="#272442" stroke-opacity=".16" fill="none">
    <circle cx="250" cy="49" r="30"/><circle cx="250" cy="49" r="48"/><circle cx="250" cy="49" r="66"/>
    <path d="M0 75H320 M0 54H320 M0 33H320 M38 0V100 M77 0V100 M116 0V100 M155 0V100 M194 0V100"/>
    </g><rect x="24" y="19" width="62" height="62" rx="18" fill="#292344" transform="rotate(-8 55 50)"/>
    <text x="55" y="62" text-anchor="middle" font-size="35" font-weight="700" fill="#fff">{symbol}</text>
    <circle cx="247" cy="49" r="9" fill="#292344" opacity=".6"/></svg></div>"""

def metric(label, value, hint):
    st.markdown(f'<div class="metric"><div class="label">{label}</div><div class="value">{value}</div><div class="hint">{hint}</div></div>', unsafe_allow_html=True)

def tile(lesson):
    key = lesson["id"]
    pos = store["positions"].get(key, 0)
    pct = min(100, int(pos / duration(key) * 100))
    if key in store["completed"]:
        pct = 100
    st.markdown(f'<div class="tile">{art(lesson["color"],lesson["symbol"])}<div class="tile-body"><div class="tile-meta">LESSON {key} · {lesson["topic"].upper()}</div><div class="tile-title">{lesson["title"]}</div><div class="tile-meta">{clock(duration(key))} video · {pct}% complete</div><div class="smallbar"><b style="width:{pct}%"></b></div></div></div>', unsafe_allow_html=True)
    st.button("Open lesson →", key="open_" + key, width="stretch",
              on_click=open_lecture, args=(key,))

page = st.session_state.page
st.markdown(f'<div class="topline"><span class="micro">LectureLite / {page}</span><span class="pill">● Local workspace</span></div>', unsafe_allow_html=True)

if page == "Studio":
    st.markdown(f'<div class="hero"><div class="hero-copy"><div class="eyebrow">COURSE 01 · COMPUTER SCIENCE</div><h1>Learning studio</h1><p>Build your foundations with bite-sized lessons and guided practice. Learn at your own pace.</p><span class="hero-tag">6 original lessons</span></div>{art("", "", True)}</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, args in zip(cols, [("Course progress", f'{len(store["completed"])}/6', "Lessons completed"),("Offline library", str(len(store["copies"])), "Local copies"),("Daily data left", f'{max(0,store["budget"]-store["used"]):.2f} GB', "Estimated allowance")]):
        with col:
            metric(*args)
    st.markdown('<div class="section-title">Course lessons</div><div class="sub">Choose a lesson to open its narration and study slides.</div>', unsafe_allow_html=True)
    for row in (LESSONS[:3], LESSONS[3:]):
        for col, lesson in zip(st.columns(3), row):
            with col:
                tile(lesson)

elif page == "Library":
    st.markdown('<div class="section-title">Lecture library</div><div class="sub">Browse the complete computer science course.</div>', unsafe_allow_html=True)
    search = st.text_input("Search lessons", placeholder="Search by title or topic")
    topic = st.selectbox("Topic", ["All topics"] + sorted({x["topic"] for x in LESSONS}))
    matches = [x for x in LESSONS if search.lower() in (x["title"] + " " + x["topic"]).lower() and (topic == "All topics" or x["topic"] == topic)]
    if not matches:
        st.info("No lessons match your search.")
    for i in range(0, len(matches), 3):
        for col, lesson in zip(st.columns(3), matches[i:i+3]):
            with col:
                tile(lesson)

elif page == "Player":
    key = st.session_state.selected
    lesson = BY_ID[key]
    st.markdown(f'<div class="section-title">{lesson["title"]}</div><div class="sub">Lesson {key} · {lesson["topic"]} · {clock(duration(key))} video</div>', unsafe_allow_html=True)
    st.selectbox("Switch lesson", list(BY_ID), index=list(BY_ID).index(key),
                 format_func=lambda k: BY_ID[k]["title"], key="lesson_picker",
                 on_change=lambda: open_lecture(st.session_state.lesson_picker))
    pos = int(store["positions"].get(key, 0))
    c1, c2 = st.columns(2)
    with c1:
        speed = st.select_slider("Playback speed", options=[0.5,1.0,1.5,2.0], value=1.0, format_func=lambda x: f"{x:g}×")
    with c2:
        quality = st.selectbox("Video quality", ["540p", "360p"] if key == "01" else ["540p"])
    audio_only = st.checkbox("Audio-only listening")
    if audio_only:
        audio = (ASSETS / (key + ".wav")).read_bytes()
        if speed != 1:
            # Audio-only speed changes pitch. Video variants preserve pitch.
            buf = bytearray(audio)
            rate = struct.unpack_from("<I", buf, 24)[0]
            align = struct.unpack_from("<H", buf, 32)[0]
            new_rate = round(rate * speed)
            struct.pack_into("<II", buf, 24, new_rate, new_rate * align)
            audio = bytes(buf)
            st.caption("Audio-only speed adjustment changes voice pitch.")
        st.audio(audio, format="audio/wav", start_time=min(int(pos / speed), int(duration(key) / speed)-1))
    else:
        suffix = "" if speed == 1 else f"_speed{speed:g}"
        filename = f"{key}_{quality}{suffix}.mp4"
        local = OFFLINE / (key + ".mp4")
        path = local if key in store["copies"] and speed == 1 and quality == "540p" and local.exists() else ASSETS / filename
        if path.exists():
            st.video(str(path), start_time=min(int(pos / speed), int(duration(key) / speed)-1))
        else:
            st.warning("This video variant is missing. Restore the assets folder to play it.")
    st.caption("Use the player controls to play or pause. Save your position below to resume later.")
    position = st.number_input("Position in original video (seconds)", min_value=0, max_value=int(duration(key)), value=min(pos,int(duration(key))), step=5, key="position_" + key)
    a,b = st.columns(2)
    with a:
        if st.button("Save position", width="stretch"):
            store["positions"][key] = int(position)
            save()
            st.success("Position saved.")
    with b:
        if st.button("Mark complete", width="stretch"):
            if key not in store["completed"]:
                store["completed"].append(key)
            store["positions"][key] = int(duration(key))
            save()
            st.success("Lesson completed.")
    st.markdown('<div class="section-title">Study slides</div><div class="sub">Follow the narration or review any section.</div>', unsafe_allow_html=True)
    index = st.selectbox("Section", range(len(lesson["slides"])), format_func=lambda i: f'{i+1:02d} · {lesson["slides"][i][0]}', key="slide_" + key)
    title, body = lesson["slides"][index]
    st.markdown(f'<div class="slide"><div class="micro">SECTION {index+1:02d} / {len(lesson["slides"]):02d}</div><h2>{title}</h2><p>{body}</p></div>', unsafe_allow_html=True)
    st.button("Set resume point to this section", on_click=resume_section, args=(key,index))
    with st.expander("Record data usage"):
        st.caption("Enter the amount watched on a metered connection. Usage is estimated from the selected video file.")
        watched = st.number_input("Minutes watched on mobile data", min_value=0.0,
                                  max_value=round(duration(key)/60, 2), value=0.0, step=0.5)
        file_size = (ASSETS / f"{key}_{quality}.mp4").stat().st_size
        estimate = file_size * min(watched*60/duration(key), 1) / 1_000_000_000
        st.write(f"Estimated usage · {estimate*1000:.2f} MB")
        if st.button("Log lecture usage") and watched > 0:
            store["used"] += estimate
            store["usage"].append({"date": date.today().isoformat(), "lesson": lesson["title"],
                                   "quality": quality, "minutes": watched, "mb": round(estimate*1000, 3)})
            save()
            st.success("Usage recorded.")

elif page == "Offline":
    st.markdown('<div class="section-title">Offline library</div><div class="sub">Save narrated lessons on this computer for local playback.</div>', unsafe_allow_html=True)
    wifi_only = st.checkbox("Wi-Fi only", value=store["wifi_only"])
    network = st.selectbox("Current connection (manual demo setting)", ["Wi-Fi", "Mobile data", "Disconnected"],
                          index=["Wi-Fi", "Mobile data", "Disconnected"].index(store["network"]))
    if wifi_only != store["wifi_only"] or network != store["network"]:
        store.update(wifi_only=wifi_only, network=network)
        save()
    free = shutil.disk_usage(OFFLINE).free
    st.caption(f"Available disk space: {free / 1_000_000_000:.2f} GB")
    selected = st.selectbox("Choose a lesson", list(BY_ID), format_func=lambda k: BY_ID[k]["title"])
    source = ASSETS / (selected + "_540p.mp4")
    size = source.stat().st_size
    st.caption(f"540p video · {size / 1_000_000:.1f} MB")
    if selected not in store["copies"] and selected not in store["jobs"]:
        if st.button("Start offline copy", type="primary", disabled=size > free):
            store["jobs"][selected] = {"status": "running", "offset": 0}
            save()
            st.rerun()

    @st.fragment(run_every=0.5)
    def transfers():
        for job_key in list(store["jobs"]):
            job = store["jobs"][job_key]
            src = ASSETS / (job_key + "_540p.mp4")
            partial = OFFLINE / (job_key + ".part")
            target = OFFLINE / (job_key + ".mp4")
            if not src.exists():
                job["status"] = "Source missing"
            elif job["status"] == "running":
                permitted = store["network"] != "Disconnected" and (not store["wifi_only"] or store["network"] == "Wi-Fi")
                if permitted:
                    try:
                        offset = partial.stat().st_size if partial.exists() else 0
                        with src.open("rb") as inp, partial.open("ab") as out:
                            inp.seek(offset)
                            out.write(inp.read(64 * 1024))
                        job["offset"] = partial.stat().st_size
                        if job["offset"] >= src.stat().st_size:
                            partial.replace(target)
                            store["copies"][job_key] = True
                            del store["jobs"][job_key]
                            save()
                            st.rerun()
                    except OSError as exc:
                        job["status"] = "Copy failed"
                        st.warning(str(exc))
                else:
                    st.info("Waiting for an allowed connection.")
            save()
            total = src.stat().st_size if src.exists() else 1
            st.write(f'**{BY_ID[job_key]["title"]}** · {job["status"]}')
            st.progress(min(1.0, job["offset"] / total))
            left, right = st.columns(2)
            with left:
                if st.button("Pause" if job["status"] == "running" else "Resume", key="pause_" + job_key):
                    job["status"] = "paused" if job["status"] == "running" else "running"
                    save()
                    st.rerun()
            with right:
                if st.button("Cancel copy", key="cancel_" + job_key):
                    partial.unlink(missing_ok=True)
                    del store["jobs"][job_key]
                    save()
                    st.rerun()
    transfers()
    st.markdown('<div class="section-title">Saved on this computer</div>', unsafe_allow_html=True)
    if not store["copies"]:
        st.info("No offline copies yet.")
    for copy_key in list(store["copies"]):
        left, right = st.columns([3,1])
        with left:
            st.write(f'**{BY_ID[copy_key]["title"]}**')
        with right:
            if st.button("Remove", key="remove_" + copy_key):
                (OFFLINE / (copy_key + ".mp4")).unlink(missing_ok=True)
                del store["copies"][copy_key]
                save()
                st.rerun()
    st.caption("Copies stay on the machine running Streamlit. Connection type is simulated for this prototype.")

elif page == "Data planner":
    st.markdown('<div class="section-title">Data budget planner</div><div class="sub">Estimate video usage before choosing a quality level.</div>', unsafe_allow_html=True)
    c1,c2 = st.columns(2)
    with c1:
        budget = st.number_input("Daily allowance (GB)", min_value=0.1, max_value=100.0, value=float(store["budget"]), step=0.1)
        used = st.number_input("Already used today (GB)", min_value=0.0, max_value=100.0, value=float(store["used"]), step=0.1)
    with c2:
        minutes = st.number_input("Lecture duration (minutes)", min_value=1, max_value=600, value=120)
        reserve = st.slider("Keep in reserve (%)", 0, 80, 20, 5)
    remaining = max(0.0, budget - used)
    available = remaining * (1 - reserve / 100)
    levels = [("Data saver", 250), ("Balanced", 500), ("High", 1000), ("Full HD", 2000)]
    estimates = [(name, rate, rate * 60 * minutes / 8 / 1_000_000) for name, rate in levels]
    fits = [name for name, rate, gb in estimates if gb <= available]
    recommended = fits[-1] if fits else None
    c1,c2,c3 = st.columns(3)
    with c1:
        metric("Remaining", f"{remaining:.2f} GB", "After reported usage")
    with c2:
        metric("Usable budget", f"{available:.2f} GB", "After reserve")
    with c3:
        metric("Recommended", recommended or "None", "Highest level within budget")
    st.markdown('<div class="section-title">Quality comparison</div>', unsafe_allow_html=True)
    for name, rate, gb in estimates:
        c1,c2 = st.columns([3,1])
        with c1:
            st.write(f"**{name}** · {rate} kbps" + (" · Recommended" if name == recommended else ""))
            st.progress(min(1.0, gb / max(remaining, gb, 0.001)))
        with c2:
            st.write(f"{gb * 1000:.0f} MB")
    chosen = st.radio("Your quality choice", [x[0] for x in levels],
                      index=[x[0] for x in levels].index(recommended or "Data saver"), horizontal=True)
    chosen_gb = next(gb for name, rate, gb in estimates if name == chosen)
    st.markdown(f'<div class="note">Your choice uses approximately <b>{chosen_gb * 1000:.0f} MB</b>. You have the final say.</div>', unsafe_allow_html=True)
    if chosen_gb > available:
        st.warning("This choice exceeds your reserved budget. Consider a lower quality or Wi-Fi.")
    if st.button("Save budget and log estimate"):
        store.update(budget=budget, used=used, quality=chosen)
        store["logs"].append({"date": date.today().isoformat(), "minutes": minutes, "quality": chosen, "gb": round(chosen_gb, 4)})
        save()
        st.success("Estimate logged. Update usage when you have actually watched the lecture.")
    if store["logs"]:
        st.markdown("#### Estimate history")
        st.dataframe(store["logs"], width="stretch", hide_index=True)
    if store["usage"]:
        st.markdown("#### Lecture usage history")
        st.dataframe(store["usage"], width="stretch", hide_index=True)
    st.caption("Illustrative constant-bitrate video estimates in decimal GB. Actual usage varies with encoding and overhead.")

elif page == "Preferences":
    st.markdown('<div class="section-title">Workspace preferences</div><div class="sub">Manage your local learning workspace.</div>', unsafe_allow_html=True)
    st.write("Progress, estimates and offline copies are stored in the project’s .local folder.")
    st.write(f'Completed lessons: {len(store["completed"])} of {len(LESSONS)}')
    st.write(f'Offline copies: {len(store["copies"])}')
    if st.checkbox("Show demo limitations"):
        st.info("This local prototype uses narrated slide videos. Playback position and usage are saved manually. Browser and operating system controls vary. Offline copies are local to the server computer. Network type is entered manually.")
    if st.checkbox("I want to reset progress and planner history"):
        if st.button("Reset learning history"):
            store.update(positions={}, completed=[], logs=[], usage=[], used=0.0)
            save()
            st.success("Learning history reset.")


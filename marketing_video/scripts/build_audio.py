import os
import json
import math
import asyncio
import subprocess
import numpy as np
from scipy.io import wavfile
import edge_tts

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AI_EDITEUR = r"C:\Users\LOQ\Desktop\ai editeur"
FFMPEG = os.path.join(AI_EDITEUR, "tools", "ffmpeg-9.0.2-essentials_build", "bin", "ffmpeg.exe")
FFPROBE = os.path.join(AI_EDITEUR, "tools", "ffmpeg-9.0.2-essentials_build", "bin", "ffprobe.exe")
SFX_DIR = os.path.join(AI_EDITEUR, "assets", "sfx")

VOICE = "ar-TN-HediNeural"
RATE = "+11%"
PITCH = "-1Hz"
SAMPLE_RATE = 44100


def get_duration(path):
    res = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())


async def synth_scene(tts_text, out_mp3):
    comm = edge_tts.Communicate(tts_text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    boundaries = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                boundaries.append({
                    "start": chunk["offset"] / 1e7,
                    "end": (chunk["offset"] + chunk["duration"]) / 1e7,
                    "tts_word": chunk.get("text", ""),
                })
    return boundaries


def map_display_words(display_text, boundaries, scene_start, scene_dur, scene_idx, fps=30):
    """Align clean Tunisian/mixed subtitle words tightly to actual spoken boundaries."""
    disp_words = display_text.strip().split()
    if not disp_words:
        return []

    if boundaries:
        tts_first = boundaries[0]["start"]
        tts_last = max(b["end"] for b in boundaries)
        spoken_span = max(tts_last - tts_first, 0.4)
        effective_span = min(spoken_span, scene_dur - 0.06)
        ratio = effective_span / spoken_span if spoken_span > 0 else 1.0

        if len(boundaries) == len(disp_words):
            items = []
            for w, b in zip(disp_words, boundaries):
                s_t = scene_start + (b["start"] - tts_first) * ratio
                e_t = scene_start + (b["end"] - tts_first) * ratio
                s_f = int(round(s_t * fps))
                e_f = max(int(round(e_t * fps)), s_f + 2)
                items.append({
                    "word": w,
                    "start": round(s_t, 3),
                    "end": round(e_t, 3),
                    "startFrame": s_f,
                    "endFrame": e_f,
                    "sceneIndex": scene_idx,
                })
            return items

        # Interpolate cleanly along cumulative word timings derived from actual TTS boundary curve
        tts_points = [(b["start"] - tts_first) * ratio for b in boundaries] + [effective_span]
        n_disp = len(disp_words)
        # Weight positions using clean character lengths so longer Latin tech terms span smoothly
        weights = [max(len(w.strip(".,!?؟:")), 2) for w in disp_words]
        tot_w = sum(weights)
        cum = 0.0
        items = []
        for w, wt in zip(disp_words, weights):
            p0 = cum / tot_w
            cum += wt
            p1 = cum / tot_w
            t0 = scene_start + 0.03 + p0 * max(effective_span - 0.03, 0.4)
            t1 = scene_start + 0.03 + p1 * max(effective_span - 0.03, 0.4)
            s_f = int(round(t0 * fps))
            e_f = max(int(round(t1 * fps)), s_f + 2)
            items.append({
                "word": w,
                "start": round(t0, 3),
                "end": round(t1, 3),
                "startFrame": s_f,
                "endFrame": e_f,
                "sceneIndex": scene_idx,
            })
        return items

    weights = [max(len(w), 2) for w in disp_words]
    total_w = sum(weights)
    curr = scene_start + 0.03
    items = []
    for w, wt in zip(disp_words, weights):
        wd = (wt / total_w) * (scene_dur - 0.08)
        s_f = int(round(curr * fps))
        e_f = max(int(round((curr + wd) * fps)), s_f + 2)
        items.append({
            "word": w,
            "start": round(curr, 3),
            "end": round(curr + wd, 3),
            "startFrame": s_f,
            "endFrame": e_f,
            "sceneIndex": scene_idx,
        })
        curr += wd
    return items


def generate_energetic_reel_music(duration_sec, output_file):
    """Energetic 118 BPM modern SaaS/product reel underscore."""
    num_samples = int(SAMPLE_RATE * duration_sec)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)
    music = np.zeros(num_samples, dtype=np.float64)

    # Punchy 118 BPM four-chord progression: F#m -> D -> A -> E (modern upbeat SaaS vibe)
    bpm = 118.0
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0
    chords = [
        (92.50, 185.00, 220.00, 277.18),  # F# minor
        (73.42, 146.83, 220.00, 293.66),  # D major
        (110.00, 220.00, 277.18, 329.63), # A major
        (82.41, 164.81, 246.94, 329.63),  # E major
    ]

    num_bars = int(math.ceil(duration_sec / bar_sec))
    for bar_idx in range(num_bars):
        chord = chords[bar_idx % len(chords)]
        b_start = bar_idx * bar_sec
        i0 = int(b_start * SAMPLE_RATE)
        i1 = min(int((b_start + bar_sec) * SAMPLE_RATE), num_samples)
        if i0 >= i1:
            continue
        seg_t = t[i0:i1] - b_start
        # Warm ducked foundation pad + rolling 8th-note pluck
        pad_env = np.sin(np.pi * np.clip(seg_t / bar_sec, 0, 1)) ** 0.4
        music[i0:i1] += 0.08 * np.sin(2 * np.pi * chord[0] * t[i0:i1]) * pad_env

        eighth = beat_sec / 2.0
        for e in range(8):
            e_t0 = b_start + e * eighth
            ei0 = int(e_t0 * SAMPLE_RATE)
            ei1 = min(int((e_t0 + eighth * 0.9) * SAMPLE_RATE), num_samples)
            if ei0 >= ei1:
                continue
            pt = t[ei0:ei1] - e_t0
            freq = chord[1 + (e % 3)]
            p_env = np.exp(-pt * 14.0)
            music[ei0:ei1] += 0.085 * (np.sin(2 * np.pi * freq * t[ei0:ei1]) + 0.25 * np.sin(4 * np.pi * freq * t[ei0:ei1])) * p_env

    # Crisp electronic kick + offbeat hi-hat groove
    np.random.seed(42)
    total_beats = int(duration_sec / beat_sec)
    for b in range(total_beats):
        b_time = b * beat_sec
        idx = int(b_time * SAMPLE_RATE)
        k_len = int(0.16 * SAMPLE_RATE)
        if idx + k_len < num_samples:
            kt = np.linspace(0, 0.16, k_len, endpoint=False)
            kf = 82.0 * np.exp(-kt * 28.0) + 46.0
            kphase = 2 * np.pi * np.cumsum(kf) / SAMPLE_RATE
            music[idx:idx + k_len] += 0.34 * np.sin(kphase) * np.exp(-kt * 19.0)

        # Off-beat tight hat
        hat_idx = int((b_time + beat_sec * 0.5) * SAMPLE_RATE)
        h_len = int(0.035 * SAMPLE_RATE)
        if hat_idx + h_len < num_samples:
            ht = np.linspace(0, 0.035, h_len, endpoint=False)
            music[hat_idx:hat_idx + h_len] += np.random.uniform(-0.065, 0.065, h_len) * np.exp(-ht * 105.0)

        # Clean clap/snap on beats 2 & 4
        if b % 2 == 1:
            s_len = int(0.07 * SAMPLE_RATE)
            if idx + s_len < num_samples:
                st = np.linspace(0, 0.07, s_len, endpoint=False)
                music[idx:idx + s_len] += np.random.uniform(-0.07, 0.07, s_len) * np.exp(-st * 65.0)

    peak = np.max(np.abs(music))
    if peak > 0:
        music = (music / peak) * 0.72

    delay = int(SAMPLE_RATE * 0.012)
    stereo = np.column_stack((music, np.pad(music, (delay, 0))[:num_samples]))
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    wavfile.write(output_file, SAMPLE_RATE, (stereo * 32767).astype(np.int16))
    print(f"[MUSIC] Synthesized {duration_sec:.1f}s 118-BPM tech track -> {output_file}")


def build_sfx_track(scenes_meta, total_dur, out_path):
    num_samples = int(SAMPLE_RATE * total_dur)
    track = np.zeros(num_samples, dtype=np.float64)

    for sc in scenes_meta:
        st = sc["start_sec"]
        for cue in sc.get("sfxCues", []):
            t_sec = st + cue["offsetSec"]
            fname = cue["sound"]
            vol = cue.get("vol", 0.35)
            fpath = os.path.join(SFX_DIR, fname)
            if os.path.exists(fpath) and 0 <= t_sec < total_dur:
                sr, data = wavfile.read(fpath)
                if data.dtype == np.int16:
                    data = data.astype(np.float64) / 32767.0
                if data.ndim > 1:
                    data = data[:, 0]
                s_idx = int(t_sec * SAMPLE_RATE)
                e_idx = min(s_idx + len(data), num_samples)
                track[s_idx:e_idx] += data[:e_idx - s_idx] * vol

    pk = np.max(np.abs(track))
    if pk > 0:
        track = (track / pk) * 0.62
    stereo = np.column_stack((track, track))
    wavfile.write(out_path, SAMPLE_RATE, (stereo * 32767).astype(np.int16))
    print(f"[SFX] Built micro-synced interactive click/pop/impact track -> {out_path}")


def main():
    src_path = os.path.join(ROOT, "content", "script_source.json")
    with open(src_path, "r", encoding="utf-8") as f:
        src = json.load(f)

    fps = src.get("fps", 30)
    scenes = src["scenes"]
    audio_dir = os.path.join(ROOT, "assets", "audio", "scenes")
    pub_audio = os.path.join(ROOT, "public", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(pub_audio, exist_ok=True)

    concat_inputs = []
    all_words = []
    curr_t = 0.0
    curr_frame = 0

    for idx, sc in enumerate(scenes):
        raw_mp3 = os.path.join(audio_dir, f"{sc['id']}_raw.mp3")
        clean_wav = os.path.join(audio_dir, f"{sc['id']}.wav")
        boundaries = asyncio.run(synth_scene(sc["tts_text"], raw_mp3))

        # Tight energetic reel pacing: trim edge silence aggressively, pad tiny 0.09s breath
        subprocess.run([
            FFMPEG, "-y", "-i", raw_mp3,
            "-af", "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-45dB:stop_periods=-1:stop_duration=0.22:stop_threshold=-42dB,apad=pad_dur=0.09",
            "-ar", str(SAMPLE_RATE), "-ac", "2", clean_wav
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        dur = get_duration(clean_wav)
        frames = int(round(dur * fps))
        dur = frames / float(fps)

        sc["start_sec"] = round(curr_t, 3)
        sc["duration_sec"] = round(dur, 3)
        sc["startFrame"] = curr_frame
        sc["durationInFrames"] = frames
        sc["endFrame"] = curr_frame + frames

        words = map_display_words(sc["voiceover"], boundaries, curr_t, dur, idx, fps)
        all_words.extend(words)

        print(f"  Scene {sc['id']}: {dur:.2f}s ({frames}f) | words={len(words)} | bounds={len(boundaries)}")
        concat_inputs.append(clean_wav)
        curr_t += dur
        curr_frame += frames

    total_dur = curr_t
    total_frames = curr_frame

    concat_list = os.path.join(audio_dir, "concat.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in concat_inputs:
            f.write("file '" + p.replace("\\", "/") + "'\n")

    voice_raw_wav = os.path.join(ROOT, "assets", "audio", "voice_raw.wav")
    voice_norm_wav = os.path.join(ROOT, "assets", "audio", "voice_norm.wav")
    subprocess.run([
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-ar", str(SAMPLE_RATE), "-ac", "2", voice_raw_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        FFMPEG, "-y", "-i", voice_raw_wav,
        "-af", "loudnorm=I=-14.2:TP=-1.5:LRA=9",
        "-ar", str(SAMPLE_RATE), "-ac", "2", voice_norm_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    music_wav = os.path.join(ROOT, "assets", "audio", "reel_tech_118.wav")
    sfx_wav = os.path.join(ROOT, "assets", "audio", "sfx_track.wav")
    generate_energetic_reel_music(math.ceil(total_dur) + 2, music_wav)
    build_sfx_track(scenes, total_dur, sfx_wav)

    voice_sfx_wav = os.path.join(pub_audio, "voice_plus_sfx.wav")
    final_mix_wav = os.path.join(pub_audio, "final_mix.wav")

    subprocess.run([
        FFMPEG, "-y", "-i", voice_norm_wav, "-i", sfx_wav,
        "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[aout]",
        "-map", "[aout]", "-ar", str(SAMPLE_RATE), "-ac", "2", voice_sfx_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Energetic but crystal-clear ducked underscore so Tunisian voice hits cleanly at ~ -14 LUFS
    subprocess.run([
        FFMPEG, "-y", "-i", voice_norm_wav, "-i", sfx_wav, "-i", music_wav,
        "-filter_complex", "[2:a]volume=0.14[m];[0:a][1:a][m]amix=inputs=3:duration=first:normalize=0[aout]",
        "-map", "[aout]", "-ar", str(SAMPLE_RATE), "-ac", "2", final_mix_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Final true-peak/LUFS polish on final_mix
    final_mix_norm = os.path.join(pub_audio, "final_mix_lufs.wav")
    subprocess.run([
        FFMPEG, "-y", "-i", final_mix_wav,
        "-af", "loudnorm=I=-14.0:TP=-1.2:LRA=8",
        "-ar", str(SAMPLE_RATE), "-ac", "2", final_mix_norm
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.replace(final_mix_norm, final_mix_wav)

    compiled = dict(src)
    compiled["total_duration_sec"] = round(total_dur, 2)
    compiled["total_frames"] = total_frames
    with open(os.path.join(ROOT, "content", "script.json"), "w", encoding="utf-8") as f:
        json.dump(compiled, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "content", "words.json"), "w", encoding="utf-8") as f:
        json.dump(all_words, f, ensure_ascii=False, indent=2)

    print(f"[DONE] Total duration: {total_dur:.2f}s ({total_frames} frames @ {fps}fps)")
    print("[DONE] Saved pure Tunisian Derja reel audio & compiled script.json/words.json")


if __name__ == "__main__":
    main()

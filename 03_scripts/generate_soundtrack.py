"""Procedural dark ambient and 808 sub-bass soundtrack synthesizer using NumPy."""

import os
import wave
import numpy as np

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.getenv("ASSETS_DIR") or os.path.join(REPO_ROOT, "05_assets")


def generate_soundtrack(output_path: str, sample_rate: int = 44100, duration: float = 18.5):
    """Synthesize a dark drone, heartbeat build-up, and distorted 808 drop as a 16-bit PCM WAV file."""
    num_samples = int(sample_rate * duration)
    t = np.linspace(0, duration, num_samples, False)

    # 1. Dark ambient sub drone (55Hz and 110Hz - A1/A2 note)
    drone = 0.35 * np.sin(2 * np.pi * 55 * t) + 0.2 * np.sin(2 * np.pi * 110 * t)
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * t)
    drone = drone * lfo

    # 2. Heartbeats (sub-bass kick drum thump)
    heartbeat = np.zeros(num_samples)
    for beat_time in [1.5, 1.8, 3.5, 3.8, 5.5, 5.8, 7.5, 7.8, 8.8]:
        start = int(beat_time * sample_rate)
        kick_len = int(0.25 * sample_rate)
        if start + kick_len < num_samples:
            kick_t = np.linspace(0, 0.25, kick_len, False)
            freq = np.linspace(120, 35, kick_len)
            kick = 0.6 * np.sin(2 * np.pi * freq * kick_t) * np.exp(-kick_t * 15)
            heartbeat[start : start + kick_len] += kick

    # 3. Massive 808 Bass Drop at 9.6 seconds
    drop_time = 9.6
    drop_samples = int((duration - drop_time) * sample_rate)
    drop_start = int(drop_time * sample_rate)
    drop_t = np.linspace(0, duration - drop_time, drop_samples, False)

    bass_808 = np.zeros(drop_samples)
    for hit_rel in [0.0, 1.8, 3.6, 5.4, 7.0]:
        h_start = int(hit_rel * sample_rate)
        h_len = int(1.4 * sample_rate)
        if h_start + h_len < drop_samples:
            ht = np.linspace(0, 1.4, h_len, False)
            h_freq = 43.6 + 60.0 * np.exp(-ht * 30)
            raw_808 = (
                np.sin(2 * np.pi * h_freq * ht)
                + 0.3 * np.sin(2 * np.pi * h_freq * 2 * ht)
                + 0.15 * np.sin(2 * np.pi * h_freq * 3 * ht)
            )
            saturated = np.tanh(raw_808 * 2.2) * 0.7 * np.exp(-ht * 2.0)
            bass_808[h_start : h_start + h_len] += saturated

    dark_synth = 0.15 * np.sin(2 * np.pi * 440 * drop_t) * (np.sin(2 * np.pi * 8 * drop_t) > 0)
    dark_synth += 0.12 * np.sin(2 * np.pi * 554.37 * drop_t) * (np.sin(2 * np.pi * 4 * drop_t) > 0)

    drop_track = np.zeros(num_samples)
    drop_track[drop_start : drop_start + drop_samples] = bass_808 + dark_synth

    full_track = drone + heartbeat + drop_track
    max_val = np.max(np.abs(full_track))
    if max_val > 0:
        full_track = full_track / max_val * 0.85

    audio_data = (full_track * 32767).astype(np.int16)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with wave.open(output_path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(audio_data.tobytes())

    print(f"[OK] Dark cinematic background soundtrack generated: {output_path}")


if __name__ == "__main__":
    generate_soundtrack(os.path.join(ASSETS_DIR, "background_music.wav"))

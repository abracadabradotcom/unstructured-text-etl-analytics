"""Automated vertical 9:16 video compositor with zoom-pan motion and kinetic subtitles via FFmpeg."""

import os
import subprocess
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.getenv("ASSETS_DIR") or os.path.join(REPO_ROOT, "05_assets")
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "shadow_slave_antarctica_edit.mp4")
AUDIO_FILE = os.path.join(OUTPUT_DIR, "final_audio.mp3")

IMG_GOLIATH = os.path.join(OUTPUT_DIR, "goliath_titan.jpg")
IMG_SUNLESS = os.path.join(OUTPUT_DIR, "sunless_antarctica.jpg")
IMG_DEVIL = os.path.join(OUTPUT_DIR, "devil_of_antarctica.jpg")

FONT_FILE = os.getenv("FFMPEG_FONT_FILE", "")


def escape_ffmpeg_path(path: str) -> str:
    """Escape backslashes and drive colons for FFmpeg drawtext filter syntax."""
    return path.replace("\\", "/").replace(":", "\\:")


def build_filter_complex(font_file: str) -> str:
    """Construct FFmpeg filtergraph with zoompan motion, impact flash, and kinetic drawtext."""
    escaped_font = escape_ffmpeg_path(font_file)
    subs = [
        (0.0, 1.8, "THEY ASKED...", "white", 72, 450),
        (1.8, 3.4, "WHAT CAN ONE MAN DO?", "yellow", 82, 450),
        (3.4, 5.0, "AGAINST THE END OF THE WORLD?", "white", 70, 450),
        (5.0, 7.2, "AGAINST A FALLEN TITAN...", "white", 74, 450),
        (7.2, 9.6, "AND A MILLION NIGHTMARES?", "white", 72, 450),
        (9.6, 11.4, "WHAT CAN HE DO?!", "red", 92, 450),
        (11.4, 13.4, "HE SLAUGHTERED A TITAN.", "yellow", 82, 450),
        (13.4, 15.2, "HE CROSSED THROUGH HELL.", "white", 80, 450),
        (15.2, 18.0, "THE DEVIL OF ANTARCTICA.", "red", 88, 450),
    ]

    sub_filters = []
    for start, end, text, color, size, y_off in subs:
        sf = (
            f"drawtext=fontfile='{escaped_font}':text='{text}':"
            f"fontsize={size}:fontcolor={color}:borderw=8:bordercolor=black:"
            f"x=(w-text_w)/2:y=(h-text_h)/2+{y_off}:enable='between(t,{start},{end})'"
        )
        sub_filters.append(sf)

    flash_filter = "drawbox=enable='between(t,9.6,9.75)':color=white@0.85:t=fill"
    all_draws = ",".join([flash_filter] + sub_filters)

    fc = (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        "zoompan=z='min(zoom+0.0015,1.15)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/150)':d=150:s=1080x1920:fps=30[v0];"
        "[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        "zoompan=z='min(zoom+0.002,1.2)':x='iw/2-(iw/zoom/2)':y='ih/3-(ih/zoom/3)':d=138:s=1080x1920:fps=30[v1];"
        "[2:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        "zoompan=z='min(zoom+0.0025,1.25)':x='iw/2-(iw/zoom/2)':y='ih/3-(ih/zoom/3)':d=255:s=1080x1920:fps=30[v2];"
        "[v0][v1][v2]concat=n=3:v=1:a=0[raw_v];"
        f"[raw_v]{all_draws}[final_v]"
    )
    return fc


def main():
    if not FONT_FILE or not os.path.exists(FONT_FILE):
        print(
            "[!] Error: FFMPEG_FONT_FILE is not set or points to a missing font file. "
            "Set FFMPEG_FONT_FILE in .env based on .env.example.",
            file=sys.stderr,
        )
        sys.exit(1)

    for asset in [IMG_GOLIATH, IMG_SUNLESS, IMG_DEVIL, AUDIO_FILE]:
        if not os.path.exists(asset):
            print(f"[!] Error: Required media asset not found: {asset}", file=sys.stderr)
            sys.exit(1)

    print("=== Compiling Vertical 9:16 Video Edit ===")
    fc = build_filter_complex(FONT_FILE)

    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", "5.0", "-i", IMG_GOLIATH,
        "-loop", "1", "-t", "4.6", "-i", IMG_SUNLESS,
        "-loop", "1", "-t", "8.5", "-i", IMG_DEVIL,
        "-i", AUDIO_FILE,
        "-filter_complex", fc,
        "-map", "[final_v]",
        "-map", "3:a",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        FINAL_VIDEO,
    ]

    print("[*] Running FFmpeg render...")
    subprocess.run(cmd, check=True)
    print(f"\n[OK] Video rendered successfully -> {FINAL_VIDEO}")


if __name__ == "__main__":
    main()

"""Incremental web chapter downloader with exponential backoff and Obsidian Markdown formatting."""

import argparse
import os
import re
import sys
import time
import requests
from bs4 import BeautifulSoup

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = os.getenv("NOVEL_BASE_URL", "")
DEFAULT_OUTPUT_DIR = os.getenv("VAULT_CHAPTERS_DIR") or os.path.join(
    REPO_ROOT, "02_vault", "Capitulos", "Volumen_10_Mas"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
}


def clean_text(text: str) -> str:
    """Normalize mojibake punctuation and non-breaking spaces."""
    text = text.replace("â€”", "—").replace("â€™", "'").replace("â€œ", '"').replace("â€", '"')
    return text.replace("\xa0", " ").strip()


def fetch_chapter(ch_num: int, base_url: str, retries: int = 4, base_delay: float = 0.6):
    """Fetch and parse a single chapter page with exponential backoff on HTTP 429."""
    url = base_url.format(ch_num)
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=12)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "lxml")
                title_elem = soup.find("h1") or soup.find("h2") or soup.find("span", class_="chapter-text")
                raw_title = title_elem.get_text(strip=True) if title_elem else f"Chapter {ch_num}"

                if "Chapter" in raw_title:
                    match = re.search(r"Chapter\s+\d+[:\s-]*(.*)", raw_title, re.IGNORECASE)
                    sub_title = match.group(1).strip() if match else ""
                else:
                    sub_title = raw_title.strip()

                content_div = (
                    soup.find("div", class_="txt")
                    or soup.find("div", id="chapter-content")
                    or soup.find("div", class_="chapter-content")
                )
                if not content_div:
                    return None

                paragraphs = []
                for p in content_div.find_all("p"):
                    p_text = clean_text(p.get_text())
                    if (
                        p_text
                        and not p_text.startswith("Find authorized novels in Webnovel")
                        and not p_text.startswith("If you find any errors")
                    ):
                        paragraphs.append(p_text)

                return {
                    "number": ch_num,
                    "title": sub_title if sub_title else f"Capitulo {ch_num}",
                    "paragraphs": paragraphs,
                    "url": url,
                }
            elif resp.status_code == 429:
                wait_time = base_delay * (2 ** attempt) + 1.0
                print(f"[!] Rate limit (429) on chapter {ch_num}. Sleeping {wait_time:.1f}s...")
                time.sleep(wait_time)
            elif resp.status_code == 404:
                print(f"[!] Chapter {ch_num} not found (404).")
                return None
            else:
                print(f"[!] Retry {attempt} for chapter {ch_num} (Status {resp.status_code})")
                time.sleep(base_delay * attempt)
        except Exception as e:
            print(f"[!] Error downloading chapter {ch_num}: {e}")
            time.sleep(base_delay * attempt)
    return None


def save_to_markdown(chapter_data: dict, output_dir: str) -> str:
    """Write parsed chapter content into an Obsidian-compatible Markdown note with YAML frontmatter."""
    ch_num = chapter_data["number"]
    title = chapter_data["title"]
    filename = f"Capitulo-{ch_num:04d}.md"
    filepath = os.path.join(output_dir, filename)

    prev_link = f"[[Capitulo-{ch_num-1:04d}]]" if ch_num > 1 else "null"
    next_link = f"[[Capitulo-{ch_num+1:04d}]]"

    content = [
        "---",
        f"capitulo: {ch_num}",
        "volumen: 10",
        f'titulo: "{title}"',
        'obra: "Shadow Slave"',
        'autor: "Guiltythree"',
        "tags:",
        "  - shadow-slave",
        "  - capitulo",
        "  - volumen/10",
        f"anterior: {prev_link}",
        f'siguiente: "{next_link}"',
        "---",
        "",
        f"# Capítulo {ch_num}: {title}",
        "",
    ]
    for p in chapter_data["paragraphs"]:
        content.append(p)
        content.append("")

    content.append("---")
    nav = []
    if ch_num > 1:
        nav.append(f"[[Capitulo-{ch_num-1:04d}|⏮ Capítulo {ch_num-1}]]")
    nav.append(f"[[Capitulo-{ch_num+1:04d}|Capítulo {ch_num+1} ⏭]]")
    content.append(" | ".join(nav))
    content.append("")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(content))
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Incremental chapter downloader for Obsidian Markdown vault.")
    parser.add_argument("--start", type=int, default=1977)
    parser.add_argument("--end", type=int, default=2600)
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--delay", type=float, default=0.6)
    args = parser.parse_args()

    if not BASE_URL or "{}" not in BASE_URL:
        print(
            "[!] Error: NOVEL_BASE_URL environment variable is not set or missing '{}' placeholder. "
            "Configure it in .env based on .env.example.",
            file=sys.stderr,
        )
        sys.exit(1)

    os.makedirs(args.output, exist_ok=True)
    print("=== Incremental Chapter Ingestion ===")
    print(f"Range: {args.start} -> {args.end}")
    print(f"Target: {args.output}\n")

    count = 0
    for ch in range(args.start, args.end + 1):
        filename = f"Capitulo-{ch:04d}.md"
        filepath = os.path.join(args.output, filename)
        if os.path.exists(filepath):
            continue

        print(f"[*] Downloading Chapter {ch}...", end="", flush=True)
        data = fetch_chapter(ch, BASE_URL, base_delay=args.delay)
        if data:
            save_to_markdown(data, args.output)
            print(f" OK ({len(data['paragraphs'])} paragraphs)")
            count += 1
        else:
            print(" Failed.")
        time.sleep(args.delay)

    print(f"\n[OK] Completed: {count} new chapters saved.")


if __name__ == "__main__":
    main()

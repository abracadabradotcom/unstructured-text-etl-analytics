"""Batch EPUB-to-Obsidian Markdown converter organized by volume partitions."""

import os
import re
import warnings
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
import ebooklib
from ebooklib import epub

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_RAW_DIR = os.getenv("RAW_DATA_DIR") or os.path.join(REPO_ROOT, "01_raw")
DEFAULT_VAULT_DIR = os.getenv("VAULT_CHAPTERS_DIR") or os.path.join(REPO_ROOT, "02_vault", "Capitulos")


def clean_html_content(raw_html: str):
    """Extract chapter title and cleaned paragraphs from raw EPUB HTML content."""
    soup = BeautifulSoup(raw_html, "lxml")

    title = None
    for h in ["h1", "h2", "h3", "h4"]:
        heading = soup.find(h)
        if heading and heading.get_text(strip=True):
            title = heading.get_text(strip=True)
            break

    paragraphs = []
    for p in soup.find_all("p"):
        txt = p.get_text(strip=True)
        txt = txt.replace("â€”", "—").replace("â€™", "'").replace("â€œ", '"').replace("â€", '"')
        if txt and not txt.startswith("Find authorized novels in Webnovel") and not txt.startswith("Table of Contents"):
            paragraphs.append(txt)

    return title, paragraphs


def extract_epub(epub_path: str, base_output_dir: str):
    """Parse an EPUB archive and emit volume-partitioned Obsidian Markdown chapters."""
    vol_match = re.search(r"Volume\s*0?(\d+)", os.path.basename(epub_path), re.IGNORECASE)
    vol_num = int(vol_match.group(1)) if vol_match else 1
    vol_folder_name = f"Volumen_{vol_num:02d}"
    out_dir = os.path.join(base_output_dir, vol_folder_name)
    os.makedirs(out_dir, exist_ok=True)

    book = epub.read_epub(epub_path)
    extracted_count = 0

    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            content = item.get_content().decode("utf-8", errors="ignore")
            title, paragraphs = clean_html_content(content)

            if len(paragraphs) < 3 or (title and "Table of Contents" in title):
                continue

            ch_num = None
            if title:
                match = re.search(r"Chapter\s+(\d+)", title, re.IGNORECASE)
                if match:
                    ch_num = int(match.group(1))

            if ch_num is None:
                for p in paragraphs[:2]:
                    m = re.search(r"Chapter\s+(\d+)", p, re.IGNORECASE)
                    if m:
                        ch_num = int(m.group(1))
                        break

            if ch_num is None:
                continue

            clean_title = title if title else f"Capitulo {ch_num}"
            filename = f"Capitulo-{ch_num:04d}.md"
            filepath = os.path.join(out_dir, filename)

            prev_link = f"[[Capitulo-{ch_num-1:04d}]]" if ch_num > 1 else "null"
            next_link = f"[[Capitulo-{ch_num+1:04d}]]"

            md_lines = [
                "---",
                f"capitulo: {ch_num}",
                f"volumen: {vol_num}",
                f'titulo: "{clean_title}"',
                'obra: "Shadow Slave"',
                'autor: "Guiltythree"',
                "tags:",
                "  - shadow-slave",
                "  - capitulo",
                f"  - volumen/{vol_num:02d}",
                f"anterior: {prev_link}",
                f'siguiente: "{next_link}"',
                "---",
                "",
                f"# {clean_title}",
                "",
            ]
            for p in paragraphs:
                md_lines.append(p)
                md_lines.append("")

            md_lines.append("---")
            nav = []
            if ch_num > 1:
                nav.append(f"[[Capitulo-{ch_num-1:04d}|⏮ Capítulo {ch_num-1}]]")
            nav.append(f"[[Capitulo-{ch_num+1:04d}|Capítulo {ch_num+1} ⏭]]")
            md_lines.append(" | ".join(nav))
            md_lines.append("")

            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(md_lines))

            extracted_count += 1

    print(f"[OK] Volume {vol_num:02d} processed: {extracted_count} chapters saved in {vol_folder_name}/")


def main():
    os.makedirs(DEFAULT_VAULT_DIR, exist_ok=True)
    if not os.path.exists(DEFAULT_RAW_DIR):
        print(f"[!] Raw data directory not found: {DEFAULT_RAW_DIR}")
        return

    epubs = sorted([os.path.join(DEFAULT_RAW_DIR, f) for f in os.listdir(DEFAULT_RAW_DIR) if f.lower().endswith(".epub")])
    if not epubs:
        print(f"[!] No .epub files found in {DEFAULT_RAW_DIR}")
        return

    print(f"=== Processing {len(epubs)} EPUB Volumes into Obsidian Vault ===")
    for ep in epubs:
        extract_epub(ep, DEFAULT_VAULT_DIR)

    print("\n[OK] All volumes extracted to the Vault.")


if __name__ == "__main__":
    main()

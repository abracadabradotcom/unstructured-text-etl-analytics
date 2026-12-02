"""Lexical corpus analytics script computing word counts and volume-level averages."""

import os
import re

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_VAULT_CHAPTERS = os.getenv("VAULT_CHAPTERS_DIR") or os.path.join(REPO_ROOT, "02_vault", "Capitulos")


def count_corpus_words(vault_dir: str, max_chapter: int = 2600):
    """Aggregate clean body word counts across chapter Markdown files, excluding YAML and wiki-links."""
    total_words = 0
    total_chapters = 0
    vol_stats = {}

    for root, _, files in os.walk(vault_dir):
        vol_name = os.path.basename(root)
        for fname in sorted(files):
            if fname.endswith(".md") and fname.startswith("Capitulo-"):
                ch_num = int(re.search(r"\d+", fname).group(0))
                if ch_num <= max_chapter:
                    fpath = os.path.join(root, fname)
                    with open(fpath, "r", encoding="utf-8") as fl:
                        content = fl.read()

                    if content.startswith("---"):
                        parts = content.split("---", 2)
                        body = parts[2] if len(parts) >= 3 else content
                    else:
                        body = content

                    body = re.sub(r"\[\[Capitulo-\d+.*?\]\]", "", body)
                    words = len(re.findall(r"\b\w+\b", body))
                    total_words += words
                    total_chapters += 1

                    if vol_name not in vol_stats:
                        vol_stats[vol_name] = {"words": 0, "chapters": 0}
                    vol_stats[vol_name]["words"] += words
                    vol_stats[vol_name]["chapters"] += 1

    return total_words, total_chapters, vol_stats


def main():
    if not os.path.exists(DEFAULT_VAULT_CHAPTERS):
        print(f"[!] Chapters directory not found: {DEFAULT_VAULT_CHAPTERS}")
        return

    total_words, total_chapters, vol_stats = count_corpus_words(DEFAULT_VAULT_CHAPTERS)
    print(f"TOTAL_WORDS: {total_words:,}")
    print(f"TOTAL_CHAPTERS: {total_chapters}")
    print(f"AVG_PER_CHAPTER: {total_words // total_chapters if total_chapters else 0}")
    print("\nBREAKDOWN BY VOLUME:")
    for v in sorted(vol_stats.keys()):
        data = vol_stats[v]
        avg = data["words"] // data["chapters"] if data["chapters"] else 0
        print(f"  {v}: {data['words']:,} words ({data['chapters']} chapters, avg: {avg} words/ch)")


if __name__ == "__main__":
    main()

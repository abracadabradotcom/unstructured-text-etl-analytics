# Novel Corpus to Obsidian Vault Pipeline

Python scripts I wrote to turn a 2,600-chapter web novel (*Shadow Slave*, ~3.19M words) from EPUB files and web pages into a structured Obsidian vault, then run word-count stats, regex lore extraction, and quick audio/video experiments on top of it.

Raw EPUBs (`01_raw/`), generated chapter notes (`02_vault/`), `.obsidian/`, and media outputs (`05_assets/`) are gitignored for copyright and repository size.

## What is in here

- `03_scripts/epub_to_vault.py` — parses multi-volume `.epub` archives, cleans HTML watermarks and encoding issues, splits chapters into `Volumen_01/`..`Volumen_09/`, and writes Markdown files with YAML frontmatter and `[[Capitulo-XXXX]]` navigation links.
- `03_scripts/download_chapters.py` — incremental web fetcher (`NOVEL_BASE_URL` via `.env`) that skips already-downloaded chapters and retries on HTTP `429`.
- `03_scripts/count_words.py` — walks all volume folders, strips YAML headers and wiki-links, and counts clean words per volume and per chapter.
- `03_scripts/lore_extractor.py` — regex scanner across all chapters to pull character, mechanic, and creature descriptions into linked Markdown notes.
- `03_scripts/generate_soundtrack.py` & `03_scripts/render_tiktok_edit.py` — small audio/video experiments using NumPy PCM WAV synthesis and FFmpeg (`1080x1920` vertical render with `drawtext` subtitles).
- `04_prompts/` — image-generation prompt templates (`prompts_master.md`, `30_estilos_saint.md`).

## Corpus stats (`count_words.py` output)

Running `count_words.py` over chapters 1–2,600 gives **3,192,696 clean narrative words** across 10 volume folders (average **1,227 words/chapter**):

| Folder | Chapters | Clean words | Avg / chapter |
|---|---:|---:|---:|
| `Volumen_01` | 95 | 138,407 | 1,456 |
| `Volumen_02` | 255 | 305,240 | 1,197 |
| `Volumen_03` | 250 | 307,723 | 1,230 |
| `Volumen_04` | 150 | 189,382 | 1,262 |
| `Volumen_05` | 310 | 363,828 | 1,173 |
| `Volumen_06` | 170 | 200,023 | 1,176 |
| `Volumen_07` | 360 | 436,203 | 1,211 |
| `Volumen_08` | 250 | 333,308 | 1,333 |
| `Volumen_09` | 136 | 169,897 | 1,249 |
| `Volumen_10_Mas` | 624 | 748,685 | 1,199 |
| **Total** | **2,600** | **3,192,696** | **1,227** |

## Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env
# Set NOVEL_BASE_URL (for HTTP fetching) and FFMPEG_FONT_FILE (for video rendering) if needed

python 03_scripts/epub_to_vault.py
python 03_scripts/download_chapters.py --start 1977 --end 2600
python 03_scripts/count_words.py
python 03_scripts/lore_extractor.py
```

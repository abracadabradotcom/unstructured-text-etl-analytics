# Unstructured Text ETL, Corpus Analytics & Automated Content Pipeline

An end-to-end Python data engineering and NLP analytics pipeline that ingests, normalizes, indexes, and analyzes multi-million-word unstructured text corpora from heterogeneous sources (multi-volume EPUB archives and incremental HTTP pages), loading them into a structured Markdown knowledge graph (Obsidian Vault) with automated lexical analytics, regex-based entity extraction, and programmatic audio/video prototyping.

Benchmarked on a **2,600-chapter / 3.19M-word** serialized dark-fantasy corpus (*Shadow Slave*).

---

## Overview & Problem Statement

Long-running serialized texts and multi-volume document collections present common unstructured data challenges:
- **Heterogeneous Ingestion:** Early volumes arrive as packaged `.epub` archives while later chapters require incremental HTTP scraping with rate-limit resilience.
- **Noisy Markup & Encoding Drift:** Raw HTML contains site watermarks, broken UTF-8/CP1252 mojibake punctuation, and inconsistent heading structures.
- **Queryability & Feature Extraction:** Searching across >3M words or tracking entity descriptions across thousands of files requires deterministic partitioning, clean metadata schemas (YAML frontmatter), and automated regex extraction.

This pipeline solves those bottlenecks by transforming raw text sources into an indexed, graph-linked Markdown warehouse ready for corpus analytics, entity dossier generation, and downstream creative automation.

---

## Tech Stack

| Layer | Tools & Libraries |
| :--- | :--- |
| **Core Language** | Python 3 |
| **Ingestion & Parsing** | `ebooklib`, `BeautifulSoup4`, `lxml`, `requests` |
| **Text Mining & Analytics** | `re` (regex), `os` / recursive filesystem traversal |
| **Configuration & Hygiene** | `python-dotenv`, `.env` / `.gitignore` separation |
| **Knowledge Warehouse** | Markdown + YAML Frontmatter + Obsidian Wiki-links |
| **Media Prototyping** | `numpy`, `wave` (DSP synthesis), `FFmpeg` (9:16 video compositing) |

---

## Architecture & Workflow

```mermaid
flowchart LR
    A[EPUB Archives<br/>01_raw/] --> B[epub_to_vault.py<br/>HTML Cleaning & Partitioning]
    C[HTTP Source<br/>NOVEL_BASE_URL] --> D[download_chapters.py<br/>Idempotent Fetch + Backoff]
    B --> E[(Structured Markdown Vault<br/>YAML + Wiki-links)]
    D --> E
    E --> F[count_words.py<br/>Corpus & Volume Metrics]
    E --> G[lore_extractor.py<br/>Regex Entity & Attribute Mining]
    G --> H[Prompt Engineering Library<br/>04_prompts/]
    H --> I[generate_soundtrack.py +<br/>render_tiktok_edit.py]
```

### Pipeline Stages

1. **Batch EPUB Extraction (`03_scripts/epub_to_vault.py`):**
   - Parses multi-volume `.epub` files, strips non-content frontmatter/ToC fragments, normalizes encoding artifacts, and writes volume-partitioned Markdown notes (`Volumen_01/` .. `Volumen_09/`) with YAML schemas and bidirectional navigation links (`[[Capitulo-XXXX]]`).
2. **Resilient Incremental Ingestion (`03_scripts/download_chapters.py`):**
   - Idempotently skips already-ingested chapters, extracts clean paragraph payloads via BeautifulSoup/lxml, and handles HTTP `429` rate limits using exponential backoff. Target endpoints are parameterized via `NOVEL_BASE_URL` in `.env`.
3. **Lexical Corpus Analytics (`03_scripts/count_words.py`):**
   - Recursively walks volume partitions, strips YAML headers and internal wiki-link syntax to isolate pure narrative body text, and computes corpus-wide and per-volume word counts and chapter-length distributions.
4. **Regex Entity & Descriptor Extraction (`03_scripts/lore_extractor.py`):**
   - Scans nested chapter directories using combined entity-keyword and descriptive-trigger regex rules to compile structured entity reference notes (characters, mechanics, creatures) linked back to source chapters.
5. **Prompt Engineering & Media Prototyping (`04_prompts/`, `03_scripts/generate_soundtrack.py`, `03_scripts/render_tiktok_edit.py`):**
   - Documents structured visual prompt engineering methodologies grounded in extracted textual attributes (`04_prompts/`), alongside NumPy procedural audio synthesis (16-bit PCM WAV) and automated FFmpeg vertical (`1080x1920`) video rendering with kinetic `drawtext` subtitles.

---

## Repository Structure

| Path | Tracked in Git | Description |
| :--- | :--- | :--- |
| `03_scripts/` | Yes | Production Python ETL, analytics, regex mining, and media scripts |
| `04_prompts/` | Yes | Structured visual prompt frameworks and style taxonomy |
| `.env.example` | Yes | Environment variable template (URLs, directory overrides, font path) |
| `requirements.txt` | Yes | Pinned Python dependencies |
| `.gitignore` | Yes | Excludes secrets, raw datasets, copyrighted text, and binary media |
| `01_raw/` | **No (Ignored)** | Raw `.epub` source archives |
| `02_vault/` | **No (Ignored)** | Parsed Markdown chapters and generated Obsidian vault |
| `05_assets/` | **No (Ignored)** | Generated images, WAV/MP3 audio stems, and MP4 video renders |
| `.obsidian/` | **No (Ignored)** | Local Obsidian workspace UI state |

---

## Key Results & Corpus Metrics

Executing `count_words.py` across the full ingested dataset (Chapters 1–2,600, excluding YAML metadata and navigation links) yields:

- **Total Chapters Processed:** `2,600` across 10 volume partitions
- **Total Clean Narrative Words:** `3,192,696`
- **Global Mean Chapter Length:** `1,227` words/chapter (volume averages range from `1,173` in Volume 05 to `1,456` in Volume 01)

| Partition | Chapters | Clean Word Count | Avg. Words / Chapter |
| :--- | ---: | ---: | ---: |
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

---

## Quickstart

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Configure environment variables
cp .env.example .env
# Edit .env to set NOVEL_BASE_URL (if using HTTP ingestion) and FFMPEG_FONT_FILE (if rendering video)

# 3. Extract EPUB archives placed in 01_raw/
python 03_scripts/epub_to_vault.py

# 4. (Optional) Incrementally ingest additional web chapters
python 03_scripts/download_chapters.py --start 1977 --end 2600

# 5. Run lexical corpus metrics & regex entity extraction
python 03_scripts/count_words.py
python 03_scripts/lore_extractor.py
```

---

## Data Privacy & Copyright Notice

> **Note:** Raw EPUB source archives (`01_raw/`), full-text parsed Markdown chapters (`02_vault/`), local Obsidian workspace configuration (`.obsidian/`), and generated binary audio/video/image outputs (`05_assets/`) are **intentionally omitted** from this public repository via `.gitignore` to respect copyright, data privacy, and Git repository hygiene. Only the ETL/analytics source code, prompt engineering documentation, and reproducible methodology are published here.

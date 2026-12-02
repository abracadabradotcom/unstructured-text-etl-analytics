"""Regex-based entity and visual descriptor extractor across nested Markdown chapter volumes."""

import os
import re

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_DIR = os.getenv("VAULT_DIR") or os.path.join(REPO_ROOT, "02_vault")
CAPITULOS_DIR = os.path.join(VAULT_DIR, "Capitulos")
PERSONAJES_DIR = os.path.join(VAULT_DIR, "Personajes")
LORE_DIR = os.path.join(VAULT_DIR, "Lore")

TARGETS = {
    "Sunny (Lost from Light)": {
        "keywords": [r"\bSunny\b", r"\bSunless\b", r"\bfrail\b", r"\bpale\b", r"\bonyx\b", r"\bshadow\b"],
        "folder": PERSONAJES_DIR,
        "type": "Personaje",
        "tags": ["personaje", "protagonista", "shadow-slave"],
    },
    "El Spell del Hechizo (Nightmare Spell)": {
        "keywords": [r"\bSpell\b", r"\bNightmare Spell\b", r"\bFirst Nightmare\b"],
        "folder": LORE_DIR,
        "type": "Mecanica",
        "tags": ["lore", "sistema", "spell"],
    },
    "Mountain King (Tirano)": {
        "keywords": [r"\bMountain King\b", r"\btyrant\b", r"\bmonster\b", r"\bbeast\b"],
        "folder": LORE_DIR,
        "type": "Criatura",
        "tags": ["lore", "criatura", "pesadilla"],
    },
}

DESCRIPTIVE_TRIGGERS = [
    r"look(s|ed|ing)?",
    r"pale",
    r"dark",
    r"eyes",
    r"hair",
    r"wore|wearing|clothes",
    r"tall|short|thin|frail",
    r"armor|blade|sword",
    r"face|skin",
    r"silhouette|shadow",
]


def collect_chapter_files(chapters_root: str) -> list[tuple[str, str]]:
    """Recursively collect and deterministically sort all Markdown chapter files."""
    collected = []
    for root, _, files in os.walk(chapters_root):
        for fname in files:
            if fname.endswith(".md"):
                collected.append((fname, os.path.join(root, fname)))
    collected.sort(key=lambda item: item[0])
    return collected


def scan_chapters():
    """Scan all chapter notes and compile entity-specific visual reference dossiers."""
    if not os.path.exists(CAPITULOS_DIR):
        print(f"[!] Chapters directory does not exist: {CAPITULOS_DIR}")
        return

    chapter_files = collect_chapter_files(CAPITULOS_DIR)
    if not chapter_files:
        print("[!] No chapter Markdown files found in the Vault.")
        return

    print(f"[*] Analyzing {len(chapter_files)} chapters for visual intelligence and lore...")

    results = {target: [] for target in TARGETS}

    for fname, ch_path in chapter_files:
        ch_name = fname.replace(".md", "")
        with open(ch_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for idx, line in enumerate(lines):
            line_str = line.strip()
            if not line_str or line_str.startswith("---") or line_str.startswith("#"):
                continue

            for target, config in TARGETS.items():
                matches_target = any(re.search(kw, line_str, re.IGNORECASE) for kw in config["keywords"])
                if matches_target:
                    has_desc = any(re.search(trig, line_str, re.IGNORECASE) for trig in DESCRIPTIVE_TRIGGERS)
                    if has_desc and len(line_str) > 40:
                        results[target].append(
                            {
                                "chapter": ch_name,
                                "line_num": idx + 1,
                                "text": line_str,
                            }
                        )

    for target, matches in results.items():
        if not matches:
            continue
        cfg = TARGETS[target]
        out_folder = cfg["folder"]
        os.makedirs(out_folder, exist_ok=True)
        safe_name = re.sub(r'[\\/*?:"<>|]', "", target)
        note_path = os.path.join(out_folder, f"{safe_name}.md")

        content = [
            "---",
            f'nombre: "{target}"',
            f'tipo: "{cfg["type"]}"',
            "tags:",
        ]
        for t in cfg["tags"]:
            content.append(f"  - {t}")
        content.extend(
            [
                "---",
                "",
                f"# Base de Inteligencia: {target}",
                "",
                "## 📝 Descripciones Visuales Extraídas del Texto",
                "",
            ]
        )

        for m in matches[:15]:
            content.append(f'> "{m["text"]}"')
            content.append(f"— *Fuente: [[{m['chapter']}]]*")
            content.append("")

        content.extend(
            [
                "## 🎨 Generador de Prompts de Arte (Fase 3)",
                "",
                "### Preset Dark Fantasy / Webnovel Manhwa Style:",
                "```text",
                f"Concept art of {target} from Shadow Slave, dark fantasy atmospheric lighting, highly detailed webtoon aesthetic, sharp contrast, cinematic composition, ominous shadows, octane render 8k --ar 16:9 --stylize 250",
                "```",
                "",
                "---",
                "*Ficha generada automaticamente por la Operacion Shadow Slave.*",
            ]
        )

        with open(note_path, "w", encoding="utf-8") as f:
            f.write("\n".join(content))

        print(f"[OK] Created note: {os.path.basename(note_path)} with {len(matches)} extracted quotes.")


if __name__ == "__main__":
    scan_chapters()

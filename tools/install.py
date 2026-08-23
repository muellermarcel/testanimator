#!/usr/bin/env python3
"""Kopiert dist/MotionType.drfx an die Resolve-Templates-/Fuses-Pfade (ANFORDERUNGEN §6).

    python3 tools/install.py            # installiert
    python3 tools/install.py --dry-run  # zeigt nur, wohin kopiert wuerde

Nur Python-Standardbibliothek. WICHTIG (CLAUDE.md): Nach diesem Skript muss Resolve
NEU GESTARTET werden -- Templates werden nur beim Start eingelesen.

Sicher (direkt aus ANFORDERUNGEN.md §6 uebernommen):
  - Edit/Titles/*.setting  -> .../Fusion/Templates/Edit/Titles/
  - Fuses/*.fuse           -> .../Fusion/Fuses/          ("liegen analog", Doku-Zitat)

UNBESTAETIGT (Platzierung des Fusion-Page-Macros ist in ANFORDERUNGEN.md nicht
festgelegt, "Fusion/MotionType.setting" nennt nur einen Ordnernamen INNERHALB des
.drfx, keinen Zielpfad; siehe docs/spikes/S3-fuse-und-macro-ablage.md):
  - Fusion/*.setting       -> .../Fusion/Macros/  (Vermutung, in Resolve pruefen)
"""
from __future__ import annotations

import argparse
import os
import platform
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DRFX_PATH = REPO_ROOT / "dist" / "MotionType.drfx"


class InstallError(Exception):
    pass


def fusion_root() -> Path:
    system = platform.system()
    if system == "Linux":
        return Path.home() / ".local/share/DaVinciResolve/Fusion"
    if system == "Windows":
        appdata = os.environ.get("APPDATA")
        if not appdata:
            raise InstallError("Umgebungsvariable APPDATA nicht gesetzt")
        return Path(appdata) / "Blackmagic Design/DaVinci Resolve/Support/Fusion"
    if system == "Darwin":
        return Path.home() / "Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion"
    raise InstallError(f"unbekanntes Betriebssystem: {system!r}")


def target_paths(root: Path) -> dict:
    return {
        "titles": root / "Templates" / "Edit" / "Titles",
        "fuses": root / "Fuses",
        "macros": root / "Macros",
    }


def install(dry_run: bool = False) -> None:
    if not DRFX_PATH.exists():
        raise InstallError(f"{DRFX_PATH} fehlt -- erst 'python3 tools/build.py' ausfuehren")

    root = fusion_root()
    paths = target_paths(root)
    print(f"Betriebssystem: {platform.system()}")
    print(f"Fusion-Verzeichnis: {root}")

    plan: list[tuple[str, Path, str]] = []
    with zipfile.ZipFile(DRFX_PATH) as zf:
        for member in zf.namelist():
            if member.startswith("Edit/Titles/") and member.endswith(".setting"):
                plan.append((member, paths["titles"] / Path(member).name, "sicher"))
            elif member.startswith("Fuses/") and member.endswith(".fuse"):
                plan.append((member, paths["fuses"] / Path(member).name, "sicher"))
            elif member.startswith("Fusion/") and member.endswith(".setting"):
                plan.append((member, paths["macros"] / Path(member).name, "UNBESTAETIGT"))

        for member, dest, confidence in plan:
            print(f"  [{confidence}] {member} -> {dest}")
            if dry_run:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(zf.read(member))

    if dry_run:
        print("\n(--dry-run: nichts kopiert)")
    else:
        print(f"\n{len(plan)} Datei(en) installiert. Resolve jetzt NEU STARTEN (Templates laden nur beim Start).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="nur anzeigen, nicht kopieren")
    args = parser.parse_args()
    try:
        install(dry_run=args.dry_run)
    except InstallError as exc:
        print(f"install.py: FEHLER: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

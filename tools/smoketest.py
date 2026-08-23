#!/usr/bin/env python3
"""Smoke-Test ueber Resolves Python-Scripting-API (ANFORDERUNGEN §8 Ebene 2).

    python3 tools/smoketest.py

WICHTIG (CLAUDE.md Regel 1): Ich (Claude Code) habe in dieser Umgebung KEIN Resolve zur
Verfuegung und konnte dieses Skript nicht gegen eine echte Instanz laufen lassen. Der
Verbindungsaufbau (Zeilen bis "resolve = ...") ist aus Blackmagics eigener README unter
/opt/resolve/Developer/Scripting/README.txt bekannt und mit hoher Sicherheit korrekt.
Alles danach -- insbesondere WIE ein Fusion-Titel-Template per Skript auf eine Timeline
kommt und wie man seine InstanceInputs setzt -- ist NICHT verifiziert. Jeder Schritt ist
einzeln try/except-abgesichert und meldet PASS/FAIL/UNKNOWN, statt bei der ersten falschen
Vermutung abzubrechen. Ziel dieses ersten Laufs ist ausdruecklich auch, per Fehlermeldung
herauszufinden, welche Methoden es wirklich gibt (siehe die "verfuegbare *Insert*-Methoden"-
Diagnose unten) -- das ist Grundlagenarbeit fuer S1/S2, kein fertiger Test.

Muss auf der Referenzmaschine (Fedora, Resolve 21 Studio) mit laufendem Resolve ausgefuehrt
werden. "External scripting using" muss in Resolve unter
Preferences > System > General auf "Local" oder "Network" stehen.
"""
from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DRFX_MACRO_NAME = "MotionType"
TEST_PROJECT_NAME = "MotionType-Smoketest"


def _candidate_module_paths() -> list[str]:
    system = platform.system()
    if system == "Linux":
        return ["/opt/resolve/Developer/Scripting/Modules"]
    if system == "Darwin":
        return ["/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules"]
    if system == "Windows":
        pf = os.environ.get("PROGRAMDATA", r"C:\ProgramData")
        return [pf + r"\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules"]
    return []


def connect():
    """Quelle: /opt/resolve/Developer/Scripting/README.txt (Blackmagic, Standard-Bootstrap)."""
    for path in _candidate_module_paths():
        if path not in sys.path and os.path.isdir(path):
            sys.path.append(path)
    try:
        import DaVinciResolveScript as dvr_script
    except ImportError as exc:
        raise RuntimeError(
            "DaVinciResolveScript nicht importierbar. Laeuft Resolve? Ist "
            "Preferences > System > General > External scripting using != 'None'? "
            f"sys.path enthaelt: {_candidate_module_paths()}"
        ) from exc
    resolve = dvr_script.scriptapp("Resolve")
    if resolve is None:
        raise RuntimeError("scriptapp('Resolve') gab None zurueck -- Resolve laeuft nicht oder Scripting ist aus")
    return resolve


def report(label: str, ok: bool, detail: str = "") -> bool:
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {label}" + (f" -- {detail}" if detail else ""))
    return ok


def main() -> int:
    try:
        resolve = connect()
    except RuntimeError as exc:
        report("Verbindung zu Resolve", False, str(exc))
        return 1
    report("Verbindung zu Resolve", True, str(resolve.GetVersionString()))

    pm = resolve.GetProjectManager()
    if pm is None:
        return 1 if not report("ProjectManager", False) else 0
    report("ProjectManager", True)

    project = pm.LoadProject(TEST_PROJECT_NAME) or pm.CreateProject(TEST_PROJECT_NAME)
    if not report("Testprojekt oeffnen/anlegen", project is not None, TEST_PROJECT_NAME):
        return 1

    media_pool = project.GetMediaPool()
    timeline = media_pool.CreateEmptyTimeline("MotionType-Smoketest-Timeline")
    if not report("Leere Timeline anlegen", timeline is not None):
        return 1

    # --- Ab hier unverifiziert (siehe Modul-Docstring) ---------------------------------
    insert_ok = False
    for method_name in ("InsertFusionTitleIntoTimeline", "InsertFusionGeneratorIntoTimeline", "InsertTitleIntoTimeline"):
        method = getattr(timeline, method_name, None)
        if method is None:
            continue
        try:
            item = method(DRFX_MACRO_NAME)
        except Exception as exc:  # Methode existiert, Aufruf schlaegt aber fehl -- interessant fuer S1/S2
            report(f"timeline.{method_name}('{DRFX_MACRO_NAME}')", False, repr(exc))
            continue
        if item:
            report(f"timeline.{method_name}('{DRFX_MACRO_NAME}')", True)
            insert_ok = True
            break
        report(f"timeline.{method_name}('{DRFX_MACRO_NAME}')", False, "Rueckgabe war leer/False")

    if not insert_ok:
        candidates = sorted(m for m in dir(timeline) if "insert" in m.lower() or "title" in m.lower() or "generator" in m.lower())
        print("  Verfuegbare *Insert*/*Title*/*Generator*-Methoden auf Timeline-Objekt "
              f"(fuer S1/S2-Recherche): {candidates}")
        print("Smoke-Test unvollstaendig -- siehe docs/spikes/. Bitte Ausgabe oben an Claude zurueckmelden.")
        return 1

    print("MotionType-Titel liegt auf der Timeline. Parameter setzen und Frame rendern ist "
          "der naechste Schritt, sobald diese Zeile jemals erreicht wurde -- noch nicht implementiert.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

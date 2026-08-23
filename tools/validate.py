#!/usr/bin/env python3
"""Statische Pruefung des erzeugten .setting (CLAUDE.md Regel 4 / ANFORDERUNGEN §8 Ebene 1).

    python3 tools/build.py && python3 tools/validate.py

Prueft, unabhaengig von build.py's eigener Logik, direkt am erzeugten Text:

  1. Syntax  -- das .setting parst ueberhaupt (tools/lib/fusiontable.py)
  2. Referenzen -- jedes InstanceInput.SourceOp zeigt auf einen Node, der in der
     inneren Tools-Tabelle existiert, und Source ist dort tatsaechlich als Input deklariert
  3. Keine doppelten InstanceInput-Namen
  4. N7 -- jeder Node-Name (aeusseres Macro + alle inneren Tools) beginnt mit MT_
  5. N4 -- Namensstabilitaet: kein Name, der in einem frueheren Build vorkam, fehlt jetzt
     (nur Anhaengen erlaubt). Der Ledger liegt unter tools/state/instance_input_names.json
     und wird bei Erfolg um neue Namen erweitert (nie gekuerzt).

Exit-Code 0 = alles ok, 1 = mind. ein Fehler. Rennt in Sekunden, siehe CLAUDE.md.
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.fusiontable import FusionTableError, LuaTable, loads  # noqa: E402

DRFX_PATH = REPO_ROOT / "dist" / "MotionType.drfx"
LEDGER_PATH = REPO_ROOT / "tools" / "state" / "instance_input_names.json"


class ValidationErrors(list):
    def add(self, msg: str) -> None:
        self.append(msg)


def load_ledger() -> list[str]:
    if not LEDGER_PATH.exists():
        return []
    return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))


def save_ledger(names: list[str]) -> None:
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(sorted(names), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate_setting(text: str, errors: ValidationErrors) -> list[str]:
    try:
        root = loads(text)
    except FusionTableError as exc:
        errors.add(f"Syntaxfehler: {exc}")
        return []

    tools = root.get("Tools")
    if not isinstance(tools, LuaTable) or not tools.items:
        errors.add("kein 'Tools'-Block auf oberster Ebene gefunden")
        return []

    all_node_names: list[str] = []
    collected_input_names: list[str] = []

    for group_name, group in tools.items:
        all_node_names.append(group_name)
        if not isinstance(group, LuaTable) or group.ctor != "GroupOperator":
            errors.add(f"'{group_name}': erwartet GroupOperator, gefunden {getattr(group, 'ctor', type(group))}")
            continue

        inner_tools = group.get("Tools")
        inner_names = set()
        inner_inputs_by_node: dict[str, set[str]] = {}
        if isinstance(inner_tools, LuaTable):
            for inner_name, inner_tool in inner_tools.items:
                all_node_names.append(inner_name)
                inner_names.add(inner_name)
                inputs_block = inner_tool.get("Inputs") if isinstance(inner_tool, LuaTable) else None
                inner_inputs_by_node[inner_name] = set(inputs_block.keys()) if isinstance(inputs_block, LuaTable) else set()
        else:
            errors.add(f"'{group_name}': kein inneres 'Tools' gefunden")

        instance_inputs = group.get("Inputs")
        seen_names = set()
        if isinstance(instance_inputs, LuaTable):
            for input_name, input_def in instance_inputs.items:
                collected_input_names.append(input_name)
                if input_name in seen_names:
                    errors.add(f"'{input_name}': InstanceInput-Name doppelt vergeben")
                seen_names.add(input_name)
                if not isinstance(input_def, LuaTable):
                    errors.add(f"'{input_name}': InstanceInput ist keine Tabelle")
                    continue
                source_op = input_def.get("SourceOp")
                source = input_def.get("Source")
                if source_op not in inner_names:
                    errors.add(f"'{input_name}': SourceOp '{source_op}' existiert nicht in Tools")
                    continue
                if source not in inner_inputs_by_node.get(source_op, set()):
                    errors.add(
                        f"'{input_name}': Source '{source}' ist auf '{source_op}' nicht als Input deklariert"
                    )

    for name in all_node_names:
        if not name.startswith("MT_"):
            errors.add(f"N7 verletzt: Node-Name '{name}' beginnt nicht mit MT_")

    return collected_input_names


def check_name_stability(current_names: list[str], errors: ValidationErrors) -> None:
    ledger = load_ledger()
    missing = [n for n in ledger if n not in current_names]
    for name in missing:
        errors.add(f"N4 verletzt: InstanceInput '{name}' war im Ledger, fehlt jetzt (nur Anhaengen erlaubt!)")


def main() -> int:
    if not DRFX_PATH.exists():
        print(f"validate.py: {DRFX_PATH} fehlt -- erst 'python3 tools/build.py' ausfuehren", file=sys.stderr)
        return 1

    errors = ValidationErrors()
    with zipfile.ZipFile(DRFX_PATH) as zf:
        setting_files = [n for n in zf.namelist() if n.endswith(".setting")]
        if not setting_files:
            errors.add("keine .setting-Datei im .drfx gefunden")
        all_current_names: set[str] = set()
        for name in setting_files:
            text = zf.read(name).decode("utf-8")
            names = validate_setting(text, errors)
            all_current_names.update(names)

    check_name_stability(sorted(all_current_names), errors)

    if errors:
        print(f"validate.py: {len(errors)} Fehler:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    ledger_before = set(load_ledger())
    new_names = sorted(all_current_names - ledger_before)
    save_ledger(sorted(all_current_names | ledger_before))
    print(f"validate.py: OK ({len(all_current_names)} InstanceInputs geprueft, {len(setting_files)} .setting-Dateien)")
    if new_names:
        print(f"  neu im Ledger: {', '.join(new_names)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

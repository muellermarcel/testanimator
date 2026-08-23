#!/usr/bin/env python3
"""Baut dist/MotionType.drfx aus src/macro/controls.yaml.

    python3 tools/build.py

Nur Python-Standardbibliothek (CLAUDE.md Regel 5). Siehe CLAUDE.md Regel 3: die erzeugten
.setting-Dateien werden nie von Hand editiert -- immer controls.yaml aendern und neu bauen.

STATUS M0: Es gibt noch keine Follower-/Stagger-Engine (die haengt an den unbeantworteten
Spikes S1/S2, siehe docs/spikes/). Dieses Skript baut bewusst nur ein winziges Platzhalter-
Macro mit drei gut dokumentierten TextPlus-Basisparametern (StyledText, Font, Size), um die
Kette controls.yaml -> .setting -> .drfx -> Resolve-Installation einmal komplett und mit
etwas Kleinem durchzuspielen. Das Macro-Format selbst (GroupOperator/InstanceInput/
UserControls) ist NICHT verifiziert -- siehe docs/spikes/S0-macro-format.md.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import yamlmini  # noqa: E402
from lib.fusiontable import LuaTable, dumps  # noqa: E402

CONTROLS_YAML = REPO_ROOT / "src" / "macro" / "controls.yaml"
DIST_DIR = REPO_ROOT / "dist"

# Fusion-Datentyp -> Standard-Widget (UserControls INPID_InputControl), ueberschreibbar
# per "widget:" in controls.yaml (siehe MT_Font). "SliderControl" statt "Slider" korrigiert
# nach Testrunde 1 -- ohne das "Control"-Suffix rendert Resolve das Feld kommentarlos gar
# nicht (CLAUDE.md Regel 1: erfundener Name erzeugt keinen Fehler, nur ein leeres Feld).
_DEFAULT_WIDGET = {
    "Text": "TextEditControl",
    "Number": "SliderControl",
}


class BuildError(Exception):
    pass


def load_controls(path: Path) -> dict:
    if not path.exists():
        raise BuildError(f"{path} fehlt")
    data = yamlmini.load_file(path)
    for required in ("macro_name", "node_id", "core_node", "core_tool", "controls"):
        if required not in data:
            raise BuildError(f"controls.yaml: Pflichtfeld '{required}' fehlt")
    seen_names = set()
    for ctrl in data["controls"]:
        for required in ("name", "label", "page", "source", "datatype", "default"):
            if required not in ctrl:
                raise BuildError(f"controls.yaml: Control {ctrl!r} fehlt Feld '{required}'")
        if not ctrl["name"].startswith("MT_"):
            raise BuildError(f"controls.yaml: Control-Name '{ctrl['name']}' muss mit MT_ beginnen (CLAUDE.md Regel 6)")
        if ctrl["name"] in seen_names:
            raise BuildError(f"controls.yaml: Control-Name '{ctrl['name']}' ist doppelt definiert")
        seen_names.add(ctrl["name"])
        if ctrl["datatype"] not in _DEFAULT_WIDGET:
            raise BuildError(f"controls.yaml: unbekannter datatype '{ctrl['datatype']}' bei {ctrl['name']}")
    if not data["node_id"].startswith("MT_"):
        raise BuildError(f"controls.yaml: node_id '{data['node_id']}' muss mit MT_ beginnen (CLAUDE.md Regel 6)")
    if not data["core_node"].startswith("MT_"):
        raise BuildError(f"controls.yaml: core_node '{data['core_node']}' muss mit MT_ beginnen (CLAUDE.md Regel 6)")
    return data


def build_macro_table(data: dict) -> LuaTable:
    core_node = data["core_node"]
    controls = data["controls"]

    inner_inputs = LuaTable()
    for ctrl in controls:
        inner_inputs.set(ctrl["source"], LuaTable(ctor="Input").set("Value", ctrl["default"]))
    inner_tool = LuaTable(ctor=data["core_tool"]).set("Inputs", inner_inputs)

    inner_tools = LuaTable(ctor="ordered", call=True).set(core_node, inner_tool)

    group_inputs = LuaTable(ctor="ordered", call=True)
    for ctrl in controls:
        group_inputs.set(
            ctrl["name"],
            LuaTable(ctor="InstanceInput").set("SourceOp", core_node).set("Source", ctrl["source"]),
        )

    user_controls = LuaTable(ctor="ordered", call=True)
    for ctrl in controls:
        entry = LuaTable()
        entry.set("LINKID_DataType", ctrl["datatype"])
        entry.set("LINKS_Name", ctrl["label"])
        widget = ctrl.get("widget") or _DEFAULT_WIDGET[ctrl["datatype"]]
        entry.set("INPID_InputControl", widget)
        entry.set("ICS_ControlPage", ctrl["page"])
        entry.set("INP_Default", ctrl["default"])
        if "min" in ctrl:
            entry.set("INP_MinScale", ctrl["min"])
        if "max" in ctrl:
            entry.set("INP_MaxScale", ctrl["max"])
        user_controls.set(ctrl["name"], entry)

    group_outputs = LuaTable().set(
        "MainOutput1",
        LuaTable(ctor="InstanceOutput").set("SourceOp", core_node).set("Source", "Output"),
    )

    group = LuaTable(ctor="GroupOperator")
    group.set("CtrlWZoom", False)
    group.set("Inputs", group_inputs)
    group.set("Outputs", group_outputs)
    group.set("UserControls", user_controls)
    group.set("Tools", inner_tools)

    root = LuaTable()
    root.set("Tools", LuaTable(ctor="ordered", call=True).set(data["node_id"], group))
    return root


def render_setting(data: dict) -> str:
    header = (
        "-- MotionType -- generiert von tools/build.py, NICHT von Hand editieren.\n"
        "-- Quelle: src/macro/controls.yaml -- siehe CLAUDE.md Regel 3.\n"
    )
    return header + dumps(build_macro_table(data)) + "\n"


def build(controls_path: Path = CONTROLS_YAML, dist_dir: Path = DIST_DIR) -> Path:
    data = load_controls(controls_path)
    setting_text = render_setting(data)

    dist_dir.mkdir(parents=True, exist_ok=True)
    drfx_path = dist_dir / f"{data['macro_name']}.drfx"

    with zipfile.ZipFile(drfx_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"Edit/Titles/{data['macro_name']}.setting", setting_text)
        zf.writestr(f"Fusion/{data['macro_name']}.setting", setting_text)

    names = [ctrl["name"] for ctrl in data["controls"]]
    print(f"gebaut: {drfx_path.relative_to(REPO_ROOT)}")
    print(f"InstanceInputs ({len(names)}): {', '.join(names)}")
    return drfx_path


def main() -> int:
    try:
        build()
    except BuildError as exc:
        print(f"build.py: FEHLER: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

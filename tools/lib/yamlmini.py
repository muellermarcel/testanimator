"""Minimal YAML-subset parser, stdlib only (no PyYAML — see CLAUDE.md Regel 5).

ANFORDERUNGEN.md nennt `controls.yaml` als Quelle der Wahrheit, aber die Python-
Standardbibliothek hat kein YAML-Modul und dieses Projekt darf keine PyPI-Pakete
installieren. Statt vollem YAML wird hier ein bewusst eingeschränktes Subset unterstuetzt:

- Nur Leerzeichen zur Einrueckung (keine Tabs)
- Block-Mappings:  key: value  /  key: (gefolgt von eingerueckten Zeilen)
- Block-Sequenzen: "- value"  /  "- key: value" (gefolgt von weiteren Keys der Zeile
  auf derselben Einrueckung wie der erste Key -> Sequenz von Mappings)
- Skalare: "gequotet" oder 'gequotet', true/false, null/~, int, float, sonst roher String
- Kommentare: eine ganze Zeile beginnend mit '#', oder ' # ...' am Zeilenende ausserhalb
  von Anfuehrungszeichen

Nicht unterstuetzt: Anker/Referenzen, Flow-Style (`{a: 1}`, `[1, 2]`), Multiline-Strings,
Tags. Wird in controls.yaml nichts davon gebraucht, reicht das.
"""
from __future__ import annotations


class YamlMiniError(ValueError):
    pass


def parse(text: str):
    lines = _preprocess(text)
    if not lines:
        return None
    pos = [0]
    indent = lines[0][0]
    value = _parse_block(lines, pos, indent)
    if pos[0] != len(lines):
        _, _, lineno = lines[pos[0]]
        raise YamlMiniError(f"Zeile {lineno}: unerwartete Einrueckung")
    return value


def load_file(path) -> object:
    with open(path, "r", encoding="utf-8") as fh:
        return parse(fh.read())


def _preprocess(text: str):
    out = []
    for i, raw in enumerate(text.splitlines(), start=1):
        if "\t" in raw[: len(raw) - len(raw.lstrip(" \t"))]:
            raise YamlMiniError(f"Zeile {i}: Tabs zur Einrueckung sind nicht erlaubt")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        content = _strip_inline_comment(raw)
        indent = len(content) - len(content.lstrip(" "))
        content = content.strip()
        if not content:
            continue
        out.append((indent, content, i))
    return out


def _strip_inline_comment(raw: str) -> str:
    in_quote = None
    for idx, ch in enumerate(raw):
        if in_quote:
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ("'", '"'):
            in_quote = ch
        elif ch == "#" and (idx == 0 or raw[idx - 1].isspace()):
            return raw[:idx]
    return raw


def _parse_block(lines, pos, indent):
    if pos[0] >= len(lines):
        return None
    cur_indent, content, lineno = lines[pos[0]]
    if cur_indent != indent:
        raise YamlMiniError(f"Zeile {lineno}: Einrueckung passt nicht ({cur_indent} != {indent})")
    if content.startswith("- ") or content == "-":
        return _parse_sequence(lines, pos, indent)
    return _parse_mapping(lines, pos, indent)


def _parse_mapping(lines, pos, indent):
    result = {}
    while pos[0] < len(lines):
        cur_indent, content, lineno = lines[pos[0]]
        if cur_indent < indent:
            break
        if cur_indent > indent:
            raise YamlMiniError(f"Zeile {lineno}: unerwartete Einrueckung")
        if content.startswith("- ") or content == "-":
            break
        key, sep, rest = content.partition(":")
        if not sep:
            raise YamlMiniError(f"Zeile {lineno}: 'key: value' erwartet, bekam {content!r}")
        key = key.strip()
        rest = rest.strip()
        pos[0] += 1
        if rest == "":
            if pos[0] < len(lines) and lines[pos[0]][0] > indent:
                nested_indent = lines[pos[0]][0]
                result[key] = _parse_block(lines, pos, nested_indent)
            else:
                result[key] = None
        else:
            result[key] = _parse_scalar(rest)
    return result


def _parse_sequence(lines, pos, indent):
    result = []
    while pos[0] < len(lines):
        cur_indent, content, lineno = lines[pos[0]]
        if cur_indent != indent or not (content.startswith("- ") or content == "-"):
            break
        item_content = content[2:] if content.startswith("- ") else ""
        item_indent = indent + 2
        if not item_content:
            pos[0] += 1
            if pos[0] < len(lines) and lines[pos[0]][0] > indent:
                nested_indent = lines[pos[0]][0]
                result.append(_parse_block(lines, pos, nested_indent))
            else:
                result.append(None)
            continue
        key, sep, rest = item_content.partition(":")
        if sep and _looks_like_key(key):
            # "- key: value" startet ein Mapping; Zeile so umschreiben, dass
            # _parse_mapping ab item_indent normal weiterlesen kann.
            lines[pos[0]] = (item_indent, item_content, lineno)
            result.append(_parse_mapping(lines, pos, item_indent))
        else:
            result.append(_parse_scalar(item_content))
            pos[0] += 1
    return result


def _looks_like_key(candidate: str) -> bool:
    c = candidate.strip()
    return bool(c) and all(ch.isalnum() or ch in "_-" for ch in c)


def _parse_scalar(raw: str):
    s = raw.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    if s in ("null", "~", ""):
        return None
    if s == "true":
        return True
    if s == "false":
        return False
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return s

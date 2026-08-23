"""Reader/Writer fuer Fusions ".setting"-Format (Lua-aehnliche verschachtelte Tabellen).

WICHTIG (siehe CLAUDE.md Regel 1): Die *Struktur* dieses Formats (verschachtelte
`Name { key = value, ... }`-Bloecke, `ordered()`-Konstruktoren, Kommentare mit `--`)
ist aus zahlreichen oeffentlich einsehbaren Fusion-Macro-Exporten bekannt und gilt als
stabil. Welche *Parameternamen* innerhalb dieser Struktur existieren (z.B. ob ein
Follower-Parameter wirklich "SpreadWord" heisst), ist damit NICHT gesagt -- das ist
Gegenstand der Spikes in docs/spikes/. Dieses Modul kennt nur die Syntax, keine Semantik.

`dumps(LuaTable)` wird von build.py benutzt, um ein .setting zu erzeugen.
`loads(text)` wird von validate.py benutzt, um genau das erzeugte .setting wieder
einzulesen und gegen sich selbst zu pruefen (Referenzen, Duplikate, N4).
"""
from __future__ import annotations

from dataclasses import dataclass, field


class FusionTableError(ValueError):
    pass


@dataclass
class LuaTable:
    """Ctor ist z.B. "TextPlus", "Input", "ordered" (mit call=True) oder None fuer eine
    reine Tabelle ohne Konstruktoraufruf davor."""

    ctor: str | None = None
    call: bool = False  # True => Ctor wird als "Name()" vor der Tabelle geschrieben
    items: list = field(default_factory=list)  # Liste von (key_or_None, value)

    def set(self, key: str, value) -> "LuaTable":
        self.items.append((key, value))
        return self

    def add(self, value) -> "LuaTable":
        self.items.append((None, value))
        return self

    def get(self, key: str, default=None):
        for k, v in self.items:
            if k == key:
                return v
        return default

    def keys(self):
        return [k for k, _ in self.items if k is not None]


# ---------------------------------------------------------------------------
# Serialisierung (build.py)
# ---------------------------------------------------------------------------

_INDENT = "\t"


def dumps(value, level: int = 0) -> str:
    if isinstance(value, LuaTable):
        return _dump_table(value, level)
    return _dump_scalar(value)


def _dump_table(table: LuaTable, level: int) -> str:
    head = ""
    if table.ctor is not None:
        head = table.ctor + ("() " if table.call else " ")
    if not table.items:
        return f"{head}{{}}"
    lines = [f"{head}{{"]
    pad = _INDENT * (level + 1)
    for key, val in table.items:
        prefix = f"{key} = " if key is not None else ""
        rendered = dumps(val, level + 1)
        lines.append(f"{pad}{prefix}{rendered},")
    lines.append(f"{_INDENT * level}}}")
    return "\n".join(lines)


def _dump_scalar(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    if value is None:
        return "nil"
    if isinstance(value, (list, tuple)):
        inner = ", ".join(dumps(v, 0) for v in value)
        return f"{{ {inner} }}"
    raise FusionTableError(f"kann Wert nicht serialisieren: {value!r}")


# ---------------------------------------------------------------------------
# Parser (validate.py)
# ---------------------------------------------------------------------------

_PUNCT = set("{}=(),")


def loads(text: str) -> LuaTable:
    tokens = _tokenize(text)
    pos = [0]
    value = _parse_value(tokens, pos)
    if pos[0] != len(tokens):
        raise FusionTableError(f"unerwartete Token nach Ende: {tokens[pos[0]:pos[0]+3]}")
    if not isinstance(value, LuaTable):
        raise FusionTableError("Wurzel-Element ist keine Tabelle")
    return value


def _tokenize(text: str):
    tokens = []
    i, n = 0, len(text)
    lineno = 1
    while i < n:
        ch = text[i]
        if ch == "\n":
            lineno += 1
            i += 1
            continue
        if ch in " \t\r":
            i += 1
            continue
        if text.startswith("--", i):
            j = text.find("\n", i)
            i = n if j == -1 else j
            continue
        if ch in _PUNCT:
            tokens.append((ch, ch, lineno))
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            j = i + 1
            buf = []
            while j < n and text[j] != quote:
                if text[j] == "\\" and j + 1 < n:
                    buf.append(text[j + 1])
                    j += 2
                    continue
                if text[j] == "\n":
                    lineno += 1
                buf.append(text[j])
                j += 1
            if j >= n:
                raise FusionTableError(f"Zeile {lineno}: unbeendeter String")
            tokens.append(("STRING", "".join(buf), lineno))
            i = j + 1
            continue
        if ch.isdigit() or (ch == "-" and i + 1 < n and text[i + 1].isdigit()):
            j = i + 1
            while j < n and (text[j].isdigit() or text[j] in ".eE+-"):
                j += 1
            raw = text[i:j]
            tokens.append(("NUMBER", float(raw) if any(c in raw for c in ".eE") else int(raw), lineno))
            i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            tokens.append(("IDENT", text[i:j], lineno))
            i = j
            continue
        raise FusionTableError(f"Zeile {lineno}: unerwartetes Zeichen {ch!r}")
    return tokens


def _peek(tokens, pos, offset=0):
    idx = pos[0] + offset
    return tokens[idx] if idx < len(tokens) else (None, None, None)


def _parse_value(tokens, pos):
    kind, val, lineno = _peek(tokens, pos)
    if kind == "IDENT":
        name = val
        pos[0] += 1
        call = False
        if _peek(tokens, pos)[0] == "(":
            pos[0] += 1
            if _peek(tokens, pos)[0] != ")":
                raise FusionTableError(f"Zeile {lineno}: nur leere '()' nach {name} unterstuetzt")
            pos[0] += 1
            call = True
        if _peek(tokens, pos)[0] == "{":
            return _parse_table(tokens, pos, ctor=name, call=call)
        if name == "true":
            return True
        if name == "false":
            return False
        if name == "nil":
            return None
        return name  # bareword literal (z.B. Enum-Konstante)
    if kind == "{":
        return _parse_table(tokens, pos, ctor=None, call=False)
    if kind == "STRING":
        pos[0] += 1
        return val
    if kind == "NUMBER":
        pos[0] += 1
        return val
    raise FusionTableError(f"Zeile {lineno}: unerwartetes Token {kind!r}")


def _parse_table(tokens, pos, ctor, call):
    assert _peek(tokens, pos)[0] == "{"
    pos[0] += 1
    table = LuaTable(ctor=ctor, call=call)
    while True:
        kind, val, lineno = _peek(tokens, pos)
        if kind is None:
            raise FusionTableError("Datei endet innerhalb einer Tabelle ('}' fehlt)")
        if kind == "}":
            pos[0] += 1
            break
        if kind == "IDENT" and _peek(tokens, pos, 1)[0] == "=":
            key = val
            pos[0] += 2
            value = _parse_value(tokens, pos)
            table.set(key, value)
        else:
            value = _parse_value(tokens, pos)
            table.add(value)
        if _peek(tokens, pos)[0] == ",":
            pos[0] += 1
    return table

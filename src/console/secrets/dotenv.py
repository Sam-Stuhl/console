"""Parse and render .env files for bulk secret import/export. Forgiving on
input (comments, blank lines, export prefixes, quotes, repeated keys), and
every skipped line comes back with a reason so nothing vanishes silently."""

import re

from console.schema.console_toml import SECRET_NAME_RE

# Values that can go in a .env line bare, without quotes
_SAFE_VALUE_RE = re.compile(r"^[A-Za-z0-9_@%+=:,./-]*$")


def _closing_quote(text: str) -> int:
    """Index of the first unescaped double quote in text, or -1."""
    i = 0
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == '"':
            return i
        i += 1
    return -1


def _unescape(text: str) -> str:
    """Undo what render_dotenv escapes inside double quotes: \\\\ and \\".
    Any other backslash stays literal, so a stored \\n stays two characters."""
    return re.sub(r'\\([\\"])', r"\1", text)


def parse_dotenv(text: str) -> tuple[dict[str, str], list[str]]:
    """Returns (pairs, skipped). Repeated keys: last one wins, like dotenv
    tooling does. Skipped entries are human-readable line reports. A double
    quoted value may span lines, which is how render_dotenv writes one."""
    pairs: dict[str, str] = {}
    skipped: list[str] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1
        line = lines[i].strip()
        i += 1
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        key, sep, value = line.partition("=")
        if not sep:
            skipped.append(f"line {lineno}: no '=' found")
            continue
        key = key.strip()
        value = value.strip()
        if value.startswith('"'):
            # Read up to the closing quote, across lines if need be. The raw
            # lines keep the inner whitespace a multi-line value was saved with.
            body = lines[lineno - 1].partition("=")[2].lstrip()[1:]
            end, j = _closing_quote(body), i
            while end < 0 and j < len(lines):
                body += "\n" + lines[j]
                j += 1
                end = _closing_quote(body)
            if end < 0:
                skipped.append(f"line {lineno}: {key} has an unclosed double quote")
                continue
            trailer = body[end + 1 :].strip()
            if not trailer or trailer.startswith("#"):
                value = _unescape(body[:end])
                i = j
            elif len(value) >= 2 and value[-1] == '"':
                value = value[1:-1]  # stray inner quotes: take it as written
        elif len(value) >= 2 and value[0] == value[-1] == "'":
            value = value[1:-1]
        elif " #" in value:
            # Trailing comment on an unquoted value
            value = value.split(" #", 1)[0].rstrip()
        if not SECRET_NAME_RE.match(key):
            skipped.append(
                f'line {lineno}: "{key}" is not an uppercase env-var style name'
            )
            continue
        if not value:
            skipped.append(f"line {lineno}: {key} has an empty value")
            continue
        pairs[key] = value
    return pairs, skipped


def render_dotenv(pairs: dict[str, str]) -> str:
    lines = []
    for key in sorted(pairs):
        value = pairs[key]
        if _SAFE_VALUE_RE.match(value):
            lines.append(f"{key}={value}")
        else:
            escaped = value.replace("\\", "\\\\").replace('"', '\\"')
            lines.append(f'{key}="{escaped}"')
    return "\n".join(lines) + ("\n" if lines else "")

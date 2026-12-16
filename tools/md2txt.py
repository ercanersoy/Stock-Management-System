#!/usr/bin/env python3
"""
md2txt.py - Convert a Markdown file to a plain text file for reading on DOS.
Copyright (c) 2026 Ercan Ersoy
This file licensed by MIT License.

This file written with Claude Opus 5.5 model.

Supports the Markdown used in the README files of this project: headings,
paragraphs, bullet lists, tables, fenced code blocks and the inline markup
`code`, **bold**, *italic* and [links](target).

The text is wrapped at a fixed width (78 columns by default), written in a
DOS code page (CP437 by default, e.g. CP857 for Turkish) with CR/LF line
endings, so it can be shown with TYPE or MORE on an 80 column screen.

Usage:
    md2txt.py [-w WIDTH] [-e ENCODING] [--unix] INPUT.md OUTPUT.txt
"""

import argparse
import re
import sys
import textwrap

LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def inline(text):
    """Remove inline Markdown markup from a piece of text."""
    # Code spans are kept literally: protect them from the other rules.
    spans = []

    def keep(match):
        code = match.group(2)
        # A lone punctuation mark like `;` gets quotes to stay readable.
        if not any(c.isalnum() for c in code):
            code = '"%s"' % code
        spans.append(code)
        return "\0%d\0" % (len(spans) - 1)

    text = re.sub(r"(`+)(.+?)\1", keep, text)

    # Images and links: internal anchors keep only the text, other
    # targets are written after the text in parentheses.
    def link(match):
        label, target = match.group(1), match.group(2).split()[0]
        if target.startswith("#") or target == label:
            return label
        return "%s (%s)" % (label, target)

    text = re.sub(r"!?\[([^\]]*)\]\(([^)]*)\)", link, text)
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
    text = re.sub(r"(\*\*|__)(.+?)\1", r"\2", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", text)
    text = re.sub(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"\1", text)
    text = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|])", r"\1", text)
    text = re.sub(r"\0(\d+)\0", lambda m: spans[int(m.group(1))], text)
    return text


def wrap(text, width, first="", rest=""):
    lines = textwrap.wrap(text, width, initial_indent=first,
                          subsequent_indent=rest, break_long_words=True,
                          break_on_hyphens=False)
    return lines or [first.rstrip()]


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [inline(cell.strip().replace("\\|", "|")) for cell in cells]


def render_table(rows, width):
    """Render table rows (the first one is the header) as aligned text."""
    columns = max(len(row) for row in rows)
    rows = [row + [""] * (columns - len(row)) for row in rows]
    gap = 2
    widths = [max(len(row[i]) for row in rows) for i in range(columns)]
    # Shrink the widest column until the table fits.
    while sum(widths) + gap * (columns - 1) > width:
        widest = max(range(columns), key=lambda i: widths[i])
        if widths[widest] <= 8:
            break
        widths[widest] -= 1

    out = []

    def emit(cells):
        wrapped = [textwrap.wrap(cell, widths[i], break_on_hyphens=False)
                   or [""] for i, cell in enumerate(cells)]
        for n in range(max(len(w) for w in wrapped)):
            parts = [(w[n] if n < len(w) else "").ljust(widths[i])
                     for i, w in enumerate(wrapped)]
            out.append((" " * gap).join(parts).rstrip())

    emit(rows[0])
    out.append((" " * gap).join("-" * w for w in widths))
    for row in rows[1:]:
        emit(row)
    return out


def convert(source, width):
    lines = source.splitlines()
    out = []
    paragraph = []
    in_list = False

    def blank():
        if out and out[-1] != "":
            out.append("")

    def flush():
        if paragraph:
            blank()
            out.extend(wrap(inline(" ".join(paragraph)), width))
            paragraph.clear()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        # Fenced code block: copied literally, indented by four spaces.
        if FENCE_RE.match(line):
            flush()
            fence = FENCE_RE.match(line).group(1)
            blank()
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(fence):
                out.append(("    " + lines[i].rstrip()).rstrip())
                i += 1
            i += 1
            blank()
            continue

        if not line.strip():
            flush()
            i += 1
            continue

        heading = HEADING_RE.match(line)
        if heading:
            flush()
            level, title = len(heading.group(1)), inline(heading.group(2))
            blank()
            if level == 1:
                out.append("=" * min(len(title), width))
                out.append(title)
                out.append("=" * min(len(title), width))
            elif level == 2:
                # No upper case: str.upper() is wrong for Turkish i/I.
                out.append(title)
                out.append("=" * min(len(title), width))
            else:
                out.append(title)
                out.append("-" * min(len(title), width))
            out.append("")
            i += 1
            continue

        # Table: a row followed by a separator row.
        if ("|" in line and i + 1 < len(lines)
                and TABLE_SEP_RE.match(lines[i + 1])):
            flush()
            rows = [split_row(line)]
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            blank()
            out.extend(render_table(rows, width))
            blank()
            continue

        item = LIST_RE.match(line)
        if not item:
            in_list = False
        if item:
            flush()
            if not in_list:
                blank()
            in_list = True
            indent = " " * len(item.group(1).expandtabs(4))
            marker = item.group(2)
            if marker in "-*+":
                marker = "-"
            text = [item.group(3).strip()]
            i += 1
            # Continuation lines of the same item.
            while (i < len(lines) and lines[i].strip()
                   and not LIST_RE.match(lines[i])
                   and not HEADING_RE.match(lines[i])
                   and not FENCE_RE.match(lines[i])
                   and lines[i].startswith(" ")):
                text.append(lines[i].strip())
                i += 1
            first = indent + marker + " "
            out.extend(wrap(inline(" ".join(text)), width, first,
                            " " * len(first)))
            continue

        paragraph.append(line.strip())
        i += 1

    flush()
    while out and out[-1] == "":
        out.pop()
    return out


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown to plain text for DOS.")
    parser.add_argument("input", help="Markdown file to read (UTF-8)")
    parser.add_argument("output", help="text file to write")
    parser.add_argument("-w", "--width", type=int, default=78,
                        help="line width (default: 78)")
    parser.add_argument("-e", "--encoding", default="cp437",
                        help="code page of the output (default: cp437)")
    parser.add_argument("--unix", action="store_true",
                        help="write LF line endings instead of CR/LF")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as f:
        lines = convert(f.read(), args.width)
    newline = "\n" if args.unix else "\r\n"
    text = newline.join(lines) + newline
    try:
        data = text.encode(args.encoding)
    except UnicodeEncodeError as error:
        bad = text[error.start:error.end]
        line = text.count(newline, 0, error.start) + 1
        sys.exit("%s: line %d: %r cannot be written in %s"
                 % (args.input, line, bad, args.encoding))
    with open(args.output, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()

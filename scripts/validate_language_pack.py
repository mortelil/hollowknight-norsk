#!/usr/bin/env python3
"""Validate UTF-8 LanguageSupport XML sheets without interpreting text tokens."""

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def load_pack(directory):
    directory = Path(directory)
    sheets = {}
    errors = []
    if not directory.is_dir():
        return sheets, [f"{directory}: directory not found"]
    files = sorted(p for p in directory.iterdir()
                   if p.is_file() and p.suffix.lower() in {".txt", ".xml"})
    if not files:
        errors.append(f"{directory}: no .txt or .xml sheets")
    for path in files:
        if path.stem in sheets:
            errors.append(f"{path}: duplicate sheet name {path.stem}")
            continue
        try:
            content = path.read_bytes().decode("utf-8-sig")
            declaration = re.match(r"\s*<\?xml\s+[^?]*\bencoding\s*=\s*['\"]([^'\"]+)", content, re.I)
            if declaration and declaration.group(1).lower() not in {"utf-8", "utf8"}:
                raise ValueError("XML encoding declaration must be UTF-8")
            root = ET.fromstring(content)
            if root.tag != "entries":
                raise ValueError("root element must be <entries>")
            ids = {}
            for entry in root:
                if entry.tag != "entry":
                    errors.append(f"{path}: unexpected element {entry.tag}")
                    continue
                name = entry.get("name")
                if name is None or name == "":
                    errors.append(f"{path}: entry without name")
                elif name in ids:
                    errors.append(f"{path}: duplicate ID {name}")
                else:
                    ids[name] = entry.text or ""
                if len(entry):
                    errors.append(f"{path}: {name!r}: formatting tags must be escaped text")
            sheets[path.stem] = ids
        except (OSError, UnicodeError, ET.ParseError, ValueError) as exc:
            errors.append(f"{path}: {exc}")
    return sheets, errors


def read_pack(directory):
    sheets, errors = load_pack(directory)
    return {name: set(entries) for name, entries in sheets.items()}, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="language folder to validate")
    parser.add_argument("--source", type=Path, help="optional source language folder")
    parser.add_argument("--language-label", metavar="CODE",
                        help="allow only MainMenu/LANG_CODE as an extra target ID")
    args = parser.parse_args()
    if args.language_label and not re.fullmatch(r"[A-Z][A-Z0-9_]*", args.language_label):
        parser.error("--language-label must be an uppercase language code")
    if args.language_label and not args.source:
        parser.error("--language-label requires --source")
    sheets, errors = read_pack(args.directory)
    print(f"Sheets: {len(sheets)}, IDs: {sum(map(len, sheets.values()))}")
    if args.source:
        source, source_errors = read_pack(args.source)
        errors.extend(source_errors)
        label = f"LANG_{args.language_label}" if args.language_label else None
        if label and label not in sheets.get("MainMenu", set()):
            errors.append(f"MainMenu: missing requested language label {label}")
        print(f"Source sheets: {len(source)}, IDs: {sum(map(len, source.values()))}")
        for sheet in sorted(source.keys() | sheets.keys()):
            if sheet not in sheets:
                errors.append(f"Missing sheet: {sheet}")
            elif sheet not in source:
                errors.append(f"Extra sheet: {sheet}")
            else:
                for name in sorted(source[sheet] - sheets[sheet]):
                    errors.append(f"{sheet}: missing ID {name}")
                for name in sorted(sheets[sheet] - source[sheet]):
                    if sheet == "MainMenu" and name == label:
                        print(f"Accepted language label: {sheet}/{name}")
                    else:
                        errors.append(f"{sheet}: extra ID {name}")
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

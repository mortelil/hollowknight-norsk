#!/usr/bin/env python3
"""Compare language IDs, order and structural tokens; never modify language files."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

from validate_language_pack import load_pack


def audit(source_dir, target_dir, language_label=None, allow_partial=False):
    sources, errors = load_pack(source_dir)
    targets, target_errors = load_pack(target_dir)
    errors.extend(target_errors)
    report = dict(source_entries=sum(map(len, sources.values())), covered_entries=0,
                  unchanged_entries=0, sheets={}, errors=errors,
                  coverage_percent=0.0, structure_complete=False)
    # Never silently compare partially parsed or duplicate-ID sheets.
    if errors:
        return report
    label = 'LANG_' + language_label if language_label else None
    if label and label not in targets.get('MainMenu', {}):
        errors.append(f'MainMenu: missing requested language label {label}')
    for sheet, source in sources.items():
        if sheet not in targets:
            report['sheets'][sheet] = dict(status='missing', source_entries=len(source))
            if not allow_partial:
                errors.append(f'{sheet}: missing sheet')
            continue
        target = targets[sheet]
        missing = source.keys() - target.keys()
        extra = target.keys() - source.keys()
        if sheet == 'MainMenu' and label:
            extra -= {label}
        if missing and not allow_partial:
            errors.append(f'{sheet}: missing IDs {sorted(missing)!r}')
        if extra:
            errors.append(f'{sheet}: extra IDs {sorted(extra)!r}')
        covered = source.keys() & target.keys()
        if [key for key in source if key in covered] != [key for key in target if key in covered]:
            errors.append(f'{sheet}: ID order changed')
        same = 0
        for key in source:
            if key not in covered:
                continue
            original, translated = source[key], target[key]
            same += original == translated
            if original.strip() and not translated.strip():
                errors.append(f'{sheet}/{key!r}: emptied text')
            if re.findall(r'<[^>]+>', original) != re.findall(r'<[^>]+>', translated):
                errors.append(f'{sheet}/{key!r}: tag sequence changed')
            if Counter(re.findall(r'\{[^{}]+\}', original)) != Counter(re.findall(r'\{[^{}]+\}', translated)):
                errors.append(f'{sheet}/{key!r}: placeholders changed')
            if original.count('\n') != translated.count('\n') or original.count('\r') != translated.count('\r'):
                errors.append(f'{sheet}/{key!r}: line break count changed')
            if original.isdigit() and original != translated:
                errors.append(f'{sheet}/{key!r}: numeric constant changed')
        report['covered_entries'] += len(covered)
        report['unchanged_entries'] += same
        report['sheets'][sheet] = dict(source_entries=len(source), covered_entries=len(covered),
                                      unchanged_entries=same, missing_ids=sorted(missing))
    for sheet in sorted(targets.keys() - sources.keys()):
        errors.append(f'{sheet}: extra sheet')
    if report['source_entries']:
        report['coverage_percent'] = round(100 * report['covered_entries'] / report['source_entries'], 2)
    report['structure_complete'] = (not errors and sources.keys() == targets.keys()
                                    and report['covered_entries'] == report['source_entries'])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--language-label', metavar='CODE', help='allow MainMenu/LANG_CODE as one extra ID')
    parser.add_argument('--allow-partial', action='store_true', help='permit missing sheets and IDs')
    parser.add_argument('--output', type=Path, help='write full UTF-8 JSON report')
    args = parser.parse_args()
    if args.language_label and not re.fullmatch(r'[A-Z][A-Z0-9_]*', args.language_label):
        parser.error('--language-label must be an uppercase language code')
    report = audit(args.source, args.target, args.language_label, args.allow_partial)
    if args.output:
        output = args.output.resolve()
        if any(output.is_relative_to(folder.resolve()) for folder in (args.source, args.target)):
            print('Report must be outside the language folders.', file=sys.stderr)
            return 1
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        except OSError as exc:
            print(f'Cannot write report: {exc}', file=sys.stderr)
            return 1
    print(json.dumps({key: value for key, value in report.items() if key != 'sheets'}))
    return 1 if report['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())

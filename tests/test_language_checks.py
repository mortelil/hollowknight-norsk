"""Portable language checks, using synthetic text and the published Norwegian IDs."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from audit_translation import audit
from validate_language_pack import load_pack, read_pack


class LanguageChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.source, self.target = self.base/'EN', self.base/'NO'
        self.source.mkdir()
        self.target.mkdir()

    def write(self, folder, entries, filename='UI.txt'):
        root = ET.Element('entries')
        for key, text in entries:
            ET.SubElement(root, 'entry', name=key).text = text
        path = folder/filename
        path.write_bytes(ET.tostring(root, encoding='utf-8', xml_declaration=True))
        return path

    def test_published_ids_and_language_labels(self):
        sheets, errors = read_pack(ROOT/'translation/NO')
        expected = json.loads((ROOT/'installer/text-ids.json').read_text(encoding='utf-8'))
        self.assertFalse(errors)
        self.assertEqual(sheets, {name: set(ids) for name, ids in expected.items()})
        self.assertEqual(sum(map(len, sheets.values())), 4092)
        values, _ = load_pack(ROOT/'translation/NO')
        for key in ('LANG_CURRENT', 'LANG_NO'):
            self.assertEqual(values['MainMenu'][key], 'Norsk bokmål')

    def test_xml_extension_and_single_space_id(self):
        self.write(self.source, [(' ', 'Example {0}<br>line')], 'UI.xml')
        self.write(self.target, [(' ', 'Eksempel {0}<br>linje')])
        self.assertTrue(audit(self.source, self.target)['structure_complete'])

    def test_mutations_are_detected(self):
        original = 'Example {0} {0}<b>word</b>\nend'
        self.write(self.source, [('A', original)])
        cases = [('', 'emptied'), ('   ', 'emptied'),
                 ('Example {0}<b>word</b>\nend', 'placeholders'),
                 ('Example {0} {0}</b>word<b>\nend', 'tag sequence'),
                 ('Example {0} {0}<b>word</b>end', 'line break')]
        for value, error in cases:
            with self.subTest(error=error, value=value):
                self.write(self.target, [('A', value)])
                self.assertTrue(any(error in e for e in audit(self.source, self.target)['errors']))

    def test_numeric_constants_and_order(self):
        self.write(self.source, [('A', '10'), ('B', '20')])
        self.write(self.target, [('B', '20'), ('A', '11')])
        errors = audit(self.source, self.target)['errors']
        self.assertTrue(any('numeric constant' in e for e in errors))
        self.assertTrue(any('ID order' in e for e in errors))

    def test_malformed_xml_and_duplicates_fail_without_traceback(self):
        self.write(self.source, [('A', 'Example')])
        path = self.target/'UI.txt'
        for content in ('<entries>', '<entries><entry name="A"/><entry name="A"/></entries>',
                        '<entries><entry name="A">Example<br/>tail</entry></entries>',
                        '<entries><entry name=""/></entries>'):
            with self.subTest(content=content):
                path.write_text(content, encoding='utf-8')
                result = audit(self.source, self.target)
                self.assertTrue(result['errors'])
                self.assertFalse(result['structure_complete'])

    def test_utf8_and_duplicate_sheet_names(self):
        path = self.write(self.target, [('A', 'ÆØÅ æøå')])
        path.write_bytes(b'\xef\xbb\xbf'+path.read_bytes())
        self.assertFalse(read_pack(self.target)[1])
        path.write_bytes(b'\xff')
        self.assertTrue(read_pack(self.target)[1])
        self.write(self.target, [('A', 'Text')])
        self.write(self.target, [('B', 'Text')], 'UI.xml')
        self.assertTrue(any('duplicate sheet' in e for e in read_pack(self.target)[1]))

    def test_missing_and_extra_ids_and_partial_mode(self):
        self.write(self.source, [('A', 'Example'), ('B', 'Other')])
        self.write(self.target, [('A', 'Eksempel')])
        self.write(self.source, [('C', 'Menu')], 'MainMenu.txt')
        self.assertTrue(audit(self.source, self.target)['errors'])
        partial = audit(self.source, self.target, allow_partial=True)
        self.assertFalse(partial['errors'])
        self.assertFalse(partial['structure_complete'])
        self.assertEqual(partial['covered_entries'], 1)
        self.write(self.target, [('A', 'Eksempel'), ('EXTRA', 'Extra')])
        self.assertTrue(audit(self.source, self.target, allow_partial=True)['errors'])

    def test_language_label_is_explicit_and_required(self):
        self.write(self.source, [('LANG_CURRENT', 'English')], 'MainMenu.txt')
        self.write(self.target, [('LANG_CURRENT', 'Norsk bokmål'), ('LANG_NO', 'Norsk bokmål')], 'MainMenu.txt')
        self.assertTrue(audit(self.source, self.target)['errors'])
        self.assertTrue(audit(self.source, self.target, language_label='NO')['structure_complete'])
        self.assertTrue(audit(self.source, self.target, language_label='SV')['errors'])

    def test_cli_report_and_input_protection(self):
        self.write(self.source, [('A', 'Example')])
        target = self.write(self.target, [('A', 'Eksempel')])
        command = [sys.executable, str(ROOT/'scripts/audit_translation.py'), str(self.source), str(self.target)]
        report = self.base/'reports/result.json'
        result = subprocess.run(command+['--output', str(report)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(report.read_text())['structure_complete'])
        previous = target.read_bytes()
        result = subprocess.run(command+['--output', str(target)], capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(target.read_bytes(), previous)
        target.write_text('<entries>', encoding='utf-8')
        result = subprocess.run(command, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(b'Traceback', result.stderr)


if __name__ == '__main__':
    unittest.main()

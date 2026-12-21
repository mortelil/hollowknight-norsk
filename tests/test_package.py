"""Release boundaries: complete text, no game files or redistributed fonts."""
from pathlib import Path
import gzip
import hashlib
import importlib.util
import json
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('game_package', ROOT/'installer/package.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class ReleaseTests(unittest.TestCase):
    def test_translation_has_all_expected_ids(self):
        self.assertEqual(len(package.checked_texts()), 36)

    def test_template_matches_locked_fork_and_has_no_font_resource(self):
        recipe = package.checked_template()
        self.assertEqual(recipe['target']['commit'], json.loads((ROOT/'plugin/dependency.json').read_text())['commit'])
        self.assertLess((ROOT/'installer/prebuilt'/recipe['template']['file']).stat().st_size, 100_000)

    def test_manual_archive_contains_only_texts_and_notices(self):
        with zipfile.ZipFile(ROOT/f'dist/release/{package.SLUG}-v{package.VERSION}-kun-oversettelsen.zip') as archive:
            expected = {package.PREFIX+'LanguageSupport/NO/'+p.name: p.read_bytes()
                        for p in package.checked_texts().values()}
            names = set(archive.namelist())
            self.assertTrue(set(expected) <= names)
            self.assertTrue(all(name in expected or name in ('LES-MEG.md', 'LICENSE', 'THIRD-PARTY-NOTICES.txt')
                                or name.startswith('licenses/') for name in names))
            self.assertFalse(any(name.lower().endswith(('.dll', '.exe', '.assets', '.bundle')) for name in names))
            for name, data in expected.items():
                self.assertEqual(archive.read(name), data)

    def test_bundle_stores_only_translation_and_font_free_template(self):
        bundle = ROOT/'installer/bundle'
        manifest = json.loads((bundle/'game.json').read_text())
        files = list((bundle/'payload').rglob('*'))
        actual = {p.relative_to(bundle/'payload').as_posix() for p in files if p.is_file()}
        expected = {p for p, meta in manifest['files'].items() if meta['kind'] == 'translation'}
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), 36)
        for name in actual:
            self.assertEqual(hashlib.sha256((bundle/'payload'/name).read_bytes()).hexdigest(), manifest['files'][name]['sha256'])
        self.assertEqual(manifest['source_distribution'], 'libraries-only')
        self.assertIn('fmod_toolkit', manifest['python_excludes'])

    def test_frozen_package_has_no_audio_engine_or_full_language_support_dll(self):
        folder = ROOT/'installer/native/HollowKnight-Norsk'
        if not folder.is_dir():
            self.skipTest('Run package.py --gui for frozen package checks')
        for path in folder.rglob('*'):
            name = path.name.lower()
            if path.is_file():
                self.assertFalse('fmod' in name and path.suffix.lower() in ('.dll', '.so', '.dylib'), path)
                self.assertNotEqual(name, 'languagesupport.dll', path)
        archive = ROOT/f'dist/release/{package.SLUG}-v{package.VERSION}-bibliotek-kilder.zip'
        with zipfile.ZipFile(archive) as sources:
            self.assertTrue(all(name.endswith('.tar.gz') or name == 'LES-MEG.txt' for name in sources.namelist()))


if __name__ == '__main__':
    unittest.main()

#!/usr/bin/env python3
"""Package Norwegian text and a font-free, locally reconstructable mod template."""
from pathlib import Path
import argparse
import gzip
import hashlib
import importlib.util
import json
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
SHARED = ROOT/'shared' if (ROOT/'shared/core.py').is_file() else PROJECT.parent/'spill-pa-norsk-installer'
VERSION = '0.1.0'
SLUG = 'hollowknight-norsk'
PREFIX = 'hollow_knight_Data/Managed/Mods/LanguageSupport/'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def shared_module():
    if 'shared' not in sys.modules:
        spec = importlib.util.spec_from_file_location('shared', SHARED/'__init__.py',
                                                     submodule_search_locations=[str(SHARED)])
        module = importlib.util.module_from_spec(spec)
        sys.modules['shared'] = module
        spec.loader.exec_module(module)


def checked_texts():
    expected = json.loads((ROOT/'text-ids.json').read_text(encoding='utf-8'))
    files = {p.stem: p for p in (PROJECT/'translation/NO').glob('*.txt')}
    if files.keys() != expected.keys():
        raise ValueError('Uventet tekstarkliste')
    total = 0
    for name, path in files.items():
        root = ET.fromstring(path.read_bytes())
        entries = root.findall('entry')
        ids = [entry.attrib['name'] for entry in entries]
        if root.tag != 'entries' or len(ids) != len(set(ids)) or set(ids) != set(expected[name]):
            raise ValueError('Uventede eller dupliserte tekst-ID-er i '+name)
        total += len(ids)
    if total != 4092 or len(files) != 36:
        raise ValueError('Uventet tekstmengde')
    return files


def checked_template():
    recipe = json.loads((ROOT/'prebuilt/LanguageSupport.recipe.json').read_text(encoding='utf-8'))
    lock = json.loads((PROJECT/'plugin/dependency.json').read_text(encoding='utf-8'))
    if any(recipe['target'][k] != v for k, v in lock.items()):
        raise ValueError('Modmalen tilhører en annen fork-versjon')
    template = recipe['template']
    packed = (ROOT/'prebuilt'/template['file']).read_bytes()
    if sha(packed) != template['sha256']:
        raise ValueError('Endret modmal')
    data = gzip.decompress(packed)
    if len(data) != template['expanded_size'] or sha(data) != template['expanded_sha256']:
        raise ValueError('Modmalens innhold avviker')
    resource = recipe['target']['resource']
    start, length = resource['offset'], resource['length']
    if len(data[start:start+length]) != length or any(data[start:start+length]):
        raise ValueError('Fontdata skal ikke publiseres i modmalen')
    return recipe


def write_zip(path, entries):
    # Stable common artifacts from the Windows and Linux jobs.
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 21, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)


def prepare():
    texts = checked_texts()
    recipe = checked_template()
    shared_module()
    from shared.fetch_inputs import fetch
    inputs = fetch(ROOT)
    bundle = ROOT/'bundle'
    if bundle.exists():
        shutil.rmtree(bundle)
    payload = bundle/'payload'
    payload.mkdir(parents=True)
    dist = PROJECT/'dist/release'
    dist.mkdir(parents=True, exist_ok=True)
    known = json.loads((ROOT/'game-build.json').read_text(encoding='utf-8'))
    game = {
        'schema': 1, 'id': 'hollowknight', 'title': 'Hollow Knight', 'version': VERSION,
        'build': known['steam_build'], 'steam_id': '367520', 'steam_folder': 'Hollow Knight',
        'executable': 'hollow_knight.exe',
        'language_help': 'Start spillet og velg Norsk bokmål under Innstillinger → Spill → Språk.',
        'loader_name': 'Modding API',
        'loader_markers': ['hollow_knight_Data/Managed/MMHOOK_Assembly-CSharp.dll'],
        'install_help': 'Første klargjøring trenger nett og kan ta noen minutter. Nødvendige modbiblioteker hentes automatisk fra utgiverne.',
        'launch_title': 'Linux / SteamOS / Proton', 'launch_command': '',
        'launch_help': 'Bruk Windows-utgaven via Proton. Velg Proton under Steam → Egenskaper → Kompatibilitet for hver Steam-konto som skal spille. Ingen ekstra startalternativer trengs. Programmet endrer ikke Steam-innstillingene.',
        'conflicts': ['BepInEx', 'winhttp.dll', 'doorstop_config.ini'],
        'game_checks': known['game_checks'], 'downloads': known['downloads'], 'files': known['files'],
        'source_distribution': 'libraries-only',
        'installer_source_url': 'https://github.com/mortelil/spill-pa-norsk-installer/tree/v0.2.0',
        'python_packages': ['UnityPy'],
        'python_excludes': ['UnityPy.export', 'fmod_toolkit', 'pyfmodex'],
        'required_dependency_licenses': ['ModdingAPI-MIT.txt', 'EUPL-1.2.txt', 'LanguageSupport-Font-NOTICE.txt']
    }
    for path in (ROOT/'prebuilt').iterdir():
        if path.name not in ('LanguageSupport.template.dll.gz', 'LanguageSupport.recipe.json'):
            raise ValueError('Uventet publiserbart forhåndsbygg: '+path.name)
        shutil.copy2(path, bundle/path.name)
    dll = PREFIX+'LanguageSupport.dll'
    game['files'][dll] = {
        'sha256': recipe['target']['sha256'], 'kind': 'dependency',
        'generate': {'type': 'dotnet-resource-template', 'recipe': 'LanguageSupport.recipe.json',
                     'recipe_sha256': sha((bundle/'LanguageSupport.recipe.json').read_bytes())},
        'replace_hashes': [recipe['source']['dll_sha256']],
        'backup': '.spill-pa-norsk/backups/hollowknight/'+dll
    }
    manual = {}
    for path in texts.values():
        name = PREFIX+'LanguageSupport/NO/'+path.name
        data = path.read_bytes()
        target = payload/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        game['files'][name] = {'sha256': sha(data), 'kind': 'translation'}
        manual[name] = data
    (bundle/'game.json').write_text(json.dumps(game, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    shutil.copytree(ROOT/'licenses', bundle/'licenses')
    (bundle/'sources').mkdir()
    for item in inputs:
        shutil.copy2(ROOT/'inputs'/item['name'], bundle/'licenses'/item['name'])
    shutil.copy2(SHARED/'LICENSE', bundle/'licenses/Installer-MIT.txt')
    shutil.copy2(PROJECT/'LICENSE', bundle/'licenses/Translation.txt')
    credits = (ROOT/'SOURCE_CREDITS.md').read_bytes()
    (bundle/'THIRD-PARTY-NOTICES.txt').write_bytes(credits)
    for name, source in [('LES-MEG.md', ROOT/'BRUK.md'), ('LICENSE', PROJECT/'LICENSE')]:
        manual[name] = source.read_bytes()
    manual['THIRD-PARTY-NOTICES.txt'] = credits
    for path in (ROOT/'licenses').iterdir():
        if path.is_file():
            manual['licenses/'+path.name] = path.read_bytes()
    write_zip(dist/f'{SLUG}-v{VERSION}-kun-oversettelsen.zip', manual)
    print('36 tekstark / 4092 oppføringer kontrollert. Ingen spillfiler eller fontdata i pakken.')
    return bundle, dist


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gui', action='store_true')
    args = parser.parse_args()
    if args.gui:
        shared_module()
        from shared.build_gui import build
        build(ROOT, VERSION, SLUG, 'HollowKnight-Norsk', prepare)
    else:
        prepare()

#!/usr/bin/env python3
"""Prepare a font-free DLL template and prove local reconstruction.

Run with the pinned UnityPy version from LanguageSupport/tools/requirements.txt.
The published template contains EUPL code and zero-filled resource space only.
Original and migrated font data are read locally and never written to prebuilt/.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

PROJECT = Path(__file__).resolve().parents[2]
RESOURCE_NAME = 'LanguageSupport.Resources.58k_characters_fixed_compressed'
OFFICIAL_URL = ('https://github.com/SFGrenade/LanguageSupport/releases/download/'
                'v1.5.1.6/LanguageSupport.zip')
OFFICIAL_SHA = '96130f5639ed953c495dfba4d6d3fe56049427a973be9b74988b119c802a5940'
UNITYPY_VERSION = '1.25.4'
LZ4_VERSION = '4.4.5'
LZ4_LIBRARY_VERSION = '1.9.4'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compile_inspector(dotnet, cecil, work):
    """Use Mono.Cecil to validate the named manifest resource independently."""
    sdk_lines = subprocess.check_output([dotnet, '--list-sdks'], text=True).splitlines()
    candidates = [re.fullmatch(r'(8\.[^ ]+) \[(.*)\]', line) for line in sdk_lines]
    candidates = [match for match in candidates if match]
    if not candidates:
        raise ValueError('The .NET 8 SDK is required for the resource inspector')
    sdk = candidates[-1]
    sdk_root = Path(sdk[2])
    csc = sdk_root / sdk[1] / 'Roslyn/bincore/csc.dll'
    refs = sorted((sdk_root.parent / 'packs/Microsoft.NETCore.App.Ref').glob('8.*/ref/net8.0'))[-1]
    source = work / 'Inspect.cs'
    source.write_text('''using System;
using System.Linq;
using System.Security.Cryptography;
using Mono.Cecil;
class Inspect {
    static void Main(string[] args) {
        using var assembly = AssemblyDefinition.ReadAssembly(args[0]);
        var resources = assembly.MainModule.Resources.OfType<EmbeddedResource>().ToArray();
        if (resources.Length != 1 || resources[0].Name != args[1])
            throw new Exception("Unexpected embedded resource inventory");
        byte[] data = resources[0].GetResourceData();
        Console.WriteLine(data.Length);
        Console.WriteLine(Convert.ToHexString(SHA256.HashData(data)).ToLowerInvariant());
    }
}
''')
    output = work / 'Inspect.dll'
    subprocess.run([dotnet, str(csc), '-nologo', '-nostdlib', '-target:exe',
                    *['-r:' + str(p) for p in refs.glob('*.dll')],
                    '-r:' + str(cecil), '-out:' + str(output), str(source)], check=True)
    (work / 'Inspect.runtimeconfig.json').write_text(json.dumps({
        'runtimeOptions': {'tfm': 'net8.0', 'framework': {
            'name': 'Microsoft.NETCore.App', 'version': '8.0.0'}, 'rollForward': 'LatestMinor'}}))
    (work / 'Mono.Cecil.dll').write_bytes(cecil.read_bytes())
    return output


def inspect_resource(dotnet, inspector, dll_path, resource):
    result = subprocess.check_output([dotnet, str(inspector), str(dll_path), RESOURCE_NAME], text=True)
    length, digest = result.strip().splitlines()
    if int(length) != len(resource) or digest != sha(resource):
        raise ValueError('Manifest resource differs from the expected font bundle')
    image = dll_path.read_bytes()
    offset = image.find(resource)
    if offset < 4 or image.find(resource, offset + 1) != -1:
        raise ValueError('Expected one unambiguous resource payload in the PE image')
    if struct.unpack_from('<I', image, offset - 4)[0] != len(resource):
        raise ValueError('Embedded resource length prefix differs')
    return image, {'name': RESOURCE_NAME, 'offset': offset,
                   'length': len(resource), 'sha256': digest}


def migrate_font(data):
    import UnityPy
    import lz4
    if UnityPy.__version__ != UNITYPY_VERSION:
        raise ValueError(f'Use UnityPy {UNITYPY_VERSION}, found {UnityPy.__version__}')
    if lz4.__version__ != LZ4_VERSION or lz4.library_version_string() != LZ4_LIBRARY_VERSION:
        raise ValueError('Use the pinned lz4 wheel with its bundled LZ4 1.9.4 encoder')
    env = UnityPy.load(data)
    scripts = [obj for obj in env.objects if obj.type.name == 'MonoScript']
    if len(scripts) != 1:
        raise ValueError('Unexpected font script inventory')
    script = scripts[0].read()
    if (script.m_ClassName, script.m_Namespace, script.m_AssemblyName) != (
            'TMP_FontAsset', 'TMPro', 'Assembly-CSharp.dll'):
        raise ValueError('Unexpected font script metadata')
    script.m_Namespace = 'TMProOld'
    script.save()
    return env.file.save(packer='lz4')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=PROJECT.parent / 'LanguageSupport')
    parser.add_argument('--dll', type=Path, default=PROJECT / 'plugin/build/LanguageSupport.dll')
    parser.add_argument('--official-zip', type=Path,
                        default=PROJECT / 'local/compatibility/downloads/LanguageSupport.zip')
    parser.add_argument('--cecil', type=Path, default=PROJECT /
                        'local/compatibility/game/hollow_knight_Data/Managed/Mono.Cecil.dll')
    parser.add_argument('--output', type=Path, default=PROJECT / 'installer/prebuilt')
    parser.add_argument('--dotnet', default='dotnet')
    args = parser.parse_args()

    build = json.loads((PROJECT / 'plugin/build/build.json').read_text())
    lock = json.loads((PROJECT / 'plugin/dependency.json').read_text())
    if any(build.get(k) != v for k, v in lock.items()):
        raise ValueError('Build provenance differs from the pinned dependency')
    if sha(args.dll.read_bytes()) != build['dll_sha256']:
        raise ValueError('DLL differs from the pinned build record')
    if sha(args.official_zip.read_bytes()) != OFFICIAL_SHA:
        raise ValueError('Official download checksum mismatch')

    original_font = (args.repository / 'Resources/58k_characters_fixed_compressed').read_bytes()
    migrated_font = (args.repository / 'obj/fontbundle/58k_characters_fixed_compressed').read_bytes()
    with tempfile.TemporaryDirectory(prefix='hk-font-template-') as temp:
        work = Path(temp)
        inspector = compile_inspector(args.dotnet, args.cecil.resolve(), work)
        with zipfile.ZipFile(args.official_zip) as archive:
            original_dll = archive.read('LanguageSupport.dll')
        original_path = work / 'OriginalLanguageSupport.dll'
        original_path.write_bytes(original_dll)
        _, source_resource = inspect_resource(args.dotnet, inspector, original_path, original_font)
        target_dll, target_resource = inspect_resource(args.dotnet, inspector, args.dll.resolve(), migrated_font)

    offset, length = target_resource['offset'], target_resource['length']
    template = bytearray(target_dll)
    template[offset:offset + length] = bytes(length)
    assert len(template) == len(target_dll)
    assert not any(template[offset:offset + length])
    assert template[:offset] == target_dll[:offset]
    assert template[offset + length:] == target_dll[offset + length:]

    # Reproduce the install-time operation from the official owner's download.
    local_font = original_dll[source_resource['offset']:
                              source_resource['offset'] + source_resource['length']]
    reconstructed_font = migrate_font(local_font)
    if reconstructed_font != migrated_font:
        raise ValueError('Local font migration is not byte-identical to the tested bundle')
    reconstructed = bytearray(template)
    reconstructed[offset:offset + length] = reconstructed_font
    if reconstructed != target_dll:
        raise ValueError('Reconstructed DLL is not byte-identical to the tested DLL')

    compressed = gzip.compress(bytes(template), compresslevel=9, mtime=0)
    args.output.mkdir(parents=True, exist_ok=True)
    template_name = 'LanguageSupport.template.dll.gz'
    (args.output / template_name).write_bytes(compressed)
    recipe = {
        'schema': 1,
        'target': dict(lock, sha256=sha(target_dll), size=len(target_dll), resource=target_resource),
        'template': {'file': template_name, 'sha256': sha(compressed),
                     'expanded_sha256': sha(template), 'expanded_size': len(template)},
        'source': {'url': OFFICIAL_URL, 'sha256': OFFICIAL_SHA,
                   'member': 'LanguageSupport.dll', 'dll_sha256': sha(original_dll),
                   'resource': source_resource},
        'transform': {'name': 'unity-font-namespace', 'unitypy': UNITYPY_VERSION,
                      'lz4': LZ4_VERSION, 'lz4_library': LZ4_LIBRARY_VERSION,
                      'from': 'TMPro', 'to': 'TMProOld', 'packer': 'lz4'}
    }
    (args.output / 'LanguageSupport.recipe.json').write_text(json.dumps(recipe, indent=2) + '\n')
    print(json.dumps({'font_bytes_omitted': length, 'template_gzip_bytes': len(compressed),
                      'reconstruction_matches_tested_dll': True, 'dll_sha256': sha(reconstructed)}))


if __name__ == '__main__':
    main()

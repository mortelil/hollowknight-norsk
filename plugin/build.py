#!/usr/bin/env python3
"""Build the pinned, unmodified mortelil/LanguageSupport fork without installing it."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--managed', type=Path, required=True)
p.add_argument('--repository', type=Path, default=root.parents[1] / 'LanguageSupport')
p.add_argument('--output', type=Path, default=root / 'build')
a = p.parse_args()
repo, managed, out = a.repository.resolve(), a.managed.resolve(), a.output.resolve()
lock = json.loads((root / 'dependency.json').read_text())
def git(*args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()
if git('status', '--porcelain', '--untracked-files=no'):
    p.error('Commit the fork changes before building a reproducible package.')
commit = git('rev-parse', 'HEAD')
if commit != lock['commit']:
    p.error('Fork checkout differs from plugin/dependency.json.')
for name in ['Assembly-CSharp.dll', 'TeamCherry.Localization.dll', 'Mods/SFCore/SFCore.dll']:
    if not (managed / name).is_file():p.error(f'Missing reference: {name}')
out.mkdir(parents=True, exist_ok=True)
(out / 'runtime').mkdir(exist_ok=True, mode=0o700)
# Upstream's normal build copies the mod into its references directory.
# Give it a private reference copy so no installed game is written to.
references = out / 'references'
if managed == references or references in managed.parents:
    p.error('Use a source reference directory outside the generated build references.')
if references.exists():shutil.rmtree(references)
references.mkdir()
for path in managed.glob('*.dll'):
    if path.name not in {'StartupProbe.dll'}:shutil.copy2(path, references / path.name)
shutil.copytree(managed / 'Mods/SFCore', references / 'Mods/SFCore')
env = dict(os.environ, DOTNET_CLI_HOME=str(out / 'dotnet-home'), XDG_RUNTIME_DIR=str(out / 'runtime'))
cmd = ['dotnet', 'build', str(repo / 'LanguageSupport.csproj'), '-c', 'Release',
       f'-p:HollowKnightRefs={references}',
       f'-p:PythonExecutable={sys.executable}', f'-p:RestorePackagesPath={out / "nuget"}',
       '-p:AutomaticallyUseReferenceAssemblyPackages=false', f'-p:FrameworkPathOverride={references}',
       '--ignore-failed-sources']
result = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(out / 'build.log').write_text(result.stdout)
if result.returncode:
    print(result.stdout);raise SystemExit(result.returncode)
if git('status', '--porcelain', '--untracked-files=no') or git('rev-parse', 'HEAD') != commit:
    raise SystemExit('Fork sources changed during build.')
shutil.copy2(repo / 'bin/Release/net472/LanguageSupport.dll', out / 'LanguageSupport.dll')
source = out / 'LanguageSupport-source.zip'
subprocess.run(['git', '-C', str(repo), 'archive', '--format=zip', f'--output={source}', commit], check=True)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
record = dict(lock, dll_sha256=sha(out / 'LanguageSupport.dll'), source_sha256=sha(source))
(out / 'build.json').write_text(json.dumps(record, indent=2) + '\n')
print(f'Built unmodified fork {commit}: {out / "LanguageSupport.dll"}')

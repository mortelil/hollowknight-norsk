# Bygg installatøren

Utgivelsen bruker en publisert versjon av [fellesinstallatøren](https://github.com/mortelil/spill-pa-norsk-installer), låst som Git-submodul i `installer/shared`.

```sh
git clone --recurse-submodules https://github.com/mortelil/hollowknight-norsk.git
cd hollowknight-norsk
python -m pip install --only-binary=lz4 -r installer/requirements.txt
python -m unittest discover -s installer/shared/tests -v
python installer/package.py --gui
python -m unittest discover -s tests -v
```

Bruk Python 3.12. Windows-bygg gjøres på Windows, Linux-bygg på Ubuntu 22.04 eller tilsvarende. GitHub Actions bygger begge, tester adapteren og starter den ferdige GUI-en med `--smoke-test` fra en tom arbeidsmappe. `python installer/package.py` lager payload og manuell ZIP uten GUI. Ferdige filer ligger i `dist/release/`.

## Pakkeinnhold og avhengigheter

`translation/NO` inneholder språkfilene. Byggadapteren kontrollerer dem og de låste byggeinngangene før pakking. `plugin/dependency.json` angir den nøyaktige LanguageSupport-forken.

Installatøren henter låste, kontrollsumverifiserte versjoner av Modding API, SFCore/WavLib og original LanguageSupport ved installasjon. Den setter sammen den testede fork-DLL-en lokalt. LanguageSupports fontressurser distribueres ikke i denne utgivelsen. Ingen spillinstallasjon eller rå engelske tekstfiler trengs på byggserveren.

GUI-pakkene bruker fellesinstallatørens `libraries-only`-oppsett: den separate `bibliotek-kilder.zip` inneholder Qt/PySide6-kildene og deres byggedokumentasjon. Kildekoden til den låste fellesinstallatøren lenkes fra `licenses/Installer-SOURCE.txt`. Spillreleasen inneholder ikke en egen modifisert installatørkildepakke.

Den manuelle pakken inneholder `NO`-språkfilene, bruksanvisning og rettighetsinformasjon. Modbibliotekene installeres separat; se [BRUK.md](BRUK.md).

## Vedlikehold

Endre felles installasjonslogikk i `spill-pa-norsk-installer`, kjør testene for eksisterende spill og publiser en ny fellesrelease før submodulen oppdateres her. Hold språkfiler, låsefiler og avhengighetsversjoner synkronisert.

Originale spillfiler, engelske uttrekk, den lokale Silksong-referansen og spillkopier for testing hører hjemme i ignorerte lokale mapper. De skal ikke legges i repoet eller releasepakkene.

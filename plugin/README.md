# LanguageSupport-avhengighet

Oversettelsen bruker [mortelil/LanguageSupport](https://github.com/mortelil/LanguageSupport) uten kildekodeendringer. `dependency.json` låser commit og spill/API-versjon. Norsk tekst og språknavn ligger bare i `translation/NO`; den nye spillversjonen leser språknavnet fra `MainMenu/LANG_CURRENT`. Forken støtter også eldre pakker som bare har `LANG_<kode>`, ved å lage en alias i minnet når den nye oppføringen mangler.

Bygg med referanser fra en kompatibel spillkopi, .NET SDK og Python med forkens `tools/requirements.txt` installert:

```sh
python3 plugin/build.py --managed /sti/til/testkopi/hollow_knight_Data/Managed
```

Forken forventes som nabomappen `../LanguageSupport`; en annen plassering kan angis med `--repository`. Byggskriptet bruker en privat kopi av referansene under `plugin/build/references`, kaller forkens vanlige prosjektbygg og kopierer den ferdige DLL-en uten å endre den. Ingen installert spillmappe skrives til. Kildearkivet og `build.json` dokumenterer nøyaktig hvilken commit og DLL som er brukt.

Byggresultatet og kildearkivet under `plugin/build/` er bare for lokal bruk og skal ikke publiseres: de inneholder fontressurser med egne vilkår. Kjøretidsavhengigheter er Modding API v78, SFCore 1.5.16.2 og WavLib.

Den offentlige utgivelsen bruker i stedet en fontfri mal og henter nødvendige ressurser direkte fra originalutgiveren ved installasjon. Se [publiseringsbygget](../installer/README.md). Malen kan gjenskapes lokalt etter byggingen over med `python installer/tools/prepare_language_support.py`; skriptet kontrollerer at hele fontressursen er fjernet og at lokal gjenoppbygging gir den testede DLL-en.

# Kontroll av språkfiler

Verktøyene bruker bare standardbiblioteket i Python 3.10 eller nyere. Kjør kommandoene fra repoets rot. De leser språkfiler og endrer ikke spillet. Ingen originaltekster, spillkopi, fontpakke eller Silksong-fil følger med verktøyene.

## Kontroller den publiserte norske pakken

```sh
python3 scripts/validate_language_pack.py translation/NO
python3 -m unittest discover -s tests -p test_language_checks.py -v
```

Første kommando kontrollerer UTF-8, XML-format, arknavn og unike, ikke-tomme tekst-ID-er. Pakken i 0.1.0 har 36 ark og 4092 oppføringer. Testene kontrollerer også ID-ene mot repoets `installer/text-ids.json`, språknavnet og at ulike feil oppdages i små, oppdiktede eksempler.

Ark skal være flate `.txt`- eller `.xml`-filer med `<entries>` som rot og `<entry name="ID">tekst</entry>` som oppføringer. UTF-8 BOM godtas. Tom tekst kan være gyldig; tom ID er ugyldig. ID-en som er ett mellomrom i `Prompts`, skal beholdes. Formatering som `<br>` skal være escaped tekst i XML, ikke underelementer. To filer med samme arknavn, for eksempel `UI.txt` og `UI.xml`, avvises.

## Sammenlign med et lokalt originalspråk

Hvis du allerede har kompatible originalark lokalt, kan du sammenligne med dem. Verktøyene trekker ikke ut eller konverterer spillressurser. Bruk originalark fra samme spillversjon, og hold dem utenfor Git og publiserte pakker.

```sh
python3 scripts/validate_language_pack.py translation/NO --source /sti/til/EN --language-label NO
python3 scripts/audit_translation.py /sti/til/EN translation/NO --language-label NO --output local/translation-audit.json
```

`--language-label NO` tillater bare `MainMenu/LANG_NO` som ekstra norsk ID og krever at den finnes. `LANG_CURRENT` er en vanlig original-ID og skal fortsatt være med. Uten dette valget er ingen ekstra ID-er tillatt.

Den utvidede kontrollen sammenligner:

- ark, ID-er og den relative rekkefølgen på ID-ene;
- kontroll- og formateringstagger, i rekkefølge;
- plassholdere i klammeparenteser, som `{0}`, inkludert antall forekomster;
- antall linjeskift etter XML-lesing og uendrede numeriske konstanter;
- om en tekst med innhold er blitt tom eller bare mellomrom.

XML normaliserer vanlige CRLF-linjeskift ved lesing. Rapporten gjelder de leste tekstverdiene, ikke byteidentisk XML-formatering. Kontrollene dekker ikke alle mulige markørsyntakser; nye formater må vurderes særskilt.

JSON-sammendraget vises i terminalen. Med `--output` skrives en full UTF-8-rapport til valgt fil; nødvendige overmapper opprettes. Rapporten må ligge utenfor språkmapper, slik at den ikke overskriver et språkark. `--allow-partial` tillater manglende ark og ID-er i et arbeidsutkast, men skjuler ikke andre strukturfeil. `structure_complete` forblir usann ved ufullstendig dekning.

Skriptene returnerer 0 ved godkjent kontroll, 1 ved valideringsfeil og 2 ved feil kommandobruk. Med `--allow-partial` betyr returkode 0 at det ufullstendige utkastet består kontrollene som gjelder for det.

## Hva resultatet betyr

Strukturkontroll bekrefter ikke språklig kvalitet, konsekvent begrepsbruk, faktisk dialogrekkefølge eller at teksten passer i spillvinduet. Uendrede oppføringer kan være riktige navn og tall; tallet er ikke en oversettelsesprosent. Se [språkguiden](SPRAKGUIDE.md) og [begrepslista](BEGREPER.md) ved korrektur.

Originalarkene er ikke med i repoet. Den vanlige testkommandoen over kan derfor kontrollere publiserte ID-er og oppdiktede feiltilfeller, men gjør ikke en ny full sammenligning mot spillets originaltekster.

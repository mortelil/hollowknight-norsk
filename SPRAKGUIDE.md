# Språkguide for Hollow Knight

Vedlikeholdsguide for bokmålsoversettelsen, samordnet med utgave 0.1.0. [BEGREPER.md](BEGREPER.md) er den felles lista over begrepsvalg, kontekst og gjenværende spørsmål. Spilltekstene ligger i `translation/NO/`. Guiden er en redaksjonell føring; den betyr ikke at hver formulering i utgivelsen er ferdig korrekturlest.

Begrepsarbeidet bygger på den norske [Silksong-modden av K7Maylis](https://www.nexusmods.com/hollowknightsilksong/mods/667). Vi prøver å bruke felles norske begreper der betydningen er den samme; konkrete valg og forskjeller er samlet i [BEGREPER.md](BEGREPER.md).

## Tone og målgruppe

Skriv naturlig bokmål for spillere som tåler spillets mørke og gåtefulle tone. Bruk korte, tydelige formuleringer i menyer og opplæring. I dialog og innskrifter skal rytme, undertekst og figurens særpreg få plass. Bevar tvetydighet; ikke forklar mysterier eller legg til hensikter og relasjoner som originalen lar stå åpne.

Bruk «du» til spilleren. Unngå unødvendig engelsk ordstilling og stivt, høytidelig språk uten støtte i situasjonen. Humor kan være tørr, selvsikker eller underlig. Gjenskap virkningen av et ordspill når det er mulig, men noter valg som endrer et navn eller et gjennomgående uttrykk.

## Figurstemmer

Dette er arbeidsføringer som må vurderes mot den aktuelle replikken og scenen:

- Hornet: direkte, årvåken og myndig; korte, skarpe formuleringer.
- Quirrel: nysgjerrig og ettertenksom, med rom for mykere setninger.
- Elderbug: vennlig og jordnær; bevar nøling og samtalepreg.
- Cornifer: munter og engasjert; bevar kartmakerens entusiasme.
- Zote: selvhøytidelig og skråsikker; la overdrivelsene bære humoren.
- Historiske innskrifter og høytidelig fortellertekst: knapt og billedlig, med meningsbærende gjentakelser.
- Spillerfiguren: ikke legg til replikker eller tanker for å forklare handlingen.

## Navn og begreper

Behold produkttittelen **Hollow Knight**. Skikkelsen med samme engelske navn kan omtales på norsk; se begrepslista for de kontekstbestemte formene. Hornet, Quirrel, Cornifer, Hallownest og Dirtmouth beholdes. Flere beskrivende stedsnavn og titler er oversatt, så «behold alle egennavn» er ikke en generell regel.

Bruk valgene i [BEGREPER.md](BEGREPER.md) ved samme betydning. Bøy ordene naturlig: en amulett, amuletten; drømmenagle, drømmenaglen. Skill Hornets nål fra ridderens nagle. Endringer i et etablert begrep må vurderes på tvers av menyer, gjenstandsbeskrivelser, dialog og journal.

## Menyer, store bokstaver og tegnsetting

Bruk setningskapitalisering: «Nytt spill», «Norsk bokmål» og «Gjenopprett standardinnstillinger». Behold egennavn og tilsiktet fremheving. Utgivelsen bruker blant annet **SJEL** og store bokstaver i enkelte kontrollhenvisninger og bosstitler; ikke normaliser slike felt automatisk. Skriv ellers vanlige substantiv med liten forbokstav. «Tomhet» er en etikett, mens «tomhet» forekommer i løpende tekst.

Bruk sammenskriving: stålsjel, skyggespurt, amulettplass. Bruk norske anførselstegn «…». Bevar nøling og meningsbærende utelatelser; velg samme form for ellipser innen en teksttype. Knappeetiketter trenger normalt ikke punktum; hele forklarende setninger gjør det.

Knappehenvisninger skal samsvare med navnet på handlingen i kontrollmenyen. Bevar dynamiske knappemarkører; ikke erstatt dem med en fast tast eller kontrollerknapp.

## Teknisk tekstbehandling

Språkarkene er UTF-8 XML. Nøkkelen er **ark + tekst-ID**; samme ID i to ark er ikke nødvendigvis samme tekst. Behold alle ID-er bokstavelig, også ID-en som består av ett mellomrom i `Prompts`. Behold rekkefølgen i arkene, men ikke anta at den alene beskriver rekkefølgen på dialogen i spillet.

Bevar plassholdere som `{0}`, kontrollkoder, taggrekkefølge og linjeskift. Formatering er tekst inne i XML-oppføringen: skriv for eksempel `&lt;br&gt;` i filen når verdien skal inneholde `<br>`. Ikke gjør slike markører til XML-underelementer. Nye XML-spesialtegn må escapes korrekt.

`MainMenu/LANG_CURRENT` og `MainMenu/LANG_NO` skal begge være «Norsk bokmål». Den første brukes av den nye spillversjonen; den andre beholdes for kompatibilitet. Ikke kopier tags eller ID-er fra Silksong bare fordi de ligner.

Kort ned ved å omformulere, uten å miste betydning eller markører. Det finnes ingen bekreftet felles tegngrense for alle tekstbokser. Kontroller lange etiketter, delte bosstitler og navn med `<br>` i riktig visningskontekst. Skriptkontroll alene kan ikke bekrefte at teksten passer på skjermen.

## Videre korrektur

Les begrepslista, kontroller aktuell kontekst og kjør [kontrollskriptene](VALIDERING.md) før innsending. Merk spoilere i diskusjoner om historien og i skjermbilder av sene områder. Før nye begrepsvalg eller funn av inkonsekvens inn i begrepslista; unngå parallelle lister som kan komme i konflikt.

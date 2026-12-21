# Installer Hollow Knight på norsk

Krever Windows-utgaven av Hollow Knight **1.5.12620** fra Steam.

## Windows

1. Pakk ut hele mappa **HollowKnight-Norsk** og lukk spillet.
2. Åpne **Spill-pa-norsk.exe**.
3. Velg mappa med **hollow_knight.exe** og trykk **Installer norsk**.
4. Start spillet og velg **Norsk bokmål** under **Innstillinger → Spill → Språk**.

Første installasjon krever internett. Installatøren henter Modding API, SFCore, WavLib og nødvendige LanguageSupport-filer fra de offisielle prosjektene. Nedlastede filer mellomlagres for senere installasjon.

## Linux / Proton / SteamOS

1. Velg Hollow Knight i Steam → **Egenskaper → Kompatibilitet**, og velg å bruke Proton. La Steam laste ned Windows-utgaven.
2. På Steam Deck: bytt til skrivebordsmodus.
3. Pakk ut Linux-pakken, åpne **Spill-pa-norsk** og følg trinnene over.

Det trengs ingen ekstra Steam-startalternativer. Velg Proton for hver Steam-konto som skal bruke oversettelsen. Installatøren endrer ikke Steam-innstillingene.

## Manuell installasjon

Den manuelle pakken inneholder bare språkfilene. Den krever **Modding API v78**, **SFCore 1.5.16.2 med WavLib** og [vår LanguageSupport-fork](https://github.com/mortelil/LanguageSupport) for 1.5.12620 fra før. Den grafiske installatøren ordner dette oppsettet ved første installasjon.

Pakk ZIP-en ut ved siden av **hollow_knight.exe**. Språkfilene skal ligge i:

```
hollow_knight_Data/Managed/Mods/LanguageSupport/LanguageSupport/NO/
```

Start spillet og velg **Norsk bokmål**.

## Fjerne norsk

Velg engelsk i spillet og avslutt det. Åpne installatøren og trykk **Fjern norsk**. Modding API, andre modder og lagrede spill beholdes.

Ved manuell installasjon: fjern bare `NO`-mappa vist over. Behold de andre språkmappene og modbibliotekene.

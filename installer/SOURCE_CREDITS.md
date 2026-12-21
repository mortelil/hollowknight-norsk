# Biblioteker og kilder

Hollow Knight og spillets originale innhold tilhører Team Cherry. Du trenger en egen spillkopi.

## LanguageSupport

Vi bruker [vår kompatibilitetsfork av LanguageSupport](https://github.com/mortelil/LanguageSupport/tree/8a623895037a1cf782cb840c8e31b0192a3873cf), basert på [SFGrenades originalprosjekt](https://github.com/SFGrenade/LanguageSupport). Koden er lisensiert under EUPL-1.2, Copyright © 2025 SFGrenade. Forkens kompatibilitetsendringer for Hollow Knight 1.5.12620 og eldre språkpakker er gjort i desember 2026. De norske tekstene ligger separat fra modkoden.

- [Tilsvarende kildekode, låst commit](https://github.com/mortelil/LanguageSupport/tree/8a623895037a1cf782cb840c8e31b0192a3873cf)
- [Kodelisens](https://github.com/mortelil/LanguageSupport/blob/8a623895037a1cf782cb840c8e31b0192a3873cf/LICENSE), også vedlagt som `licenses/EUPL-1.2.txt`

Fontressursene har egne vilkår fra SFGrenade og The Noto Project Authors. De følger ikke med våre nedlastinger, verken som fontpakke, innebygd DLL-ressurs eller kildearkiv. Klargjøringen henter [originalmodden 1.5.1.6](https://github.com/SFGrenade/LanguageSupport/releases/tag/v1.5.1.6) direkte fra utgiveren og tilpasser fontressursen lokalt for bruk i LanguageSupport. Den medfølgende DLL-malen har nullstilte fontdata. Vilkårene er gjengitt i `licenses/LanguageSupport-Font-NOTICE.txt`.

## Hollow Knight Modding API

[Modding API 1.5.12620-78](https://github.com/hk-modding/api/releases/tag/1.5.12620-78) lastes ned fra prosjektets offisielle utgivelse. API-koden er MIT-lisensiert, Copyright © 2017 seanpr96, iamwyza, firzen. API-pakken inneholder også spillavledede og tredjepartsfiler; MIT-lisensen for API-koden erstatter ikke rettighetene til disse. Originale spillfiler følger ikke med vårt repo eller våre publiserte pakker.

- [API-kildekode for den låste versjonen](https://github.com/hk-modding/api/tree/1.5.12620-78)
- [API-lisens](https://github.com/hk-modding/api/blob/1.5.12620-78/LICENSE), også vedlagt som `licenses/ModdingAPI-MIT.txt`

## SFCore og WavLib

Takk til SFGrenade for [SFCore 1.5.16.2](https://github.com/SFGrenade/SFCore/releases/tag/v1.5.16.2) og [WavLib 1.1.9](https://github.com/SFGrenade/WavLib/releases/tag/v1.1.9). Begge er EUPL-1.2-lisensiert. SFCore: Copyright © 2025 SFGrenade. WavLib: Copyright © 2024 SFGrenade. Bibliotekene brukes uendret.

- [SFCore-kildekode](https://github.com/SFGrenade/SFCore/tree/v1.5.16.2) og [lisens](https://github.com/SFGrenade/SFCore/blob/v1.5.16.2/LICENSE)
- [WavLib-kildekode](https://github.com/SFGrenade/WavLib/tree/v1.1.9) og [lisens](https://github.com/SFGrenade/WavLib/blob/v1.1.9/LICENSE)
- EUPL-1.2 er også vedlagt som `licenses/EUPL-1.2.txt`.

## Installatør og lokal klargjøring

Installatøren bygger på [Spill på norsk – felles installatør](https://github.com/mortelil/spill-pa-norsk-installer), under MIT-lisensen. Den bruker PySide6/Qt med utskiftbare dynamiske biblioteker. Tilhørende lisensopplysninger og Qt/PySide-kilder leveres med installatørens distribusjon. Byggadapteren låser en testet versjon av fellesinstallatøren; ingen egen modifisert kopi av installatørkoden legges ved spillreleasen.

Lokal fontklargjøring bruker [UnityPy 1.25.4](https://github.com/K0lb3/UnityPy), under MIT-lisensen, og [python-lz4 4.4.5](https://github.com/python-lz4/python-lz4/tree/v4.4.5) med medfølgende LZ4 1.9.4. Lisensene til disse og øvrige Python-/Qt-avhengigheter følger med installatørens lisensmappe. Fontdata blir behandlet lokalt og sendes ikke til oss.

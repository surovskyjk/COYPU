# 10 Formáty souborů

[Obsah](index.md) · Předchozí: [Projekty, exporty a nastavení](09-projects-and-exports.md) · Další: [Řešení problémů a časté dotazy](11-troubleshooting.md)

Tato kapitola uvádí soubory, které COYPU čte a zapisuje. Všechny textové soubory jsou v kódování UTF-8.

| Přípona | Obsah | Čtení | Zápis |
|---|---|---|---|
| `.xml` | osa v LandXML | **Projekt** › **Otevřít** / **Připojit** › **LandXML**, zdroje trati v dávce | **Projekt** › **Export** › **LandXML** |
| `.xml` | traťové rychlosti XML TTP | **Projekt** › **Otevřít** / **Připojit** › **XML TTP** | – |
| `.coypu` | projekt COYPU | **Otevřít**, **Nedávné projekty** | **Uložit**, **Uložit jako** |
| `.coypu.bak` | záložní snímek | při spuštění, po potvrzení | každých pět minut, dokud existují neuložené změny |
| `.csv` | mezní hodnoty, ručně zadané rychlosti, vozidla, zastávky | tlačítka pro import v dialozích | tlačítka pro export v dialozích |
| `.csv` | reporty, matice scénářů, přehled posunů, data grafů | – | exportní příkazy |
| `.txt`, `.pdf`, `.md`, `.tex` | reporty | – | export reportů |
| `.png`, `.svg` | grafy | – | místní nabídka grafu, archiv ZIP dávky |
| `.json` | předvolby, předvolby dávky | **Import** (**Předvolby**), **Načíst předvolbu...** | **Export** (**Předvolby**), **Uložit předvolbu...** |
| `.zip` | výsledky dávky | – | **Dávka** › **Export ZIP** |

## LandXML

COYPU čte soubory LandXML (zapisuje verzi 1.2) a rozpoznává je podle kořenového elementu `LandXML`. Ze zvolené
osy načte:

- směrové řešení: prvky `Line`, `Spiral` a `Curve` z `CoordGeom` s jejich `staStart`, délkou, poloměry a body
  `Start`, `End`, `PI` a `Center`,
- převýšení: každý `CantStation` se `station` a `appliedCant` (mm); bez bodů převýšení je převýšení nulové,
- podélný profil: staničení a výšku každého `PVI` a `CircCurve`; bez profilu je kolej vodorovná.

Staničení jsou v souboru v metrech a COYPU je zobrazuje v kilometrech. Souřadnicový systém se ze souboru
nepřebírá: nastavte ho před načtením v **Nastavení mapy** (viz [Mapa](03-loading-and-map.md#mapa)).

Export do LandXML popisuje oddíl [Export osy do LandXML](09-projects-and-exports.md#export-osy-do-landxml).

## XML TTP

Soubory XML TTP se rozpoznávají podle kořenového elementu `ArrayOfTab6b`. COYPU načte každý rychlostník: jeho
polohu z elementu `umisteni` (km, desetinná čárka je dovolena) a jeho rychlost z `rychlostnikN` (km/h).
Záznamy, které nejsou čísly, se přeskočí.

## Tabulky mezních hodnot (CSV)

**Nastavení pro GPK** › **Exportovat do CSV** zapíše všechny čtyři tabulky do jednoho souboru s čárkou jako
oddělovačem. První řádek je hlavička `Section,Col1,Col2,Col3,Col4,Col5,Col6,Col7,Col8`. Každý další řádek
začíná názvem tabulky a pokračuje sloupci této tabulky v pořadí jako v dialogu:

| První sloupec | Další sloupce |
|---|---|
| `I` | V_from, V_to [km/h], I_std, I_lim, I_max [mm] |
| `DI` | V_from, V_to [km/h], dI_std, dI_lim, dI_max [mm] |
| `nLin` | V_from, V_to [km/h], n_n / V, n_n, n_lim / V, n_lim, n_min / V, n_min [-] |
| `nILin` | V_from, V_to [km/h], nI_n / V, nI_lim / V, nI_min / V [-] |

Příklad (první řádky výchozích hodnot):

```csv
Section,Col1,Col2,Col3,Col4,Col5,Col6,Col7,Col8
I,0,79,80,100,130
DI,0,100,50,85,100
nLin,0,80,10,500,6,500,6,400
nILin,0,160,10,4,4
```

**Načíst z CSV** čte stejné uspořádání. Řádky neznámé tabulky nebo s příliš malým počtem sloupců se přeskočí;
tabulka, která v souboru nemá žádný řádek, si ponechá své současné hodnoty.

## Ručně zadané rychlosti (CSV)

**Nastavení rychlostí** › **Exportovat do CSV** zapíše hlavičku `Station,Speed` a jeden řádek pro každé
omezení: staničení [km] a rychlost [km/h]. **Načíst z CSV** přeskočí první řádek a z každého dalšího řádku
načte první dva sloupce.

## Vozidlo (CSV)

Každé vozidlo katalogu je jeden soubor s čárkou jako oddělovačem ve složce `vehicles`; **Exportovat vozidlo do
CSV** a **Importovat vozidlo z CSV** v dialogu **Nastavení parametrů vozidla** používají stejný formát. První
řádek je hlavička `Section,Col1,Col2,Col3,Col4,Col5,Col6`. Další řádky:

| První sloupec | Další sloupce | Význam |
|---|---|---|
| `Meta` | klíč, hodnota | `vehicleName`, `maxSpeedKmh` [km/h], `massTonnes` [t], `lengthM` [m], `brakeDecelMs2` [m/s²], `maxTractiveForceKN` [kN], `rotMassFactor` [-], `maxCantDeficiencyMm` [mm] |
| `Param` | název, součinitel rotačních hmot, hmotnost [t], délka [m] | parametry vozidla |
| `Res` | název, A, B, C | jízdní odpor o = A + B·v + C·v² [N/kN], v v km/h |
| `Trac` | název, V_from, V_to [km/h], b0, b1, b2 | jedno rychlostní pásmo tažné síly F = b0 + b1·v + b2·v² [kN] |

Příklad (zkráceno z jednoho dodávaného vozidla):

```csv
Section,Col1,Col2,Col3,Col4,Col5,Col6
Meta,vehicleName,DMU BR 650 (CD 840)
Meta,maxSpeedKmh,120
Meta,massTonnes,48.5
Meta,lengthM,25.5
Meta,brakeDecelMs2,0.45
Meta,maxTractiveForceKN,68.0
Meta,maxCantDeficiencyMm,130
Param,DMU BR 650 (CD 840),1.04,48.5,25.5
Res,DMU BR 650 (CD 840),1.631,0,0.000601
Trac,DMU BR 650 (CD 840),0,21.3,68,0,0
Trac,DMU BR 650 (CD 840),21.3,37.8,111.8909091,-2.060606061,0
```

Řádky `Meta` jsou nepovinné; kde chybějí, název, hmotnost a délka se převezmou z řádku `Param`, brzdné
zpomalení je 0,45 m/s², maximální nedostatek převýšení 150 mm, součinitel rotačních hmot 1,08 a maximální
rychlost je horní mez posledního pásma `Trac`. Liší-li se řádek `Meta` od řádku `Param`, platí řádek `Meta`.

## Zastávky (CSV)

**Nastavení zastávek** › **Exportovat do CSV** zapíše tuto hlavičku a jeden řádek pro každou zastávku:

```csv
stopName,stationingKm,dwellTimeS,municipalityName,population,stopInOs,stopInSp,stopInEx
Neratovice,0.376,30,,,1,1,1
Chlumín,5.038,30,,,1,0,0
Netřeba,7.611,30,,,1,0,0
```

| Sloupec | Obsah |
|---|---|
| `stopName` | název zastávky |
| `stationingKm` | staničení [km] |
| `dwellTimeS` | doba stání [s] |
| `municipalityName`, `population` | nepovinné; počet obyvatel řídí automatické pravidlo pro Sp |
| `stopInOs`, `stopInSp`, `stopInEx` | `1` = zastávka je ve vzoru, `0` = není |

**Načíst z CSV** (a **Přidat zastavovací vzor...** v dávce) je tolerantní:

- oddělovač se rozpozná sám: středník, tabulátor nebo čárka; desetinná čárka je přípustná,
- na pořadí sloupců nezáleží a přijímají se i jiné podoby hlavičky, například `name`, `chainage`, `km`,
  `dwell`, `municipality`, `obec`, `inhabitants`, `obyvatel`, `Os`, `Sp`, `Ex` (velikost písmen, mezery
  a podtržítka se nerozlišují),
- příznaky vzorů mohou být `1`/`0`, `true`/`false`, `yes`/`no`, `ano`/`ne`, `x`; prázdný příznak znamená, že
  rozhodne automatické pravidlo (viz [Zastávky a zastavovací vzory](06-vehicles-and-stops.md#zastávky-a-zastavovací-vzory));
  příznak, který je s pravidlem v rozporu, se zachová jako ruční změna,
- chybějící doba stání se nahradí hodnotou **Výchozí doba stání [s]**,
- soubor bez rozpoznatelné hlavičky se čte ve starším formátu: staničení [km], doba stání [s], název, například:

  ```csv
  Station,Dwell Time,Name
  0.376,30,Neratovice
  5.038,30,Chlumín
  ```

## Matice scénářů (CSV)

**Exportovat matici scénářů do CSV** (výchozí název `scenario_matrix.csv`) zapíše jeden řádek pro každý úsek
každého scénáře (a jeden řádek pro scénář bez úseků). Prvních 13 sloupců popisuje scénář a opakuje se na každém
jeho řádku, posledních 8 popisuje úsek:

| Sloupec | Obsah |
|---|---|
| `scenarioId` | `<profil>\|v<index vozidla>\|<vzor>\|<směr>`, například `150\|v0\|Os\|forward` |
| `profileKey` | `TTP`, `100`, `130`, `150` nebo `K` |
| `vehicleIndex`, `vehicleName` | pozice vozidla (0 = vozidlo 1) a jeho název |
| `patternKey` | `Os`, `Sp` nebo `Ex` |
| `direction`, `directionLabel` | `forward` (rostoucí staničení) nebo `reverse` a jeho popisek |
| `status` | `ok`, `notCertified`, `zeroSpeedSection`, `noTrackData`, `tooFewStops` nebo `trainTooLong` |
| `rawTotalRunS`, `rawOriginDestS`, `rawRunningS`, `dwellTotalS`, `scheduledOriginDestS` | časy celé jízdy [s] |
| `fromStopId`, `toStopId` | identifikátory zastávek (`s001`, …) úseku |
| `fromStationingKm`, `toStationingKm`, `lengthKm` | poloha a délka úseku [km] |
| `rawRunS`, `scheduledRunS`, `dwellAtToS` | čistá jízdní doba úseku, jeho jízdní doba podle jízdního řádu a doba stání na jeho konci [s] |

## Projektový soubor COYPU

Soubor `.coypu` je archiv ZIP:

| Položka | Obsah |
|---|---|
| `project.json` | celý stav projektu (verze formátu 2): vlastnosti projektu, osa, zastávky, nastavení a vozidla, vypočtené výsledky, stav okna a mapy |
| `assets/<číslo>_<název souboru>` | text každého importovaného souboru LandXML a XML TTP |
| `karto/dataset.json` | datová sada pro COYPU Karto (verze schématu 1), pokud ji bylo možné sestavit |

`karto/dataset.json` je kompaktní objekt JSON s jednotkami (staničení v km, délky v m, časy v s, rychlosti
v km/h) a bloky `line`, `crs`, `centerline` (po 10 m, se zeměpisnou šířkou a délkou a se zdrojovými
souřadnicemi), `chainageMap`, `keyPoints`, `stops`, `stopPatterns`, `speedProfiles`, `vehicles` a
`travelTimes` (matice scénářů; `status` je `missing`, pokud matice nebyla spuštěna, a `stale`, pokud je
zastaralá). COYPU sám tuto položku nikdy nečte.

Záložní snímek (`.coypu.bak`) má stejný formát.

## Předvolby a předvolby dávky

- **Předvolby** (karta **Nastavení**) jsou soubory JSON s rozvržením okna, motivem, jednotkami, seznamem příkazů
  s aliasy a zkratkami, nastavením plovoucího příkazového vstupu a katalogovými názvy vozidel.
- **Předvolby dávky** (**Uložit předvolbu...** v dialogu **Dávkové zpracování**) jsou soubory JSON s celou
  konfigurací dávky, včetně cest k souborům LandXML a zastávek každého zastavovacího vzoru.

## Reporty

Report geometrie a report vozidla lze uložit jako text (`.txt`), PDF, Markdown (`.md`), LaTeX (`.tex`) nebo
CSV. V souboru CSV reportu geometrie je každý řádek reportu jedním řádkem jediného sloupce; CSV reportu vozidla
obsahuje tabulku jízdy se všemi vypočtenými body. Strukturu archivu ZIP dávky popisuje
[kapitola 8](08-batch.md#export-dávky-do-archivu-zip).

---

[Obsah](index.md) · Předchozí: [Projekty, exporty a nastavení](09-projects-and-exports.md) · Další: [Řešení problémů a časté dotazy](11-troubleshooting.md)

# 4 Návrh převýšení a rychlostní profily

[Obsah](index.md) · Předchozí: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md) · Další: [Optimalizace osy](05-optimisation.md)

Jakmile je osa načtena, COYPU navrhne převýšení D každého prvku a odvodí nedostatek převýšení I a dovolenou
rychlost. Všechny příkazy této kapitoly jsou na kartě **Geometrie** pásu karet.

![Karta Geometrie pásu karet](../img/04-ribbon-geometry.png)

| Tlačítko | Co dělá |
|---|---|
| **Navrhnout převýšení** | Navrhne převýšení a spočítá rychlosti (<kbd>Ctrl</kbd>+<kbd>G</kbd>). |
| **Posoudit stávající** | Ponechá převýšení ze souboru a spočítá rychlosti (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>). |
| **Meze normy…** | Mezní hodnoty normy, viz [Mezní hodnoty GPK](#mezní-hodnoty-gpk). |
| **Přístup…** | Které hodnoty normy návrh použije, viz [Návrhový přístup](#návrhový-přístup). |
| **Ruční rychlosti…** | Dovolené rychlosti zadané ručně, viz [Ručně zadané rychlosti](#ručně-zadané-rychlosti). |
| **Optimalizovat osu…**, **Původní osa**, **Posuny osy…** | Viz [Optimalizace osy](05-optimisation.md). |
| **Report** | Ukáže report geometrie. |
| **Export** | **Exportovat report geometrie…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>E</kbd>); volba **Přidat posuny do reportu** je ve výchozím stavu zapnuta. |
| **Vymazat** | **Vymazat vypočítané převýšení** nebo **Vymazat vypočítané rychlosti**. |

## Jak výpočet funguje

COYPU pracuje se vztahem mezi převýšením D [mm], nedostatkem převýšení I [mm], rychlostí v [km/h] a křivostí
1/R [1/m]:

D + I = 11,8 · v² / R

Pro každý prvek řešič začne na **výchozí zkušební rychlosti** v_init a snižuje ji o **krok snižování rychlosti**,
dokud rychlost, kterou mezní hodnoty dovolují, neodpovídá zkušební rychlosti. Přitom udržuje sklon
vzestupnice na přechodnicích (n), rychlost změny nedostatku převýšení (nI) a náhlou změnu nedostatku
převýšení (ΔI) v mezích okna **Mezní hodnoty GPK**. Protože sestup začíná na v_init, **žádná navržená
rychlost není nikdy vyšší než v_init** (ve výchozím stavu 120 km/h). Chcete-li zkoumat vyšší rychlosti,
v_init zvyšte.

Výpočet vytvoří čtyři rychlostní profily. Liší se největším nedostatkem převýšení, který připouštějí:

| Rychlostní profil | Mez nedostatku převýšení | Typické použití |
|---|---|---|
| **V100 [km/h]** | 100 mm | konvenční vozidla s nízkým schváleným I |
| **V130 [km/h]** | 130 mm | |
| **V150 [km/h]** | 150 mm | výchozí profil |
| **VK (naklápěcí vlak) [km/h]** | 240 mm | vozidla s naklápěcí skříní |

V každém profilu platí také mez z tabulky mezních hodnot, účinná mez je tedy menší z obou. Pátý profil,
**Traťová rychlost z TTP**, je jen traťová rychlost načtená ze souboru XML TTP (viz
[Načtení traťových rychlostí z XML TTP](03-loading-and-map.md#načtení-traťových-rychlostí-z-xml-ttp)).

Profil zvolený v kterémkoli seznamu **Rychlostní profil** (na kartě **Simulace** nebo ve statistice
trati) je jediný aktivní profil celé aplikace: řídí se jím list, jízda, statistika i barvy
mapy.

## Výpočet návrhu a skutečného stavu

1. Načtěte osu (viz [Načtení osy z LandXML](03-loading-and-map.md#načtení-osy-z-landxml)).
2. Zkontrolujte nastavení popsaná níže (**Meze normy…**, **Přístup…**). Pro první výpočet stačí výchozí
   hodnoty.
3. Na kartě **Geometrie** klikněte na **Navrhnout převýšení** (<kbd>Ctrl</kbd>+<kbd>G</kbd>), chcete-li navrhnout nové
   převýšení, nebo na **Posoudit stávající** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>), chcete-li ponechat
   převýšení ze souboru LandXML.
4. Počkejte, až stavový řádek ukáže *Převýšení a rychlosti spočítány*. Krok **Návrh převýšení** vlevo dostane
   zatržítko.

| Režim | Co dělá |
|---|---|
| **Navrhnout převýšení** | Navrhne nové převýšení D pro profil V150 (I = 150 mm) a s tímto převýšením odvodí I a rychlost všech čtyř profilů. |
| **Posoudit stávající** | Ponechá převýšení D načtené z bodů převýšení souboru LandXML (nulové tam, kde soubor žádné nemá) a odvodí I a rychlost všech čtyř profilů. Po optimalizaci osy není k dispozici, protože zřízené převýšení patří k importované geometrii. |

Záporný nedostatek převýšení znamená přebytek převýšení: převýšení je vyšší než rovnovážné převýšení při
dovolené rychlosti. Zobrazuje se i vykazuje se znaménkem a nepočítá se jako rychlostní rezerva.

Pokud řešič ve svém čase a počtu kroků nedosáhne ustálené rychlosti, krok uvádí *Jen předběžně* a panel **Prvek** ukáže
*Návrh pro … je jen předběžný.* s názvy profilů. Zvyšte **Krok snižování rychlosti** nebo snižte **Výchozí zkušební
rychlost** a výpočet spusťte znovu.

Příkazy **Vymazat vypočítané převýšení** a **Vymazat vypočítané rychlosti** v nabídce **Vymazat** smažou vypočtené převýšení a nedostatek
převýšení, resp. vypočtené rychlostní profily a výsledky simulace. Načtená osa zůstane.

## Mezní hodnoty GPK

Klikněte na **Meze normy…**. Seznam vlevo v okně **Mezní hodnoty GPK** má část **Výpočet** se čtyřmi hodnotami a pod
nadpisem **Meze podle rychlosti** čtyři tabulky. Okno ukazuje vždy jednu z nich.

![Okno Mezní hodnoty GPK s tabulkou nedostatku převýšení](../img/04-track-geometry-settings.png)

| Pole | Výchozí | Význam |
|---|---|---|
| **Největší převýšení D max [mm]** | 150 | Největší převýšení, které návrh smí použít. |
| **Výchozí zkušební rychlost [km/h]** | 120 | Zkušební rychlost, od které řešič začíná; zároveň nejvyšší možný výsledek. |
| **Krok snižování rychlosti [km/h]** | 5,0 | O kolik se rychlost v každém kroku sníží; rychlosti se zaokrouhlují dolů na tento krok. Musí být větší než nula. |
| **Nejvyšší počet kroků výpočtu** | 50 | Nejmenší počet kroků; COYPU ho zvýší, pokud vzdálenost od v_init vyžaduje více kroků. |

Tabulky jsou rychlostní pásma (**V od [km/h]**, **V do [km/h]**) s jedním sloupcem pro každý návrhový přístup:

- **Nedostatek převýšení I** – **I std**, **I lim**, **I max** [mm],
- **Náhlá změna nedostatku převýšení ΔI** – **ΔI std**, **ΔI lim**, **ΔI max** [mm],
- **Součinitel sklonu vzestupnice n** – pro každý přístup součinitel násobený rychlostí (**n std / V**, **n lim / V**,
  **n min / V**) a absolutní dolní mez (**n std**, **n lim**, **n min**); platí větší z obou,
- **Součinitel změny nedostatku převýšení nI** – **nI std / V**, **nI lim / V**, **nI min / V**.

Hodnotu upravíte dvojklikem na buňku. **Exportovat do CSV…** uloží všechny čtyři tabulky do jednoho souboru CSV
a **Načíst z CSV…** je načte zpět (formát souboru viz [Formáty souborů](10-file-formats.md#mezní-hodnoty-csv)).
Změny potvrdíte kliknutím na **Použít meze**. Ukládají se do projektu. Hodnota, která není číslo, se označí červeně
a okno zůstane otevřené, dokud ji neopravíte.

## Návrhový přístup

Klikněte na **Přístup…**. V okně **Návrhový přístup** zvolte pro každou ze čtyř veličin (I, ΔI, n, nI), který sloupec
mezních hodnot se použije: **Standardní**, **Limitní** nebo **Minimální nebo maximální**.

![Okno Návrhový přístup](../img/04-design-approach.png)

Návrh rozšiřují dvě volby:

- **Nepoužít omezení D ≤ (R − 50)/1,5** – ve výchozím stavu je převýšení v oblouku o poloměru
  R [m] omezeno také hodnotou (R − 50) / 1,5 mm. Zaškrtnutím toto omezení vypnete.
- **Vyrovnat převýšení v inflexních bodech (L1 : L2 = D1 : D2)** – tam, kde se stýkají přechodnice dvou protisměrných
  oblouků, COYPU sníží převýšení na strmější ze dvou vzestupnic tak, aby D1/D2 = L1/L2 a obě vzestupnice měly
  stejný sklon.

Klikněte na **Použít hodnoty**. Volba platí pro další výpočet.

## Ručně zadané rychlosti

**Ruční rychlosti…** otevřou tabulku staničení (**Staničení [km]**) a rychlostí (**Dovolená rychlost V [km/h]**).
K úpravám slouží **Přidat řádek**, **Odebrat řádek**, **Načíst z CSV…** a **Exportovat do CSV…**, změny potvrdíte
tlačítkem **Použít rychlosti**. Tyto rychlosti nejsou výsledkem návrhu: použije je jen vozidlo, které má pole **Dovolené
rychlosti pro jízdu** nastaveno na **Ručně zadané rychlosti** (viz [Vozidla](06-vehicles-and-stops.md#vozidla)).

## Čtení výsledků

List trati ukazuje výsledky podle staničení:

- **Směrové poměry**: křivost s poloměry oblouků v metrech, pravé oblouky nad čarou a levé pod ní,
- **Převýšení**: navržené převýšení D jako plocha, nedostatek převýšení I aktivního rychlostního profilu čárkovaně
  a jejich meze,
- **Niveleta**: nadmořská výška a v záhlaví sklon pod kurzorem,
- **Rychlost**: dovolená rychlost V aktivního rychlostního profilu a po výpočtu jízdy rychlost v každého vozidla.

![List trati po návrhu: směrové poměry, převýšení s nedostatkem převýšení, niveleta a dovolená rychlost](../img/04-track-sheet.png)

Tlačítko **…** vedle řádku v levém sloupci otevře nabídku jeho datových řad. S volbou **Jen hlavní řady** se řádek řídí
aktivním rychlostním profilem. Jednotlivé řady zapněte, chcete-li porovnat nedostatek převýšení nebo dovolenou rychlost
několika profilů, nebo vidět převýšení ze souboru.

![Nabídka řádku Převýšení s datovými řadami](../img/04-row-menu.png)

Oranžový trojúhelník v listu označuje místo ke kontrole, například dovolenou rychlost, která na několika metrech prudce
klesne. Důvod uvádí panel **Prvek**. Při volbě **Podle rychlosti** v ovládání mapy mapa obarví osu podle rychlosti
aktivního profilu.

## Report geometrie

1. Na kartě **Geometrie** klikněte na **Report**. Uprostřed okna se otevře stránka **Report**.
2. Přečtěte si report: pro každý prvek uvádí typ, rozsah staničení, délku, poloměr a pro každý profil rychlost,
   D, I, sklon vzestupnice n, nI, ΔI, rychlosti změny dD/dt a dI/dt a využití mezí D a I (**Využití D**,
   **Využití I**). Přechodnice s náhlou změnou nedostatku převýšení mají vlastní řádky. Report končí
   statistikou omezujících činitelů a extrémy geometrických parametrů pro každý profil.
3. Chcete-li ho uložit, klikněte na **Export** › **Exportovat report geometrie…** a zvolte typ souboru: text (`.txt`), PDF, Markdown (`.md`),
   LaTeX (`.tex`) nebo CSV.

Report neaktuálního návrhu nelze exportovat. Nejdřív návrh spočítejte znovu.

Je-li aktivní optimalizace osy a zapnuta volba **Přidat posuny do reportu**, report končí přehledem posunů z optimalizace.

![Report geometrie na stránce Report](../img/04-geometry-report.png)

Do listu se vrátíte kliknutím na **List trati** na kartě **Zobrazení**.

---

[Obsah](index.md) · Předchozí: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md) · Další: [Optimalizace osy](05-optimisation.md)

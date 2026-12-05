# 4 Návrh převýšení a rychlostní profily

[Obsah](index.md) · Předchozí: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md) · Další: [Optimalizace osy](05-optimisation.md)

Jakmile je osa načtena, COYPU navrhne převýšení D každého prvku a odvodí nedostatek převýšení I a dovolenou
rychlost. Všechny příkazy této kapitoly jsou na kartě **Geometrie** pásu karet.

![Karta Geometrie pásu karet](../img/04-ribbon-geometry.png)

| Skupina | Tlačítko | Úplný název (bublinová nápověda) |
|---|---|---|
| **Výpočet** | **Návrh** | *Vypočítat D, I a odpovídající rychlosti* (<kbd>Ctrl</kbd>+<kbd>G</kbd>) |
| | **Skutečnost** | *Vypočítat I a odpovídající rychlosti, D se nemění* (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>) |
| **Vyčistit** | **Převýšení** / **Rychlosti** | *Vyčistit vypočítané převýšení* / *Vyčistit vypočítané rychlosti* |
| **Konfigurace** | **Mezní hodnoty** | *Nastavení pro GPK* |
| | **Přístup** | *Návrhový přístup* |
| | **Rychlosti** | *Nastavení rychlostí* |
| **Optimalizace** | **Optimalizovat**, **Vymazat opt.**, **Posuny**, **Graf pos.** | viz [Optimalizace osy](05-optimisation.md) |
| **Report** | **Report** / **Export** | *Report - Geometrie* / *Exportovat report geometrie* |
| | **Sekce pos.** | *Připojit přehled posunů* (ve výchozím stavu zapnuto) |

## Jak výpočet funguje

COYPU pracuje se vztahem mezi převýšením D [mm], nedostatkem převýšení I [mm], rychlostí v [km/h] a křivostí
1/R [1/m]:

D + I = 11,8 · v² / R

Pro každý prvek řešič začne na **výchozí rychlosti v_init** a snižuje zkušební rychlost po **kroku iterace**,
dokud rychlost, kterou mezní hodnoty dovolují, neodpovídá zkušební rychlosti. Přitom udržuje sklon
vzestupnice na přechodnicích (n), rychlost změny nedostatku převýšení (nI) a náhlou změnu nedostatku
převýšení (deltaI) v mezích dialogu **Nastavení pro GPK**. Protože sestup začíná na v_init, **žádná navržená
rychlost není nikdy vyšší než v_init** (ve výchozím stavu 120 km/h). Chcete-li zkoumat vyšší rychlosti,
v_init zvyšte.

Výpočet vytvoří čtyři rychlostní profily. Liší se největším nedostatkem převýšení, který připouštějí:

| Rychlostní profil | Mez nedostatku převýšení | Typické použití |
|---|---|---|
| **V100 [km/h]** | 100 mm | konvenční vozidla s nízkým schváleným I |
| **V130 [km/h]** | 130 mm | |
| **V150 [km/h]** | 150 mm | výchozí profil |
| **VK (Naklápěcí vlak) [km/h]** | 240 mm | vozidla s naklápěcí skříní |

V každém profilu platí také mez z tabulky mezních hodnot, účinná mez je tedy menší z obou. Pátý profil,
**Traťová rychlost z TTP**, je jen traťová rychlost načtená ze souboru XML TTP (viz
[Načtení traťových rychlostí z XML TTP](03-loading-and-map.md#načtení-traťových-rychlostí-z-xml-ttp)).

Profil zvolený v kterémkoli seznamu **Rychlostní profil** (na kartě **Simulace**, nad grafem geometrie, ve
statistice trati) je jediný aktivní profil celé aplikace: řídí se jím grafy, simulace, statistika i obarvení
mapy.

## Výpočet návrhu a skutečného stavu

1. Načtěte osu (viz [Načtení osy z LandXML](03-loading-and-map.md#načtení-osy-z-landxml)).
2. Zkontrolujte nastavení popsaná níže (**Mezní hodnoty**, **Přístup**). Pro první výpočet stačí výchozí
   hodnoty.
3. Na kartě **Geometrie** klikněte na **Návrh** (<kbd>Ctrl</kbd>+<kbd>G</kbd>), chcete-li navrhnout nové
   převýšení, nebo na **Skutečnost** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>), chcete-li ponechat
   převýšení ze souboru LandXML.
4. Počkejte, až stavový řádek ukáže *Jádro: Geometrie spočtena*. Krok **6. Návrh převýšení (GPK)** v panelu
   **Postup práce** zezelená.

| Režim | Co dělá |
|---|---|
| **Návrh** | Navrhne nové převýšení D pro profil V150 (I = 150 mm) a s tímto převýšením odvodí I a rychlost všech čtyř profilů. |
| **Skutečnost** | Ponechá převýšení D načtené z bodů převýšení souboru LandXML (nulové tam, kde soubor žádné nemá) a odvodí I a rychlost všech čtyř profilů. Po optimalizaci osy není k dispozici, protože zřízené převýšení patří k importované geometrii. |

Záporný nedostatek převýšení znamená přebytek převýšení: převýšení je vyšší než rovnovážné převýšení při
dovolené rychlosti. Zobrazuje se i vykazuje se znaménkem a nepočítá se jako rychlostní rezerva.

Pokud řešič v rámci svého časového a iteračního rozpočtu nedosáhne ustálené rychlosti, hlášení uvede
*Výpočet převýšení nekonvergoval pro …* a vyjmenuje profily. Hodnoty zobrazené pro tyto profily jsou
předběžné. Zvyšte krok iterace nebo snižte výchozí rychlost a výpočet spusťte znovu.

Tlačítka **Převýšení** a **Rychlosti** ve skupině **Vyčistit** smažou vypočtené převýšení a nedostatek
převýšení, resp. vypočtené rychlostní profily a výsledky simulace. Načtená osa zůstane.

## Nastavení pro GPK (mezní hodnoty)

Ve skupině **Konfigurace** klikněte na **Mezní hodnoty** (stejný dialog se otevře i z karty **Nastavení** ›
**Konfigurace**). Dialog **Nastavení pro GPK** má čtyři pole a čtyři tabulky:

![Dialog Nastavení pro GPK s výchozími hodnotami](../img/04-track-geometry-settings.png)

| Pole | Výchozí | Význam |
|---|---|---|
| **Maximum cant D_max [mm]:** (maximální převýšení; popisek se i v české verzi zobrazuje anglicky) | 150 | Největší převýšení, které návrh smí použít. |
| **Výchozí rychlost v_init [km/h]:** | 120 | Zkušební rychlost, od které řešič začíná; zároveň nejvyšší možný výsledek. |
| **Krok snížení rychlosti v iteraci [km/h]:** | 5,0 | Snížení rychlosti v každé iteraci; rychlosti se zaokrouhlují dolů na tento krok. Musí být větší než nula. |
| **Maximální počet iterací [-]:** | 50 | Minimální rozpočet; COYPU ho zvýší, pokud vzdálenost od v_init vyžaduje více kroků. |

Tabulky jsou rychlostní pásma (**V_od [km/h]**, **V_do [km/h]**) s jedním sloupcem pro každý návrhový přístup:

- **Nedostatek převýšení I [mm]** – **I_std**, **I_lim**, **I_max**,
- **Náhlá změna nedostatku převýšení deltaI [mm]** – **dI_std**, **dI_lim**, **dI_max**,
- **součinitel sklonu vzestupnice n [-]** – pro každý přístup součinitel násobený rychlostí (**n_n / V**,
  **n_lim / V**, **n_min / V**) a absolutní dolní mez (**n_n**, **n_lim**, **n_min**); platí větší z obou,
- **součinitel změny nedostatku převýšení nI [-]** – **nI_n / V**, **nI_lim / V**, **nI_min / V**.

Hodnotu upravíte dvojklikem na buňku. **Exportovat do CSV** uloží všechny čtyři tabulky do jednoho souboru CSV
a **Načíst z CSV** je načte zpět (formát souboru viz [Formáty souborů](10-file-formats.md#tabulky-mezních-hodnot-csv)).
Změny potvrdíte kliknutím na **OK**. Ukládají se do projektu.

## Návrhový přístup

Ve skupině **Konfigurace** klikněte na **Přístup**. V dialogu **Návrhový přístup** zvolte pro každou ze čtyř
veličin (I, deltaI, n, nI), který sloupec tabulek mezních hodnot se použije: **Standardní**, **Limitní** nebo
**Minimální/maximální**.

![Dialog Návrhový přístup](../img/04-design-approach.png)

Návrh rozšiřují dvě volby:

- **Vypnout empirické omezení převýšení D <= (R-50)/1,5** – ve výchozím stavu je převýšení v oblouku o poloměru
  R [m] omezeno také hodnotou (R − 50) / 1,5 mm. Zaškrtnutím toto omezení vypnete.
- **Vyvážit převýšení v inflexních bodech (L1/L2 = D1/D2)** – tam, kde se stýkají přechodnice dvou protisměrných
  oblouků, COYPU sníží převýšení na strmější ze dvou vzestupnic tak, aby D1/D2 = L1/L2 a obě vzestupnice měly
  stejný sklon.

Klikněte na **OK**. Volba platí pro další výpočet.

## Ručně zadané rychlosti

Tlačítko **Rychlosti** ve skupině **Konfigurace** otevře dialog **Nastavení rychlostí**, tabulku staničení
(**staničení [km]**) a rychlostí (**nejvyšší povolená rychlost [km/h]**). K úpravám slouží **Přidat řádek**,
**Odebrat řádek**, **Načíst z CSV** a **Exportovat do CSV**. Tyto ručně zadané rychlosti nejsou výsledkem
návrhu: použije je jen vozidlo, které má v nastavení vozidla pole **Rychlostní profil pro jízdu** nastaveno na
**Ručně zadané rychlosti** (viz [Vozidla](06-vehicles-and-stops.md#nastavení-vozidel)).

## Čtení výsledků

Panel **GPK a rychlostní profil** ukazuje dva grafy podle staničení:

- nahoře převýšení ze souboru (**převýšení [mm]**), navržené převýšení (**možné převýšení [mm]**), nedostatek
  převýšení každého profilu (**I100 [mm]** … **IK (Naklápěcí vlak) [mm]**), součty **D + I100 [mm]** … a na pravé
  ose křivost,
- dole dovolené rychlosti čtyř profilů, traťovou rychlost z TTP (je-li načtena) a po simulaci rychlost každého
  vozidla.

![Převýšení, nedostatek převýšení a křivost (nahoře) a dovolené rychlosti čtyř profilů (dole)](../img/04-graphs-dock.png)

Jednotlivé křivky zapínáte a vypínáte na kartě **Datové řady** (**D**, **D možné**, **I100** … **D+IK**,
**1/R**, **V100** … **VK** a další). Při volbě **Podle rychlosti** v ovládání mapy mapa obarví osu podle
rychlosti aktivního profilu.

## Report geometrie

1. Ve skupině **Report** klikněte na **Report**. Hlavní pohled se přepne na stránku **Report**.
2. Přečtěte si report: pro každý prvek uvádí typ, rozsah staničení, délku, poloměr a pro každý profil rychlost,
   D, I, sklon vzestupnice n, nI, deltaI, rychlosti změny dD/dt a dI/dt a využití mezí D a I (**Využití D**,
   **Využití I**). Přechodnice s náhlou změnou nedostatku převýšení mají vlastní řádky. Report končí
   statistikou omezujících činitelů a extrémy geometrických parametrů pro každý profil.
3. Chcete-li ho uložit, klikněte na **Export** a zvolte typ souboru: text (`.txt`), PDF, Markdown (`.md`),
   LaTeX (`.tex`) nebo CSV.

Je-li aktivní optimalizace osy a zapnuto **Sekce pos.**, report končí přehledem posunů z optimalizace.

![Report geometrie na stránce Report](../img/04-geometry-report.png)

Do mapy se vrátíte kliknutím na **Mapa** na kartě **Zobrazení**, skupina **Hlavní pohled**.

---

[Obsah](index.md) · Předchozí: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md) · Další: [Optimalizace osy](05-optimisation.md)

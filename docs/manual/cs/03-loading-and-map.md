# 3 Hlavní okno, načítání dat a mapa

[Obsah](index.md) · Předchozí: [Rychlý start](02-quick-start.md) · Další: [Návrh převýšení a rychlostní profily](04-cant-design.md)

## Hlavní okno

![Hlavní okno s načtenou osou: pás karet, panel Postup práce, mapa, podélný profil a graf GPK](../img/03-alignment-loaded.png)

Okno má čtyři části:

- **Pás karet** nahoře s kartami **Projekt**, **Geometrie**, **Simulace**, **Dávka**, **Zobrazení**,
  **Datové řady** a **Nastavení**. Tlačítka nesou krátké popisky; úplný název tlačítka uvidíte v bublinové
  nápovědě, když na tlačítko najedete myší. Je-li pás karet širší než okno, posouvejte ho šipkami na jeho
  koncích.
- **Hlavní pohled** uprostřed: **Mapa**, stránka **Report** nebo přehled **Porovnání variant**. Přepínáte je
  na kartě **Zobrazení** ve skupině **Hlavní pohled**.
- **Panely** kolem hlavního pohledu. Každý panel lze tlačítky v jeho záhlaví přesunout, ukotvit, seskupit do
  záložek nebo uvolnit jako samostatné okno. Panel zobrazíte nebo skryjete na kartě **Zobrazení** ve skupině
  **Panely**. Výchozí uspořádání obnovíte kliknutím na **Obnovit** ve skupině **Rozvržení** a potvrzením
  tlačítkem **Yes** (Ano).
- **Stavový řádek** dole: **Jádro:** ukazuje poslední operaci, **Staničení:** polohu pod myší v libovolném
  grafu nebo v mapě, **Motiv:** barevný motiv a pole **Příkaz...** přijímá psané příkazy.

![Karta Projekt pásu karet](../img/03-ribbon-project.png)

### Panely

| Panel | Obsah |
|---|---|
| **Postup práce** | Osm tlačítek pro obvyklé pořadí práce: **1. Načíst LandXML**, **2. Načíst XML TTP**, **3. Zastávky**, **4. Vozidla**, **5. Optimalizace osy (volitelné)**, **6. Návrh převýšení (GPK)**, **7. Spustit simulaci**, **8. Exportovat protokol**. Každé tlačítko spustí odpovídající příkaz; hotové kroky zezelenají. |
| **LandXML - zdroj**, **XML TTP - zdroj** | Text načtených souborů se zvýrazněním syntaxe a sbalováním (karta **Zobrazení** › **Rozvržení** › **Sbalit vše** / **Rozbalit vše**). |
| **LandXML - data**, **XML TTP - data** | Tabulky zpracovaných dat: staničení, převýšení, poloměr, křivost a nadmořská výška; rychlostníky TTP. |
| **GPK a rychlostní profil** | Převýšení, nedostatek převýšení a křivost podle staničení a pod nimi dovolené rychlosti a simulované jízdy. |
| **Grafy - podélný profil** | Podélný profil (nadmořská výška) se sklony v ‰. |
| **Grafy - kinematika** | Grafy rychlost–dráha, rychlost–čas, dráha–čas a sil ze simulace. |
| **Statistika trati** | Délky, rychlosti a jízdní doby v kartách a tabulkách. |
| **Matice scénářů** | Jízdní doby pro kombinace rychlostního profilu, vozidla a zastavovacího vzoru. |
| **Nápověda** | Technický popis aplikace (README) s vyhledávacím polem (karta **Projekt** › **Nápověda**, <kbd>F1</kbd>). |

Všechny grafy sdílejí jeden kurzor staničení: pohyb myši nad jedním grafem posouvá kurzor v ostatních grafech
i v mapě. Pravým tlačítkem myši otevřete místní nabídku grafu (export do SVG, PNG nebo CSV, uvolnění do
velkého okna, mřížka a značky stanic). Karta **Datové řady** zapíná a vypíná jednotlivé křivky.

### Psané příkazy a klávesové zkratky

Pokud žádné textové pole nemá fokus klávesnice, začněte psát písmeno: vedle ukazatele myši se otevře malé
příkazové pole a nabídne odpovídající příkaz. Klávesou <kbd>Enter</kbd> ho spustíte, klávesou <kbd>Esc</kbd>
pole zavřete. Příkaz můžete napsat také do pole **Příkaz...** ve stavovém řádku. Příkaz se najde podle aliasu
nebo podle názvu, například:

| Alias | Příkaz | Zkratka |
|---|---|---|
| `landxml` | otevřít a zpracovat LandXML | <kbd>Ctrl</kbd>+<kbd>L</kbd> |
| `open` | automaticky rozpoznat a zpracovat LandXML nebo XML TTP | <kbd>Ctrl</kbd>+<kbd>O</kbd> |
| `ttp` | otevřít a zpracovat XML TTP | <kbd>Ctrl</kbd>+<kbd>T</kbd> |
| `gpk` | návrh převýšení (výpočet D, I a rychlostí) | <kbd>Ctrl</kbd>+<kbd>G</kbd> |
| `gpki` | výpočet skutečného stavu (I a rychlosti, D beze změny) | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> |
| `optimize` | optimalizace osy | <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd> |
| `run` | spustit simulaci | <kbd>Ctrl</kbd>+<kbd>R</kbd> |
| `matrix` | matice scénářů | – |
| `timetable` | jízdní řádové rezervy | – |
| `vehicles` | katalog vozidel | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| `batch` | dávkové zpracování | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| `variants` | přehled porovnání variant | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| `newproject` | nový projekt | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| `openproject` | otevřít projekt | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| `saveproject` | uložit projekt | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| `saveprojectas` | uložit projekt jako | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| `metadata` | vlastnosti projektu | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| `exportxml` | export osy do LandXML | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd> |
| `exportreport` | export reportu geometrie | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>E</kbd> |
| `clean` | vyčistit všechna data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> |
| `purge` | vymazat data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> |
| `help` | panel nápovědy | <kbd>F1</kbd> |

Další aliasy bez zkratky: `cleanlandxml`, `cleanttp`, `cleancants`, `cleanspeeds`, `resetlayout`,
`batchzip`, `exportpresets`, `importpresets`, `optslew`, `clearslew`, `reportslew`. Aliasy a zkratky můžete
změnit a plovoucí příkazové pole vypnout na kartě **Nastavení** › **Konfigurace** › **Zkratky** (viz
[Projekty, exporty a nastavení](09-projects-and-exports.md#klávesové-zkratky-a-aliasy)).

## Načtení osy z LandXML

COYPU čte z jedné osy souboru LandXML směrové řešení (přímé, přechodnice ve tvaru klotoidy, směrové oblouky),
body převýšení a podélný profil (lomové body nivelety, PVI).

1. Nejprve zkontrolujte souřadnicový systém: karta **Nastavení** › **Konfigurace** › **Mapa** › **Souřadnicový
   systém LandXML na vstupu** (výchozí `EPSG:5514`). COYPU ho ze souboru nepřebírá.
2. Na kartě **Projekt** klikněte ve skupině **Otevřít** na **LandXML** (<kbd>Ctrl</kbd>+<kbd>L</kbd>). Nebo
   klikněte na **Auto detekce** (<kbd>Ctrl</kbd>+<kbd>O</kbd>), která soubory LandXML a XML TTP rozpozná sama.
3. Vyberte soubor a klikněte na **Otevřít**.
4. Obsahuje-li soubor více os, vyberte jednu v dialogu **Výběr osy** a klikněte na **OK**.

Předchozí osa se nahradí. Osa se zobrazí v mapě, v panelech **LandXML - zdroj** a **LandXML - data** a v
grafech. Soubor bez bodů převýšení se načte s nulovým převýšením, soubor bez podélného profilu jako vodorovná
kolej.

Tlačítko **Soubor** ve skupině **Otevřít** jen zobrazí libovolný textový soubor v panelu **LandXML - zdroj**,
aniž by ho zpracovalo.

### Připojení dalších souborů LandXML

Delší úsek lze sestavit z více souborů.

1. Načtěte první soubor podle postupu výše.
2. Na kartě **Projekt** klikněte ve skupině **Připojit** na **LandXML** (nebo na **Auto detekce** ve stejné
   skupině).
3. Vyberte další soubor.

Pokud nový soubor osu překrývá, zanechává mezeru ve staničení nebo na ni v místě napojení nenavazuje, otevře se
okno **Kontrola napojení**. Uvádí, jak soubor navazuje, překryv nebo mezeru ve staničení, odsazení a změnu směru
v místě napojení a prvky na obou stranách.

4. Kliknutím na **Ukázat v mapě** zobrazíte místo napojení v mapě; nový soubor je vykreslen čárkovaně. Okno
   zůstane otevřené, zatímco mapou posouváte.
5. Kliknutím na **Oříznout a připojit** (nebo **Připojit**, není-li co oříznout) soubor sloučíte, tlačítkem
   **Cancel** (Zrušit) osu ponecháte beze změny. Při ořezání zůstane stávající osa zachována a prvek nového
   souboru, který napojení přechází, se zkrátí tak, aby se obě osy setkaly v jednom bodě.

Jsou-li soubory od sebe dál než 100 m, okno vás upozorní, abyste napojení zkontrolovali v mapě.

## Načtení traťových rychlostí z XML TTP

Soubory XML TTP jsou tabulky traťových poměrů celostátní železniční infrastruktury v České republice ve
formátu XML (kořenový prvek `ArrayOfTab6b`). COYPU z nich čte polohy a hodnoty rychlostníků a používá je jako
profil **Traťová rychlost z TTP**.

1. Na kartě **Projekt** klikněte ve skupině **Otevřít** na **XML TTP** (<kbd>Ctrl</kbd>+<kbd>T</kbd>).
2. Vyberte soubor a klikněte na **Otevřít**.
3. V dialogu **Vyberte úsek** vyberte jeden nebo více úseků (zobrazených jako rozsahy staničení), nebo
   zaškrtněte **Načíst všechny úseky**.
4. Zaškrtnutím **Oříznout na rozsah LandXML dat** ponecháte jen část pokrytou načtenou osou (k dispozici, je-li
   osa načtena).
5. Klikněte na **OK**.

Další soubory TTP přidáte tlačítkem **XML TTP** ve skupině **Připojit**.

## Odstranění dat

| Tlačítko (karta Projekt) | Účinek |
|---|---|
| **Vyčistit** › **Vše** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd>) | Odstraní všechna načtená a vypočtená data. |
| **Vyčistit** › **LandXML** | Odstraní data osy. |
| **Vyčistit** › **XML TTP** | Odstraní rychlosti z TTP. |
| **Vyčistit** › **Vymazat** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>) | Otevře dialog **Vymazat data**: odstraní jednotlivé načtené soubory (**Načtené segmenty** › **Odebrat vybrané**), **Výsledky výpočtu (rychlostní profily, GPK)**, **Stanice / zastávky**, nebo zaškrtněte **Úplný reset (celý projekt)**. |

![Dialog Vymazat data se seznamem načtených segmentů a dalšími rozsahy mazání](../img/09-purge-data.png)

## Mapa

Mapa zobrazuje aktivní osu na mapovém podkladu. Plovoucí ovládací panel v jejím levém horním rohu má tři
skupiny:

- **Zobrazení**: přiblížit, oddálit a **Přizpůsobit** (přiblížení na celou osu).
- **Vrstvy**: seznam mapových podkladů (**OpenStreetMap**, **ČÚZK Ortofoto** a mapy CARTO **CartoDB Voyager**
  a **CartoDB tmavá**, které se nabízejí jen při zadaném API klíči CARTO), tlačítko **Železnice** s posuvníkem
  průhlednosti (vrstva OpenRailwayMap), tlačítko **Stanice** (značky zastávek) a styl osy: **Jednobarevně**,
  **Podle typu prvku** nebo **Podle rychlosti**.
- **Nástroje**: **Detaily prvku** ukazuje staničení, poloměry a délku prvku pod myší; **Měření** umožňuje
  klikat do mapy a ukazuje celkovou vzdálenost.

![Mapa obarvená podle typu prvku s plovoucím ovládacím panelem mapy](../img/03-map-element-types.png)

Při volbě **Podle rychlosti** je osa obarvena podle rychlosti zvoleného rychlostního profilu a v horní části
mapy se zobrazí barevná stupnice. Po optimalizaci osy se importovaná osa kreslí jako šedá čárkovaná čára pod
optimalizovanou a tepelná čára vyznačuje příčný posun.

Další volby najdete na kartě **Nastavení** › **Konfigurace** › **Mapa** (dialog **Nastavení mapy**): vstupní kód
EPSG, **Mapový podklad:**, **Režim vykreslení:**, **Profil rychlosti pro mapu:** (pro obarvení podle rychlosti;
zobrazí se jen při režimu vykreslení **Podle rychlosti**) a **API klíč CARTO:**. Klíč se ukládá do úložiště
pověření Windows pro váš uživatelský účet a nikdy do projektových souborů; ponecháte-li pole prázdné, použije
se OpenStreetMap. Dialog vysvětluje, kde klíč získat.

![Horní část dialogu Nastavení mapy](../img/03-map-settings.png)

Mapa uvádí své zdroje v pravém dolním rohu (například © OpenStreetMap contributors, © ČÚZK). Mapa potřebuje
připojení k internetu; bez něj zůstane panel šedý, nic jiného to však neovlivní.

---

[Obsah](index.md) · Předchozí: [Rychlý start](02-quick-start.md) · Další: [Návrh převýšení a rychlostní profily](04-cant-design.md)

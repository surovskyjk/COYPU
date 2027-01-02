# 3 Hlavní okno, načítání dat a mapa

[Obsah](index.md) · Předchozí: [Rychlý start](02-quick-start.md) · Další: [Návrh převýšení a rychlostní profily](04-cant-design.md)

## Hlavní okno

![Hlavní okno s načtenou osou: pás karet, kroky práce, list trati a panely Prvek a Jízda](../img/03-alignment-loaded.png)

Okno má pět částí:

- **Pás karet** nahoře s kartami **Projekt**, **Geometrie**, **Simulace**, **Dávka** a **Zobrazení**. Modré tlačítko je
  hlavní příkaz karty. Úplný název tlačítka uvidíte, když na ně najedete myší. Je-li pás karet širší než okno,
  posouvejte ho šipkami na jeho koncích. Vpravo od názvů karet je název projektu a pole *Příkaz, stanice nebo km
  (Ctrl K)*. Tlačítko **Vzhled** na pravém konci mění motiv, barvy, jazyk a jednotky (viz
  [Vzhled aplikace](09-projects-and-exports.md#vzhled-aplikace)).
- **Levý sloupec** s kroky práce (**Postup práce**) a se seznamem řádků listu (**Co je v listu**).
- **List trati** uprostřed: mapa a grafy pod sebou, všechny nad stejným staničením. Karta **Zobrazení** přepíná mezi
  stránkami **List trati**, **Report** a **Porovnat varianty**.
- **Pravý sloupec** s panely **Prvek** a **Jízda**.
- **Stavový řádek** dole: stav aplikace, souřadnicový systém, norma a počet upozornění. Během výpočtu ukazuje průběh
  a tlačítko **Zastavit**.

![Karta Projekt pásu karet](../img/03-ribbon-project.png)

### Kroky práce

Každý krok ukazuje svůj výsledek a značku stavu. Kliknutím krok spustíte; **Geometrie**, **Návrh převýšení**
a **Report** otevřou nabídku, protože mají více příkazů.

| Značka | Význam |
|---|---|
| prázdný kroužek | Krok ještě nebyl proveden. |
| zatržítko | Krok je hotový. |
| oranžový trojúhelník | Krok je hotový, ale něco je třeba zkontrolovat. Co, uvádí panel vpravo. |
| kruhová šipka | Výsledek je neaktuální, protože se změnil jeho vstup. |
| červená značka | Výpočet se nezdařil. |

### List trati

V části **Co je v listu** zvolíte řádky: **Mapa**, **Směrové poměry**, **Převýšení**, **Niveleta**, **Rychlost**
a **Trakční síla**. Tlačítko **…** vedle řádku otevře nabídku datových řad, které umí zobrazit (viz
[Čtení výsledků](04-cant-design.md#čtení-výsledků)). **Mřížka** přepíná mřížku grafů: **Žádná**, **Hrubá** nebo
**Milimetrová**.

- Pohybujte myší nad listem: kurzor ukazuje stejné místo ve všech řádcích i v mapě a záhlaví vlevo uvádějí hodnoty
  v tomto místě.
- Kliknutím do listu kurzor v daném místě podržíte, dalším kliknutím na kurzor ho uvolníte. Klávesy <kbd>←</kbd>
  a <kbd>→</kbd> kurzor posouvají, s klávesou <kbd>Ctrl</kbd> přejdou na předchozí nebo další prvek. <kbd>Esc</kbd>
  kurzor uvolní.
- Přibližujte kolečkem myši, tlačítky u nadpisu **Staničení** nebo klávesami <kbd>+</kbd> a <kbd>−</kbd>.
  <kbd>Home</kbd> zobrazí celou trať.

### Panely Prvek a Jízda

**Prvek** ukazuje prvek pod kurzorem: začátek, délku, poloměr, převýšení, nedostatek převýšení a dovolenou rychlost,
s mezí vedle hodnoty. Šipkami nahoře přejdete na předchozí a další prvek. **Ověřit výpočet** ukáže vzorec nedostatku
převýšení s čísly tohoto prvku. Oranžová upozornění pod hodnotami uvádějí místa ke kontrole; **Přejít na** ukáže místo
v listu.

**Jízda** ukazuje vozidlo, jízdní dobu a největší rychlost. **Podrobná statistika** otevře úplné tabulky (viz
[Statistika trati](07-simulation.md#statistika-trati)).

### Neaktuální výsledky

Změníte-li po výpočtu trať, zastávky, vozidla, dovolené rychlosti nebo meze, starý výsledek v listu zůstane, ale jeho
čísla jsou šedá. Krok dostane kruhovou šipku a panel uvede, co se změnilo. Klikněte na **Spočítat znovu**. Do té doby
nelze výsledek exportovat. Uložený projekt se otevře s výsledky jako aktuálními, protože soubor nezaznamenává, s čím
byly spočítány.

### Další panely

Karta **Zobrazení** › **Panely** zobrazuje a skrývá panely. Kromě panelů, které jsou na obrazovce, to jsou:

| Panel | Obsah |
|---|---|
| **Statistika trati** | Délky, rychlosti a jízdní doby v kartách a tabulkách. |
| **Průběhy jízdy** | Rychlost podle dráhy a podle času, dráha podle času a síly. |
| **Matice scénářů** | Jízdní doby pro kombinace rychlostního profilu, vozidla a zastavovacího vzoru. |
| **Nápověda** | Technický popis aplikace (README) s vyhledávacím polem (karta **Projekt** › **Nápověda**, <kbd>F1</kbd>). |

**Zdroj XML** na stejné kartě zobrazuje text načtených souborů (**LandXML – zdrojový soubor**, **XML TTP – zdrojový
soubor**) a tabulky načtených dat (**LandXML – načtená data**, **XML TTP – načtená data**). Panel lze tlačítky v jeho
záhlaví přesunout, ukotvit nebo uvolnit jako samostatné okno. **Výchozí rozložení** vrátí původní uspořádání.

### Psané příkazy a klávesové zkratky

Pokud žádné textové pole nemá fokus klávesnice, začněte psát písmeno: vedle ukazatele myši se otevře malé
příkazové pole a nabídne odpovídající příkaz. Klávesou <kbd>Enter</kbd> ho spustíte, klávesou <kbd>Esc</kbd>
pole zavřete.

Můžete také stisknout <kbd>Ctrl</kbd>+<kbd>K</kbd> a psát do pole vpravo nahoře. To hledá i místa: napište název
zastávky nebo staničení v km a list na ně přejde. Příkaz se najde podle psaného příkazu nebo podle názvu, například:

| Psaný příkaz | Příkaz | Zkratka |
|---|---|---|
| `landxml` | otevřít LandXML | <kbd>Ctrl</kbd>+<kbd>L</kbd> |
| `open` | otevřít LandXML nebo XML TTP, typ se rozpozná sám | <kbd>Ctrl</kbd>+<kbd>O</kbd> |
| `ttp` | otevřít XML TTP | <kbd>Ctrl</kbd>+<kbd>T</kbd> |
| `gpk` | návrh převýšení (výpočet D, I a rychlostí) | <kbd>Ctrl</kbd>+<kbd>G</kbd> |
| `gpki` | výpočet skutečného stavu (I a rychlosti, D beze změny) | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> |
| `optimize` | optimalizace osy | <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd> |
| `run` | spočítat jízdu | <kbd>Ctrl</kbd>+<kbd>R</kbd> |
| `matrix` | matice scénářů | – |
| `timetable` | rezervy jízdního řádu | – |
| `vehicles` | katalog vozidel | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| `batch` | spočítat varianty | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| `variants` | porovnat varianty | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| `newproject` | nový projekt | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| `openproject` | otevřít projekt | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| `saveproject` | uložit projekt | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| `saveprojectas` | uložit projekt jako | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| `metadata` | vlastnosti projektu | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| `exportxml` | export osy do LandXML | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd> |
| `exportreport` | export reportu geometrie | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>E</kbd> |
| `clean` | vymazat všechna data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> |
| `purge` | vymazat data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> |
| `help` | panel nápovědy | <kbd>F1</kbd> |

Další psané příkazy bez zkratky: `cleanlandxml`, `cleanttp`, `cleancants`, `cleanspeeds`, `resetlayout`,
`batchzip`, `exportpresets`, `importpresets`, `optslew`, `clearslew`, `reportslew`. Psané příkazy a zkratky můžete
změnit a malé příkazové pole vypnout na kartě **Zobrazení** › **Zkratky…** (viz
[Projekty, exporty a nastavení](09-projects-and-exports.md#klávesové-zkratky-a-psané-příkazy)).

## Načtení osy z LandXML

COYPU čte z jedné osy souboru LandXML směrové řešení (přímé, přechodnice ve tvaru klotoidy, směrové oblouky),
body převýšení a podélný profil (lomové body nivelety, PVI).

1. Nejprve zkontrolujte souřadnicový systém: karta **Zobrazení** › **Mapa…** › **Souřadnicový systém
   souboru LandXML (EPSG)** (výchozí `EPSG:5514`). COYPU ho ze souboru nepřebírá.
2. Na kartě **Projekt** klikněte na **Načíst data** a zvolte **Otevřít LandXML…** (<kbd>Ctrl</kbd>+<kbd>L</kbd>). Nebo
   zvolte **Otevřít LandXML nebo XML TTP…** (<kbd>Ctrl</kbd>+<kbd>O</kbd>); typ souboru se rozpozná sám.
3. Vyberte soubor a otevřete ho.
4. Obsahuje-li soubor více os, vyberte jednu v okně **Vybrat osu** a klikněte na **Načíst osu**.

Předchozí osa se nahradí. Osa se zobrazí v mapě a v listu. Soubor bez bodů převýšení se načte s nulovým převýšením, soubor bez podélného profilu jako vodorovná
kolej.

Soubor, který nelze přečíst nebo který neobsahuje žádnou osu, již načtenou trať nenahradí. Hlášení uvede, co je špatně,
a nabídne **Vybrat jiný soubor…**.

**Otevřít soubor (zobrazí se jako LandXML)** ve stejné nabídce jen ukáže libovolný textový soubor v panelu **LandXML –
zdrojový soubor**, aniž by z něj četlo osu.

### Připojení dalších souborů LandXML

Delší úsek lze sestavit z více souborů.

1. Načtěte první soubor podle postupu výše.
2. Na kartě **Projekt** klikněte na **Připojit** a zvolte **Připojit další LandXML k ose…**.
3. Vyberte další soubor.

Pokud nový soubor osu překrývá, zanechává mezeru ve staničení nebo na ni v místě napojení nenavazuje, otevře se
okno **Zkontrolovat napojení**. Uvádí, jak soubor navazuje, překryv nebo mezeru ve staničení, odsazení a změnu směru
v místě napojení a prvky na obou stranách.

4. Kliknutím na **Ukázat v mapě** zobrazíte místo napojení v mapě; nový soubor je vykreslen čárkovaně. Okno
   zůstane otevřené, zatímco mapou posouváte.
5. Kliknutím na **Oříznout a připojit** (nebo **Připojit**, není-li co oříznout) soubor sloučíte, tlačítkem
   **Zrušit** osu ponecháte beze změny. Při ořezání zůstane stávající osa zachována a prvek nového
   souboru, který napojení přechází, se zkrátí tak, aby se obě osy setkaly v jednom bodě.

Jsou-li soubory od sebe dál než 100 m, okno vás upozorní, abyste napojení zkontrolovali v mapě.

## Načtení traťových rychlostí z XML TTP

Soubory XML TTP jsou tabulky traťových poměrů celostátní železniční infrastruktury v České republice ve
formátu XML (kořenový prvek `ArrayOfTab6b`). COYPU z nich čte polohy a hodnoty rychlostníků a používá je jako
profil **Traťová rychlost z TTP**.

1. Na kartě **Projekt** klikněte na **Načíst data** a zvolte **Otevřít XML TTP…** (<kbd>Ctrl</kbd>+<kbd>T</kbd>).
2. Vyberte soubor a otevřete ho.
3. V okně **Vyberte úsek** vyberte jeden nebo více úseků (zobrazených jako rozsahy staničení), nebo
   zaškrtněte **Načíst všechny úseky**.
4. Zaškrtnutím **Oříznout na rozsah dat LandXML** ponecháte jen část pokrytou načtenou osou (k dispozici, je-li
   osa načtena).
5. Klikněte na **Načíst úseky**.

Další soubory TTP přidáte příkazem **Připojit** › **Připojit další XML TTP…**.

## Odstranění dat

Příkazy jsou na kartě **Projekt** v nabídce **Vymazat**:

| Příkaz | Účinek |
|---|---|
| **Vymazat data…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>) | Otevře okno, kde odstraníte jednotlivé načtené soubory (**Načtené soubory** › **Odebrat vybrané**) nebo vymažete **Výsledky výpočtů (převýšení, rychlosti, jízda)**, **Zastávky** nebo **Celý projekt**. |
| **Vymazat data LandXML** | Odstraní osu. |
| **Vymazat data TTP** | Odstraní rychlosti z XML TTP. |
| **Vymazat vše** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd>) | Odstraní všechna načtená a vypočtená data. |

![Okno Vymazat data se seznamem načtených souborů a s dalšími daty k vymazání](../img/09-purge-data.png)

## Mapa

Mapa je první řádek listu. Chcete-li ji větší, klikněte v levém sloupci na **…** vedle položky **Mapa** a zvolte **Mapa přes celý list**.
Mapu posouváte tažením myši a přibližujete kolečkem.

Tlačítko **Podklad** v záhlaví řádku otevře ovládání mapy:

![Ovládání mapy](../img/03-map-controls.png)

- **Zobrazení**: přiblížit, oddálit a **Celá trať**.
- **Vrstvy**: podklad (**OpenStreetMap**, **Ortofoto ČÚZK** a mapy CARTO **CartoDB Voyager** a **CartoDB tmavá**, které
  potřebují klíč CARTO), **Železniční síť** s posuvníkem průhlednosti (OpenRailwayMap), **Zastávky** a barva osy:
  **Jednobarevná**, **Podle typu prvku** nebo **Podle rychlosti**.
- **Nástroje**: **Údaje o prvku** ukazují staničení, poloměr a délku prvku pod myší; **Měřit** umožňuje klikat do mapy
  a ukazuje celkovou vzdálenost.

![Mapa přes celý list, osa obarvená podle typu prvku](../img/03-map-element-types.png)

Při volbě **Podle rychlosti** je osa obarvena podle zvoleného rychlostního profilu a nahoře v mapě se zobrazí barevná
stupnice. Po optimalizaci osy se původní osa kreslí čárkovaně pod novou a barevná čára vyznačuje příčný posun.

Další volby jsou na kartě **Zobrazení** › **Mapa…**: souřadnicový systém souboru LandXML, **Podkladová mapa**, **Barva
osy**, **Rychlosti v mapě** (jen při volbě **Podle rychlosti**) a **Klíč CARTO**. Klíč se ukládá do úložiště pověření
Windows pro váš uživatelský účet a nikdy do projektových souborů; ponecháte-li pole prázdné, použije se OpenStreetMap.
Okno vysvětluje, kde klíč získat.

![Okno Nastavení mapy](../img/03-map-settings.png)

Mapa uvádí své zdroje v pravém dolním rohu (například © OpenStreetMap contributors, © ČÚZK). Mapa potřebuje
připojení k internetu; bez něj zůstane řádek šedý, nic jiného to však neovlivní.

---

[Obsah](index.md) · Předchozí: [Rychlý start](02-quick-start.md) · Další: [Návrh převýšení a rychlostní profily](04-cant-design.md)

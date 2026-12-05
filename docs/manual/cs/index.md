# Uživatelská příručka COYPU

[English version](../en/index.md) · [Úvodní stránka příručky](../README.md)

COYPU je desktopová aplikace pro analýzu geometrické polohy koleje a simulaci jízdy vlaku. Ze souboru LandXML
načtete osu koleje ve směrovém řešení (volitelně spolu s traťovými rychlostmi ze souboru XML TTP) a COYPU:

- navrhne převýšení (D) a nedostatek převýšení (I) každého prvku a vypočte dovolenou rychlost pro čtyři
  rychlostní profily (**V100**, **V130**, **V150** a **VK** pro vozidla s naklápěcí skříní),
- volitelně optimalizuje osu v mezích příčného posunu (větší poloměry, delší přechodnice),
- simuluje jízdu až pěti vlaků v obou směrech se zastaveními a vyhodnotí čisté a jízdní doby,
- porovná mnoho variant v jednom dávkovém výpočtu a exportuje reporty, LandXML a projektový soubor `.coypu`.

Titulek okna aplikace zní *COYPU - Cant Optimizer for Yielding of Potential and Utilization*. Rozhraní je
k dispozici v angličtině, češtině a němčině (karta **Nastavení** › skupina **Jazyk**).

**Jak číst tuto příručku.** Text uvádí popisky českého rozhraní tučně, přesně tak, jak se zobrazují.
Snímky obrazovky ukazují anglické rozhraní. Standardní tlačítka dialogů a hlášení (**OK**, **Cancel**,
**Yes**, **No**, **Save**, **Discard**) zobrazuje COYPU anglicky i v české verzi. Dialogy pro otevření
a uložení souboru jsou dialogy Windows v jazyce systému; v návodech jsou uvedena tlačítka české verze
Windows (**Otevřít**, **Uložit**).

## Místo COYPU v rodině nástrojů COYPU

1. **COYPU Feeder** převádí železniční tratě z OpenStreetMap na osy ve formátu LandXML 1.2. COYPU takový soubor
   otevře jako každý jiný soubor LandXML a tlačítko **Feeder** na kartě **Projekt** otevře stránku projektu
   COYPU Feeder ve webovém prohlížeči.
2. **COYPU** (tato aplikace) navrhuje převýšení, počítá rychlostní profily, simuluje jízdy a vše ukládá do
   projektu `.coypu`.
3. **COYPU Karto** kreslí mapy jízdních dob z projektů `.coypu`. Každý soubor `.coypu`, který COYPU uloží,
   obsahuje datovou sadu připravenou pro tento nástroj (`karto/dataset.json`, viz
   [Formáty souborů](10-file-formats.md)).
4. **COYPU Builder** (3D modelování, kinematické přehrávání, BIM) je samostatný nástroj v rané fázi vývoje.

## Obsah

1. [Instalace](01-installation.md) – systémové požadavky, stažení, první spuštění, nastavení, aktualizace, odinstalace
2. [Rychlý start](02-quick-start.md) – od prázdného okna k první jízdní době
3. [Hlavní okno, načítání dat a mapa](03-loading-and-map.md) – pás karet, panely, import LandXML a XML TTP, mapa
4. [Návrh převýšení a rychlostní profily](04-cant-design.md) – mezní hodnoty, návrhový přístup, výpočet návrhu a skutečného stavu, report geometrie
5. [Optimalizace osy](05-optimisation.md) – mez příčného posunu, režimy optimalizace, přehled posunů
6. [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md) – nastavení a katalog vozidel, zastavovací vzory Os / Sp / Ex, rezervy
7. [Simulace jízdy, grafy a jízdní doby](07-simulation.md) – simulace, grafy kinematiky, statistika trati, matice scénářů, reporty vozidel
8. [Dávkové zpracování a porovnání variant](08-batch.md) – konfigurace dávky, předvolby, porovnání variant, export ZIP
9. [Projekty, exporty a nastavení](09-projects-and-exports.md) – projekty `.coypu`, obnova, export LandXML, předvolby, zkratky, motivy
10. [Formáty souborů](10-file-formats.md) – všechny soubory, které COYPU čte nebo zapisuje
11. [Řešení problémů a časté dotazy](11-troubleshooting.md) – chybová hlášení a běžné potíže

Nápověda v aplikaci (tlačítko **Nápověda** na kartě **Projekt** nebo klávesa <kbd>F1</kbd>) zobrazuje
technický popis aplikace (README) s vyhledávacím polem.

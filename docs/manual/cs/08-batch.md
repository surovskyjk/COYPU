# 8 Dávkové zpracování a porovnání variant

[Obsah](index.md) · Předchozí: [Simulace jízdy, grafy a jízdní doby](07-simulation.md) · Další: [Projekty, exporty a nastavení](09-projects-and-exports.md)

Dávka bez obsluhy spočítá mnoho variant jedné trati a porovná je: několik zastavovacích vzorů, několik
návrhových přístupů, volitelně rozsah hodnot jedné veličiny a volitelně optimalizace osy.
Každá varianta se počítá na pozadí na vlastní kopii dat, takže otevřený projekt se nezmění a neúspěšná varianta
nezastaví ostatní.

Příkazy jsou na kartě **Dávka**:

![Karta Dávka pásu karet](../img/08-ribbon-batch.png)

| Tlačítko | Co dělá | Zkratka |
|---|---|---|
| **Spustit dávku…** | Otevře okno **Výpočet variant**. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| **Porovnat varianty** | Ukáže porovnání spočítaných variant. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| **Zobrazená varianta**, **Načíst variantu** | Načte jednu variantu do listu, mapy a statistiky. | – |
| **Export ZIP…** | Uloží výsledky všech variant do jednoho archivu. | – |

## Nastavení dávky

1. Volitelně: otevřete projekt, jehož vozidla, zastávky a nastavení má dávka použít. Dávka vychází z nastavení
   projektu (mezní hodnoty, vozidla, …).
2. Na kartě **Dávka** klikněte na **Spustit dávku…**. Otevře se okno **Výpočet variant**.
3. Zadejte **Název sady variant**. Použije se v názvu exportu ZIP.
4. Projděte šest částí v seznamu vlevo podle popisu níže. Pod názvem každé části je její obsah.
5. Zkontrolujte tabulku **Počet variant** dole. Ukazuje, kolik variant dává každá část a kolik se jich spočítá.
   Chybí-li něco, okno uvede co (například *Přidejte alespoň jeden soubor LandXML*).
6. Klikněte na **Spočítat varianty**.

### Trať

![Okno Výpočet variant, část Trať](../img/08-batch-line.png)

- **Přidat soubory…** přidá jeden nebo více souborů LandXML. Seznam upravíte tlačítky **Odebrat**, **Posunout
  nahoru** a **Posunout dolů**. Více souborů se spojí za sebou v pořadí seznamu.
- **Souřadnicový systém** – kód EPSG souborů (výchozí `EPSG:5514`).
- **Staničení** – **Navázat soubory za sebou**: první soubor začíná v km 0 a každý další navazuje na
  staničení, kde předchozí končí; **Ponechat podle souborů**: staničení souborů se zachovají.

Z každého souboru se použije první osa.

Jsou-li dva spojované soubory od sebe dál než 100 m, varování uvede místo spoje (*Mezi připojenými soubory je velká
mezera*).

### Zastavovací vzory

![Část Zastavovací vzory se třemi vzory projektu](../img/08-batch-stopping-patterns.png)

- **Přidat zastavovací vzor…** načte jeden nebo více souborů CSV se zastávkami. Soubor s pojmenovanou
  hlavičkou (formát, který COYPU exportuje) přidá až tři vzory, *soubor · Os*, *soubor · Sp* a *soubor · Ex*;
  každý potřebuje alespoň dvě zastávky. Soubor ve starším formátu (staničení, doba stání, název) přidá jeden
  vzor.
- **Přidat vzory projektu (Os/Sp/Ex)** přidá vzory otevřeného projektu, které mají alespoň dvě zastávky. Další
  kliknutí je nahradí, místo aby je přidalo podruhé.
- **Odebrat** odstraní vybraný vzor.

### Návrhové přístupy

![Část Návrhové přístupy se třemi výchozími řádky](../img/08-batch-design-approaches.png)

Každý řádek je jeden návrhový přístup: **Název** a sloupec mezních hodnot použitý pro I, ΔI, n a nI (**Standardní**,
**Limitní** nebo **Minimální nebo maximální**, jako v okně **Návrhový přístup** v
[kapitole 4](04-cant-design.md#návrhový-přístup)). Okno začíná se třemi řádky: *Standardní hodnoty*, *Mezní hodnoty*
a *Maximální I*. Tlačítky **Přidat řádek** a **Odebrat řádek** je změníte.

### Citlivostní analýza

![Část Citlivostní analýza](../img/08-batch-sensitivity.png)

Zaškrtnutím **Měnit jeden parametr** se každá varianta zopakuje pro rozsah hodnot jedné veličiny (**Veličina**)
od hodnoty **Od** do hodnoty **Do** po hodnotě **Krok**. Dostupné veličiny: **Největší převýšení D max [mm]**,
**Výchozí zkušební rychlost [km/h]**, **Krok snižování rychlosti [km/h]**, **Brzdné zpomalení [m/s²]**, **Největší rychlost vozidla [km/h]** (oba poslední se použijí pro každé vozidlo), **Mezní nedostatek převýšení I [mm]**,
**Součinitel sklonu vzestupnice n [–]** a **Součinitel změny nedostatku převýšení nI [–]** (tři poslední nahradí hodnotu ve sloupci mezních hodnot, který používá návrhový přístup varianty).

### Optimalizace

![Část Optimalizace](../img/08-batch-optimization.png)

Každý řádek přidaný tlačítkem **Přidat optimalizaci** je jedna optimalizace osy: její **Název**, co se smí změnit v obloucích
bez přechodnic a s přechodnicemi, **d max [m]**, **L min [m]**,
**Lk max [m]**, **Omezit R**, **R max [m]** a **Podíl poloměru [%]** (viz [Optimalizace osy](05-optimisation.md)).
**Přidat i variantu bez optimalizace** spočítá každou variantu také na importované ose. **Odebrat**
smaže vybraný řádek.

### Výstup

![Část Výstup](../img/08-batch-output.png)

- **Převýšení** – navržené, nebo skutečné (viz [kapitola 4](04-cant-design.md#výpočet-návrhu-a-skutečného-stavu)).
- **Dovolené rychlosti** – rychlostní profil, pro který se navrhuje převýšení: V100, V130, V150 (výchozí) nebo VK.
  Grafy a souhrn porovnání se vztahují k tomuto profilu.
- **Spočítat jízdu pro každou variantu** – ve výchozím stavu zapnuto; bez této volby se počítá jen
  návrh převýšení.
- **Formáty exportu** – typy souborů, které později použije **Export ZIP…**: **Text (.txt)**, **CSV (.csv)**,
  **Markdown (.md)**, **PDF (.pdf)**, **LaTeX (.tex)**, **Obrázek PNG (.png)** a **Vektorový obrázek SVG (.svg)**.

### Počet variant

Počet variant je: zastavovací vzory × návrhové přístupy × hodnoty citlivostní analýzy × optimalizace
(varianta bez optimalizace se počítá jako jedna). Samotné tři vzory a tři přístupy dávají 9 variant.

### Předvolby

**Uložit předvolbu…** zapíše celou konfiguraci (soubory, vzory, přístupy, citlivostní analýzu, optimalizace,
výstup) do souboru JSON; **Načíst předvolbu…** okno z takového souboru vyplní. Předvolba obsahuje cesty
k souborům LandXML, takže na jiném počítači funguje jen tehdy, jsou-li soubory na stejném místě.

## Spuštění dávky

Stavový řádek ukazuje průběh, například *Počítá se varianta 2 z 9*. Zbytek aplikace zůstává použitelný, ale do konce
dávky nelze spustit žádný jiný výpočet.

- **Zastavit** ukončí dávku po variantě, která se právě počítá (*Dokončuje se rozpočítaná varianta…*). Dokončené
  varianty zůstanou zachovány.
- Na konci stavový řádek ukáže *Varianty spočítány*, nebo *Výpočet variant zrušen*. Pokud některé varianty selhaly,
  hlášení uvede jejich počet.

![Hlavní okno během výpočtu devíti variant s průběhem ve stavovém řádku](../img/08-running.png)

## Porovnání variant

Po skončení dávky okno ukáže stránku **Porovnat varianty** (také **Dávka** › **Porovnat varianty** nebo **Zobrazení** ›
**Porovnat varianty**).

![Porovnání devíti variant pro dovolené rychlosti V130](../img/08-variant-dashboard.png)

- Seznam vlevo ukazuje každou variantu v její barvě. Zrušením zaškrtnutí variantu skryjete. Neúspěšné nebo
  zrušené varianty jsou zašedlé a uvádějí svůj stav.
- **Rychlost v [km/h]** ukazuje dovolenou rychlost každé varianty
  a **Nedostatek převýšení I [mm]** její nedostatek převýšení. Oba grafy sdílejí osu staničení i kurzor.
- **Souhrn** uvádí pro každou variantu **Největší dovolená rychlost**, **Největší rychlost jízdy**, **Jízdní doba celé trasy**, **Největší I [mm]**, **Největší D [mm]** a **Největší posun [m]** (poslední jen pro optimalizace).
- **Jízdní doby mezi zastávkami** porovnávají jízdní dobu každého úseku mezi zastávkami. Úsek, který do
  zastavovacího vzoru varianty nepatří, ukazuje u této varianty `--:--`.

Rychlost jízdy a jízdní doby patří **vozidlu 1** projektu. Není-li vozidlo 1 schváleno pro zvolené **Dovolené rychlosti**
(jeho **Největší nedostatek převýšení I [mm]** je nižší než u profilu), tyto sloupce ukazují `-` a `--:--`. V takovém
případě zvolte nižší profil, nebo dejte na první místo schválené vozidlo. Obrázek výše používá V130, protože vozidlo 1,
**DMU BR 650 (CD 840)**, je schváleno do 130 mm.

Chcete-li jednu variantu prohlédnout podrobně, zvolte ji na kartě **Dávka** v seznamu **Zobrazená varianta** a klikněte
na **Načíst variantu**. Osa, převýšení a výsledky varianty se načtou do listu, mapy a statistiky.

## Export dávky do archivu ZIP

1. Na kartě **Dávka** klikněte na **Export ZIP…**.
2. Zvolte složku a název souboru. Navržený název je `COYPU_batch_<název konfigurace>_<datum>-<čas>.zip`.
3. Uložte ho a počkejte, až se archiv zapíše.

Archiv obsahuje:

| Cesta v archivu ZIP | Obsah |
|---|---|
| `README.txt`, `batchConfig.json`, `manifest.json` | Přehled, konfigurace dávky a seznam variant s jejich složkami. |
| `comparison/variantMatrix.csv`, `comparison/travelTimeMatrix.csv` | Klíčové údaje a mezistaniční jízdní doby všech variant. |
| `comparison/speedProfileMatrix.csv`, `comparison/cantDeficiencyMatrix.csv` | Rychlost a nedostatek převýšení všech variant na společné síti staničení. |
| `comparison/comparisonReport.txt` / `.pdf` / `.tex` | Srovnávací report ve zvolených formátech. |
| `comparison/plots/` | Grafy porovnání ve formátu PNG nebo SVG, jsou-li zvoleny. |
| `track/mergedAlignment.csv`, `track/junctions.csv`, `track/sourceFiles.txt` | Spojená osa, její spoje a zdrojové soubory. |
| `variants/<id>_<popisek>/` | Pro každou variantu: `variantSpec.json`, protokol výpočtu (`calculationProtocol.txt` / `.pdf` / `.tex`) a data `data/speedProfile.csv`, `data/cantProfile.csv`, `data/kinematics_V1.csv` …; neúspěšná varianta má místo nich `error.txt`. |

Datové soubory CSV se zapisují vždy, ať je **CSV (.csv)** zaškrtnuto, nebo ne. **Markdown (.md)** okno
nabízí, archiv však žádné soubory Markdown neobsahuje. Výsledky dávky existují jen po dobu běhu COYPU: do
projektu `.coypu` se neukládají, proto archiv ZIP exportujte před ukončením aplikace.

---

[Obsah](index.md) · Předchozí: [Simulace jízdy, grafy a jízdní doby](07-simulation.md) · Další: [Projekty, exporty a nastavení](09-projects-and-exports.md)

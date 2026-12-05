# 8 Dávkové zpracování a porovnání variant

[Obsah](index.md) · Předchozí: [Simulace jízdy, grafy a jízdní doby](07-simulation.md) · Další: [Projekty, exporty a nastavení](09-projects-and-exports.md)

Dávka bez obsluhy spočítá mnoho variant jedné trati a porovná je: několik zastavovacích vzorů, několik
návrhových přístupů, volitelně citlivostní analýzu jednoho parametru a volitelně scénáře optimalizace osy.
Každá varianta se počítá na pozadí na vlastní kopii dat, takže otevřený projekt se nezmění a neúspěšná varianta
nezastaví ostatní.

Příkazy jsou na kartě **Dávka**:

![Karta Dávka pásu karet](../img/08-ribbon-batch.png)

| Tlačítko | Úplný název | Zkratka |
|---|---|---|
| **Dávka** | *Dávkové zpracování* | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| **Porovnat** | *Porovnání variant* (přehled) | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| **Export ZIP** | *Exportovat dávkové reporty do ZIP...* | – |

## Nastavení dávky

1. Volitelně: otevřete projekt, jehož vozidla, zastávky a nastavení má dávka použít. Dávka vychází z nastavení
   projektu (mezní hodnoty, vozidla, …).
2. Na kartě **Dávka** klikněte na **Dávka**. Otevře se dialog **Dávkové zpracování**.
3. Zadejte **Název konfigurace**. Použije se v názvu exportu ZIP.
4. Vyplňte šest záložek podle popisu níže.
5. Zkontrolujte řádek vlevo dole: uvádí, kolik variant se spustí (například *Bude spuštěno 9 variant*), nebo
   co ještě chybí (například *Přidejte alespoň jeden soubor LandXML*).
6. Klikněte na **Spustit**.

![Dialog Dávkové zpracování, záložka Zdroje trati](../img/08-batch-track-sources.png)

### Zdroje trati

- **Přidat soubory...** přidá jeden nebo více souborů LandXML. Seznam upravíte tlačítky **Odebrat**, **Posunout
  nahoru** a **Posunout dolů**. Více souborů se spojí za sebou v pořadí seznamu.
- **Souřadnicový systém** – kód EPSG souborů (výchozí `EPSG:5514`).
- **Režim staničení** – **Sekvenční (přepočtené)**: první soubor začíná v km 0 a každý další navazuje na
  staničení, kde předchozí končí; **Beze změny**: staničení souborů se zachovají.

Z každého souboru se použije první osa.

Jsou-li dva spojované soubory od sebe dál než 100 m, varování uvede místo spoje (*Na spoji sloučených souborů
byla zjištěna velká mezera*).

### Zastavovací vzory

![Záložka Zastavovací vzory se třemi vzory projektu](../img/08-batch-stopping-patterns.png)

- **Přidat zastavovací vzor...** načte jeden nebo více souborů CSV se zastávkami. Soubor s pojmenovanou
  hlavičkou (formát, který COYPU exportuje) přidá až tři vzory, *soubor · Os*, *soubor · Sp* a *soubor · Ex*;
  každý potřebuje alespoň dvě zastávky. Soubor ve starším formátu (staničení, doba stání, název) přidá jeden
  vzor.
- **Přidat vzory projektu (Os/Sp/Ex)** přidá vzory otevřeného projektu, které mají alespoň dvě zastávky. Další
  kliknutí je nahradí, místo aby je přidalo podruhé.
- **Odebrat** odstraní vybraný vzor.

### Návrhové přístupy

![Záložka Návrhové přístupy se třemi výchozími řádky](../img/08-batch-dialog.png)

Každý řádek je jeden návrhový přístup: **Popisek** a sloupec tabulek mezních hodnot použitý pro I, deltaI, n
a nI (**Standardní**, **Limitní** nebo **Minimální/maximální**, jako v dialogu **Návrhový přístup** v
[kapitole 4](04-cant-design.md#návrhový-přístup)). Dialog začíná se třemi řádky: *CSN standard*, *CSN limit*
a *Marginal I* (tyto výchozí popisky jsou anglické). Tlačítky **Přidat řádek** a **Odebrat řádek** je změníte.

### Citlivostní analýza

![Záložka Citlivostní analýza](../img/08-batch-sensitivity.png)

Zaškrtnutím **Povolit citlivostní analýzu** se každá varianta zopakuje pro rozsah jednoho parametru
(**Parametr**) od **Min** do **Max** s krokem **Krok**. Dostupné parametry: **Maximální převýšení D_max [mm]**,
**Počáteční zkušební rychlost [km/h]**, **Krok iterace [km/h]**, **Brzdné zpomalení [m/s²]**, **Maximální
rychlost vozidla [km/h]** (oba poslední se použijí pro každé vozidlo), **Limit nedostatku převýšení I [mm]**,
**Sklon vzestupnice n [-]** a **Rychlost změny nedostatku převýšení nI [-]** (tři poslední nahradí hodnotu ve
sloupci tabulky mezních hodnot, který používá návrhový přístup varianty).

### Optimalizace

![Záložka Optimalizace](../img/08-batch-optimization.png)

Každý řádek přidaný tlačítkem **Přidat scénář** je jeden scénář optimalizace osy: **Popisek**, režim pro
sestavy Přímá-Oblouk-Přímá a Přímá-Přechodnice-Oblouk-Přechodnice-Přímá, **d_max [m]**, **L_min [m]**,
**L_k,max [m]**, **R_max zap.**, **R_max [m]** a **Poměr C [%]** (viz [Optimalizace osy](05-optimisation.md)).
**Zahrnout výchozí scénář (bez optimalizace)** spočítá každou variantu také na importované ose. **Odebrat**
smaže vybraný scénář.

### Výstup

![Záložka Výstup](../img/08-batch-output.png)

- **Režim výpočtu** – **Návrhový** nebo **Skutečný stav** (viz [kapitola 4](04-cant-design.md#výpočet-návrhu-a-skutečného-stavu)).
- **Návrhový profil** – profil, pro který se navrhuje převýšení: `I100`, `I130`, `I150` (výchozí) nebo `K`.
  Grafy přehledu a souhrnné údaje se vztahují k tomuto profilu.
- **Spustit simulaci vozidla pro každou variantu** – ve výchozím stavu zapnuto; bez této volby se počítá jen
  návrh převýšení.
- **Formáty exportu** – typy souborů, které později použije **Export ZIP**: **Text (.txt)**, **CSV (.csv)**,
  **Markdown (.md)**, **PDF (.pdf)**, **LaTeX (.tex)**, **Obrázek PNG (.png)** a **Vektor SVG (.svg)**.

### Počet variant

Počet variant je: zastavovací vzory × návrhové přístupy × hodnoty citlivostní analýzy × scénáře optimalizace
(výchozí scénář se počítá jako jeden). Tři vzory a tři přístupy bez citlivostní analýzy dávají 9 variant.

### Předvolby

**Uložit předvolbu...** zapíše celou konfiguraci (soubory, vzory, přístupy, citlivostní analýzu, scénáře,
výstup) do souboru JSON; **Načíst předvolbu...** dialog z takového souboru vyplní. Předvolba obsahuje cesty
k souborům LandXML, takže na jiném počítači funguje jen tehdy, jsou-li soubory na stejném místě.

## Spuštění dávky

Po kliknutí na **Spustit** ukazuje okno **Dávkové zpracování** průběh a jeden řádek pro každou dokončenou
variantu, například *[4/9] Projekt · Sp | CSN standard*. Zbytek aplikace zůstává použitelný, ale výpočetní
příkazy jsou do konce dávky nedostupné.

- **Cancel** (Zrušit) zastaví dávku po variantě, která právě běží (*Dokončuji aktuální variantu...*). Dokončené
  varianty zůstanou zachovány.
- Na konci okno ukáže *Dávka dokončena* (nebo *Dávka zrušena*); klikněte na **Zavřít**. Pokud některé varianty
  selhaly, hlášení uvede jejich počet.

![Okno průběhu dávky po devíti variantách](../img/08-batch-progress.png)

## Porovnání variant

Po skončení dávky se hlavní pohled přepne na přehled **Porovnání variant** (také **Dávka** › **Porovnat**, nebo
**Zobrazení** › **Hlavní pohled**).

![Přehled Porovnání variant s devíti variantami, návrhový profil I130](../img/08-variant-dashboard.png)

- Seznam vlevo ukazuje každou variantu v její barvě. Zrušením zaškrtnutí variantu skryjete. Neúspěšné nebo
  zrušené varianty jsou zašedlé a uvádějí svůj stav.
- **Rychlostní profil v(s)** překrývá dovolené rychlosti návrhového profilu všech variant; **Nedostatek
  převýšení I(s)** překrývá jejich nedostatek převýšení. Oba grafy sdílejí osu staničení i kurzor.
- **Souhrn** uvádí pro každou variantu **Max. návrhová rychlost**, **Max. dosažená rychlost**, **Celkový čas
  jízdy**, **Max I [mm]**, **Max D [mm]** a **Max slew [m]** (poslední jen pro scénáře optimalizace; tyto tři
  popisky sloupců jsou anglické).
- **Mezistaniční jízdní doby** porovnávají jízdní dobu každého úseku mezi zastávkami. Úsek, který do
  zastavovacího vzoru varianty nepatří, ukazuje u této varianty `--:--`.

Dosažená rychlost a jízdní doby patří **vozidlu 1** projektu. Není-li vozidlo 1 schváleno pro zvolený
**Návrhový profil** (jeho **Max. nedostatek převýšení I [mm]:** je nižší než u profilu), jeho jízda se zahodí
a tyto sloupce ukazují `-` a `--:--`. V takovém případě zvolte nižší návrhový profil nebo jako vozidlo 1
nastavte schválené vozidlo. Obrázek výše používá návrhový profil `I130`, protože vozidlo 1,
**DMU BR 650 (CD 840)**, je schváleno do 130 mm.

Chcete-li jednu variantu prohlédnout podrobně, otevřete kartu **Zobrazení**, zvolte ji v seznamu **Varianta
dávky** a klikněte na **Načíst variantu do zobrazení**. Osa, převýšení a výsledky varianty se načtou do
běžných grafů, mapy a statistiky.

## Export dávky do archivu ZIP

1. Na kartě **Dávka** klikněte na **Export ZIP**.
2. Zvolte složku a název souboru. Navržený název je `COYPU_batch_<název konfigurace>_<datum>-<čas>.zip`.
3. Klikněte na **Uložit** a počkejte, až se archiv zapíše.

Archiv obsahuje:

| Cesta v archivu ZIP | Obsah |
|---|---|
| `README.txt`, `batchConfig.json`, `manifest.json` | Přehled, konfigurace dávky a seznam variant s jejich složkami. |
| `comparison/variantMatrix.csv`, `comparison/travelTimeMatrix.csv` | Klíčové údaje a mezistaniční jízdní doby všech variant. |
| `comparison/speedProfileMatrix.csv`, `comparison/cantDeficiencyMatrix.csv` | Rychlost a nedostatek převýšení všech variant na společné síti staničení. |
| `comparison/comparisonReport.txt` / `.pdf` / `.tex` | Srovnávací report ve zvolených formátech. |
| `comparison/plots/` | Grafy přehledu ve formátu PNG nebo SVG, jsou-li zvoleny. |
| `track/mergedAlignment.csv`, `track/junctions.csv`, `track/sourceFiles.txt` | Spojená osa, její spoje a zdrojové soubory. |
| `variants/<id>_<popisek>/` | Pro každou variantu: `variantSpec.json`, protokol výpočtu (`calculationProtocol.txt` / `.pdf` / `.tex`) a data `data/speedProfile.csv`, `data/cantProfile.csv`, `data/kinematics_V1.csv` …; neúspěšná varianta má místo nich `error.txt`. |

Datové soubory CSV se zapisují vždy, ať je **CSV (.csv)** zaškrtnuto, nebo ne. **Markdown (.md)** dialog
nabízí, archiv však žádné soubory Markdown neobsahuje. Výsledky dávky existují jen po dobu běhu COYPU: do
projektu `.coypu` se neukládají, proto archiv ZIP exportujte před ukončením aplikace.

---

[Obsah](index.md) · Předchozí: [Simulace jízdy, grafy a jízdní doby](07-simulation.md) · Další: [Projekty, exporty a nastavení](09-projects-and-exports.md)

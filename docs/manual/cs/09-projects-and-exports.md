# 9 Projekty, exporty a nastavení

[Obsah](index.md) · Předchozí: [Dávkové zpracování a porovnání variant](08-batch.md) · Další: [Formáty souborů](10-file-formats.md)

## Projekty

Projekt COYPU je jeden soubor `.coypu`, který obsahuje veškerou vaši práci na jedné trati. Příkazy jsou na
kartě **Projekt**:

| Tlačítko | Co dělá | Zkratka |
|---|---|---|
| **Nový** | Založí prázdný projekt. | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| **Otevřít…** | Otevře projekt. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| **Uložit** | Uloží projekt. | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| **Uložit jako…** | Uloží projekt pod novým názvem. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| **Nedávné** | Otevře jeden z posledních pěti projektů. | – |
| **Vlastnosti…** | Ukáže vlastnosti projektu. | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| **Export LandXML…** | Uloží osu jako LandXML. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd> |

Název projektu je vlevo od příkazového pole (před prvním uložením *Bezejmenny*). Hvězdička `*` za ním znamená, že projekt obsahuje neuložené změny.

### Založení nového projektu

1. Na kartě **Projekt** klikněte na **Nový**.
2. Obsahuje-li otevřený projekt neuložené změny, COYPU se zeptá *V projektu jsou neuložené změny. Chcete
   je nejdřív uložit?*. Klikněte na **Uložit**, **Zahodit** nebo **Zrušit**.
3. Všechna data se smažou a otevře se okno **Vlastnosti projektu**. Vyplňte alespoň **Název projektu**
   a klikněte na **Použít vlastnosti** (viz [Vlastnosti projektu](#vlastnosti-projektu)).
4. Načtěte data podle kapitoly [Hlavní okno, načítání dat a mapa](03-loading-and-map.md).

### Uložení projektu

1. Klikněte na **Uložit** (<kbd>Ctrl</kbd>+<kbd>S</kbd>). Napoprvé se otevře okno pro název souboru.
2. Zvolte složku a název souboru. Navržený název vychází z názvu projektu, například
   `Kralupy_nad_Vltavou_Neratovice_study.coypu` (písmena s diakritikou se vynechají, mezery a interpunkce se
   nahradí znakem `_`).
3. Uložte soubor. Stavový řádek ukáže *Projekt uložen*.

**Uložit jako…** se vždy zeptá na nový název souboru; projekt pak pokračuje pod novým názvem.

### Otevření projektu

1. Klikněte na **Otevřít…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd>), nebo klikněte na **Nedávné** a vyberte soubor ze seznamu.
2. Objeví-li se dotaz na neuložené změny, odpovězte na něj.
3. Zvolte soubor `.coypu` a otevřete ho. Stavový řádek ukáže *Projekt načten*.

Grafy, mapa, tabulky a reporty se zobrazí tak, jak byly uloženy; nic se nemusí znovu počítat. Soubor nezaznamenává,
s čím byly výsledky spočítány, a proto je COYPU ukazuje jako aktuální. **Nedávné** › **Vymazat seznam** seznam vyprázdní; soubory, které už neexistují, se ze seznamu
vynechávají automaticky.

Projekt uložený novější verzí COYPU s novějším formátem souboru se odmítne s hlášením. Projekty starších verzí
se při otevření převedou; chcete-li převedenou podobu zachovat, uložte je.

### Co projekt obsahuje

| Ukládá se do projektu | Neukládá se do projektu |
|---|---|
| text každého importovaného souboru LandXML a XML TTP, takže projekt už původní soubory nepotřebuje | výsledky dávky (exportujte je tlačítkem **Export ZIP…**, viz [kapitola 8](08-batch.md#export-dávky-do-archivu-zip)) |
| vlastnosti projektu | klíč CARTO mapy |
| mezní hodnoty, návrhový přístup, ručně zadané rychlosti, vozidla, zastávky, zastavovací vzory a jízdní řádové rezervy | |
| vypočtené převýšení, nedostatek převýšení, rychlostní profily, výsledky optimalizace a simulace, report geometrie a matice scénářů | |
| rozvržení okna, motiv, jazyk, jednotky, zobrazená stránka a nastavení a poloha mapy | |
| datová sada pro Karto (viz [níže](#datová-sada-pro-karto)) | |

### Zálohy neuložené práce

Dokud projekt obsahuje neuložené změny, COYPU každých pět minut na pozadí uloží zálohu (stavový řádek ukáže *Záloha
uložena*):

- u uloženého projektu vedle souboru projektu jako `<název projektu>.coypu.bak`,
- u projektu, který ještě nebyl uložen, jako `config\untitled.coypu.bak` ve složce souboru `COYPU.exe`.

Záloha se smaže, když projekt uložíte, založíte nový nebo COYPU řádně ukončíte. Nebylo-li COYPU ukončeno řádně, při
příštím spuštění se zobrazí dotaz *Našla se záloha neuloženého projektu. Chcete ji obnovit?*. Kliknutím na **Ano** zálohu
načtete; obnovená práce je označena jako neuložená, proto ji uložte. Kliknutím na **Ne** zálohu smažete.

## Vlastnosti projektu

Klikněte na **Vlastnosti…** (<kbd>Ctrl</kbd>+<kbd>I</kbd>). Otevře se okno **Vlastnosti projektu**.

![Okno Vlastnosti projektu](../img/09-project-properties.png)

| Skupina | Pole |
|---|---|
| **Projekt** | **Název projektu**, **Autor nebo projektant**, **Číslo zakázky**, **Datum**, **Norma** (seznam návrhů, nebo vlastní text), **Poznámky** |
| **Trať** | **Číslo trati**, **Název trati**, **Kategorie trati** (**Neuvedeno**, **Regionální**, **Celostátní**, **TEN-T**, **Uživatelská**), **Vlastní kategorie** (jen pro **Uživatelská**) |
| **Označení úseku (nepovinné)** | **Traťový úsek**, **Definiční úsek**, **Kód TUDÚ** |
| **Souřadnicový systém** | **Souřadnicový systém** (výchozí `S-JTSK / Bpv`), **Kód EPSG** (výchozí `EPSG:5514`), **Polohové datum** (výchozí `S-JTSK`), **Výškové datum** (výchozí `Bpv`) |

Všechna pole jsou nepovinná. Používají se v navržených názvech souborů, v hlavičce exportu LandXML a v datové
sadě pro Karto. **Kód EPSG** je zde jen popisem pro export; souřadnicový systém, ve kterém se soubory čtou, se
nastavuje v **Nastavení mapy** (viz [Mapa](03-loading-and-map.md#mapa)).

## Export osy do LandXML

COYPU zapíše aktivní osu zpět do souboru LandXML 1.2, například pro program CAD nebo pro jiný člen rodiny COYPU.

1. Na kartě **Projekt** klikněte na **Export LandXML…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd>).
2. Zvolte složku a název souboru. Navržený název je `COYPU_<název projektu>.xml`.
3. Uložte soubor. Stavový řádek potvrdí *Osa exportována do LandXML* s počtem prvků.

Soubor obsahuje:

- jednotky, souřadnicový systém a vlastnosti projektu,
- směrové řešení (prvky **Line**, **Spiral**, **Curve**) – po optimalizaci optimalizovanou osu,
- podélný profil, pokud ho zdrojový soubor obsahoval: jeho lomové body se zakružovacími oblouky o poloměru
  5000 m, zmenšenými tam, kde by se dva sousední oblouky překrývaly (poloměry ze zdrojového souboru se
  nezachovávají),
- převýšení: navržené převýšení D, bylo-li vypočteno, jinak převýšení ze zdrojového souboru, jako kladné
  hodnoty v milimetrech, s rychlostí profilu V150 v každém bodě převýšení (nebo v_init tam, kde rychlost
  vypočtena nebyla).

Není-li načtena žádná osa, COYPU nabídne její načtení. Neaktuální navržené převýšení se neexportuje; COYPU nabídne,
že ho nejdřív spočítá znovu.

## Datová sada pro Karto

Při každém uložení projektu (a v každé záloze) zapíše COYPU do souboru `.coypu` také datovou sadu pro
COYPU Karto, jako položku `karto/dataset.json`. Samostatný příkaz pro ni neexistuje. Datová sada obsahuje
identifikaci trati a projektu, osu koleje po 10 m (ve WGS 84 i ve zdrojových souřadnicích), začátky a konce
oblouků a přechodnic, zastávky a tři zastavovací vzory, rychlostní profily, vozidla a jízdní doby z matice
scénářů. Viz [Formáty souborů](10-file-formats.md#projektový-soubor-coypu).

Nelze-li datovou sadu sestavit, projekt se uloží bez ní a stavový řádek ukáže *Projekt je uložen, ale bez dat
pro COYPU Karto*.

## Přehled exportů

| Co | Kde | Formáty | Kapitola |
|---|---|---|---|
| Report geometrie | **Geometrie** › **Export** | text, PDF, Markdown, LaTeX, CSV | [4](04-cant-design.md#report-geometrie) |
| Mezní hodnoty, ručně zadané rychlosti | **Meze normy…**, **Ruční rychlosti…** › **Exportovat do CSV…** | CSV | [4](04-cant-design.md#mezní-hodnoty-gpk) |
| Přehled posunů | **Posuny osy…** › **Exportovat CSV…** / **Exportovat TXT…** | CSV, text | [5](05-optimisation.md#přehled-posunů) |
| Jedno vozidlo, zastávky | **Vozidla…** › **Exportovat vozidlo do CSV…**, **Zastávky…** › **Exportovat do CSV…** | CSV | [6](06-vehicles-and-stops.md) |
| Report jízdy | **Simulace** › **Export** | text, PDF, Markdown, LaTeX, CSV | [7](07-simulation.md#report-jízdy) |
| Matice scénářů | panel **Matice scénářů** › **Exportovat CSV…** | CSV | [7](07-simulation.md#matice-scénářů) |
| Jednotlivé grafy | pravé tlačítko myši na grafu | obrázek, data CSV | [7](07-simulation.md#práce-s-grafy) |
| Výsledky dávky | **Dávka** › **Export ZIP…** | ZIP | [8](08-batch.md#export-dávky-do-archivu-zip) |
| Osa | **Projekt** › **Export LandXML…** | LandXML 1.2 | tato kapitola |

## Vzhled aplikace

**Vzhled** je na pravém konci každé karty pásu karet:

| Nabídka | Volby |
|---|---|
| **Motiv** | **Podle systému** (světlý nebo tmavý režim Windows), **Světlý**, **Papírový**, **Tmavý**, **Kontrastní** |
| **Barvy grafů** | **Klidné**, **Barevné**, **Černobílé** |
| **Zvýraznění** | **Modrá**, **Petrolejová**, **Fialová**, **Grafitová** – barva hlavních tlačítek a výběru |
| **Jazyk** | **Čeština**, **Deutsch**, **English** |
| **Jednotky** | km/h a km (výchozí), nebo m/s a m |

Změna platí okamžitě, bez restartu. COYPU si mezi spuštěními pamatuje vzhled, jazyk, jednotky, velikost okna
a rozvržení panelů.

## Karta Zobrazení

![Karta Zobrazení pásu karet](../img/09-ribbon-view.png)

| Tlačítko | Co dělá |
|---|---|
| **List trati**, **Report**, **Porovnat varianty** | Přepínají stránku uprostřed okna. |
| **Panely**, **Zdroj XML** | Zobrazují a skrývají panely (viz [kapitola 3](03-loading-and-map.md#další-panely)). |
| **Výchozí rozložení** | Vrátí původní uspořádání okna. |
| **Mapa…** | Otevře **Nastavení mapy** (viz [kapitola 3](03-loading-and-map.md#mapa)). |
| **Zkratky…** | Otevře **Klávesové zkratky** (viz níže). |
| **Předvolby** | **Načíst předvolby…** a **Exportovat předvolby…** |

### Předvolby

Soubor předvoleb je soubor JSON s vaším osobním pracovním prostředím: rozvržením okna, motivem, jednotkami, zkratkami
a psanými příkazy, nastavením malého příkazového pole a vozidly z katalogu.

1. Klikněte na **Předvolby** › **Exportovat předvolby…**, zvolte název souboru (výchozí `config\presets.json` ve složce
   souboru `COYPU.exe`) a uložte ho.
2. Chcete-li předvolby použít, například na jiném počítači, klikněte na **Předvolby** › **Načíst předvolby…**, zvolte
   soubor a potvrďte dotaz *Přepíše se rozvržení oken, zkratky, motiv a jednotky. Chcete pokračovat?*.

Vozidla se obnovují podle názvu v katalogu, proto musí být stejná vozidla v katalogu i na tomto počítači.

### Klávesové zkratky a psané příkazy

1. Na kartě **Zobrazení** klikněte na **Zkratky…**. Okno **Klávesové zkratky** uvádí každý příkaz s jeho názvem
   (**Příkaz**), psaným příkazem (**Psaný příkaz**) a klávesovou zkratkou (**Zkratka**).
2. Chcete-li změnit psaný příkaz, dvakrát na něj klikněte a napište nový.
3. Chcete-li změnit klávesovou zkratku, klikněte na buňku ve sloupci **Zkratka** a stiskněte novou kombinaci
   kláves.
4. Nechcete-li, aby se při psaní otevíralo příkazové pole, zrušte zaškrtnutí **Zadávat příkazy u kurzoru**; příkazové
   pole vpravo nahoře funguje dál.
5. Klikněte na **Uložit zkratky**.

![Okno Klávesové zkratky](../img/03-shortcuts.png)

Každý psaný příkaz a každá zkratka musí být jiné. Jinak okno zůstane otevřené a uvede *Stejný psaný příkaz se opakuje.
Zadejte pro každý příkaz jiný.* nebo *Stejná klávesová zkratka se opakuje. Zadejte pro každý příkaz jinou.* Změny se
ukládají do souboru `config\shortcuts.json` ve složce souboru `COYPU.exe`. Chcete-li se vrátit k výchozímu nastavení,
ukončete COYPU a tento soubor smažte.

## Nápověda, Feeder a Konec

Tato tlačítka jsou na konci karty **Projekt**. **Nápověda** otevře panel **Nápověda** (<kbd>F1</kbd>) nebo **O aplikaci…**
s verzí a licencemi. **Feeder** otevře ve webovém prohlížeči stránku COYPU Feeder. **Konec** ukončí COYPU; aplikace se
zeptá na neuložené změny a nejprve zastaví případný probíhající výpočet.

---

[Obsah](index.md) · Předchozí: [Dávkové zpracování a porovnání variant](08-batch.md) · Další: [Formáty souborů](10-file-formats.md)

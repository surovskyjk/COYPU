# 9 Projekty, exporty a nastavení

[Obsah](index.md) · Předchozí: [Dávkové zpracování a porovnání variant](08-batch.md) · Další: [Formáty souborů](10-file-formats.md)

## Projekty

Projekt COYPU je jeden soubor `.coypu`, který obsahuje veškerou vaši práci na jedné trati. Příkazy jsou na
kartě **Projekt** ve skupině **Projekt**:

| Tlačítko | Úplný název | Zkratka |
|---|---|---|
| **Nový** | *Nový projekt* | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| **Otevřít** | *Otevřít projekt...* | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| **Uložit** | *Uložit projekt* | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| **Uložit jako** | *Uložit projekt jako...* | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| **Vlastnosti** | *Vlastnosti projektu* | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| **Nedávné projekty** | posledních pět otevřených nebo uložených projektů | – |

Titulek okna ukazuje název souboru projektu (před prvním uložením `Bezejmenny.coypu`, v anglickém rozhraní
`Untitled.coypu`). Hvězdička `*` za ním znamená, že projekt obsahuje neuložené změny.

### Založení nového projektu

1. Na kartě **Projekt** klikněte na **Nový**.
2. Obsahuje-li otevřený projekt neuložené změny, COYPU se zeptá *Projekt obsahuje neuložené změny. Uložit je
   před pokračováním?*. Klikněte na **Save** (Uložit), **Discard** (Zahodit) nebo **Cancel** (Zrušit).
3. Všechna data se smažou a otevře se dialog **Vlastnosti projektu**. Vyplňte alespoň **Název projektu:**
   a klikněte na **OK** (viz [Vlastnosti projektu](#vlastnosti-projektu)).
4. Načtěte data podle kapitoly [Hlavní okno, načítání dat a mapa](03-loading-and-map.md).

### Uložení projektu

1. Klikněte na **Uložit** (<kbd>Ctrl</kbd>+<kbd>S</kbd>). Napoprvé se otevře dialog **Uložit projekt jako...**.
2. Zvolte složku a název souboru. Navržený název vychází z názvu projektu, například
   `Kralupy_nad_Vltavou_Neratovice_study.coypu` (písmena s diakritikou se vynechají, mezery a interpunkce se
   nahradí znakem `_`).
3. Klikněte na **Uložit**. Stavový řádek ukáže *Projekt uložen*.

**Uložit jako** se vždy zeptá na nový název souboru; projekt pak pokračuje pod novým názvem.

### Otevření projektu

1. Klikněte na **Otevřít** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd>), nebo klikněte na **Nedávné
   projekty** a vyberte soubor ze seznamu.
2. Objeví-li se dotaz na neuložené změny, odpovězte na něj.
3. Zvolte soubor `.coypu` a klikněte na **Otevřít**. Stavový řádek ukáže *Projekt načten*.

Grafy, mapa, tabulky a reporty se zobrazí přesně tak, jak byly uloženy; nic se nemusí znovu počítat.
**Nedávné projekty** › **Vymazat seznam** seznam vyprázdní; soubory, které už neexistují, se ze seznamu
vynechávají automaticky.

Projekt uložený novější verzí COYPU s novějším formátem souboru se odmítne s hlášením. Projekty starších verzí
se při otevření převedou; chcete-li převedenou podobu zachovat, uložte je.

### Co projekt obsahuje

| Ukládá se do projektu | Neukládá se do projektu |
|---|---|
| text každého importovaného souboru LandXML a XML TTP, takže projekt už původní soubory nepotřebuje | výsledky dávky (exportujte je tlačítkem **Export ZIP**, viz [kapitola 8](08-batch.md#export-dávky-do-archivu-zip)) |
| vlastnosti projektu | klíč CARTO API mapy |
| mezní hodnoty, návrhový přístup, ručně zadané rychlosti, vozidla, zastávky, zastavovací vzory a jízdní řádové rezervy | |
| vypočtené převýšení, nedostatek převýšení, rychlostní profily, výsledky optimalizace a simulace, report geometrie a matice scénářů | |
| rozvržení okna, motiv, jazyk, jednotky, hlavní pohled a nastavení a poloha mapy | |
| datová sada pro Karto (viz [níže](#datová-sada-pro-karto)) | |

### Záložní snímky

Dokud projekt obsahuje neuložené změny, COYPU každých pět minut na pozadí zapíše záložní snímek (stavový řádek
ukáže *Záložní snímek uložen*):

- u uloženého projektu vedle souboru projektu jako `<název projektu>.coypu.bak`,
- u projektu, který ještě nebyl uložen, jako `config\untitled.coypu.bak` ve složce souboru `COYPU.exe`.

Snímek se smaže, když projekt uložíte, založíte nový nebo COYPU řádně ukončíte. Nebyl-li COYPU ukončen řádně,
při příštím spuštění se zobrazí dotaz *Byl nalezen neuložený záložní snímek. Chcete jej obnovit?*. Kliknutím
na **Yes** (Ano) snímek načtete; obnovená práce je označena jako neuložená, proto ji uložte. Kliknutím na
**No** (Ne) snímek smažete.

## Vlastnosti projektu

Klikněte na **Vlastnosti** (<kbd>Ctrl</kbd>+<kbd>I</kbd>). Otevře se dialog **Vlastnosti projektu**.

![Dialog Vlastnosti projektu](../img/09-project-properties.png)

| Skupina | Pole |
|---|---|
| **Identifikace** | **Název projektu:**, **Autor / projektant:**, **Číslo projektu / zakázky:**, **Datum / časové razítko:**, **Cílová norma:** (seznam návrhů, nebo vlastní text), **Popis / poznámky:** |
| **Trať** | **Číslo trati:**, **Název trati:**, **Kategorie trati:** (**Neuvedeno**, **Regionální**, **Celostátní**, **TEN-T**, **Uživatelská**), **Vlastní kategorie:** (jen pro **Uživatelská**) |
| **Označení úseku (nepovinné)** | **Traťový úsek:**, **Definiční úsek:**, **Kód TUDÚ:** |
| **Souřadnicový systém** | **Souřadnicový systém:** (výchozí `S-JTSK / Bpv`), **Kód EPSG:** (výchozí `EPSG:5514`), **Polohové datum:** (výchozí `S-JTSK`), **Výškové datum:** (výchozí `Bpv`) |

Všechna pole jsou nepovinná. Používají se v navržených názvech souborů, v hlavičce exportu LandXML a v datové
sadě pro Karto. **Kód EPSG:** je zde jen popisem pro export; souřadnicový systém, ve kterém se soubory čtou, se
nastavuje v **Nastavení mapy** (viz [Mapa](03-loading-and-map.md#mapa)).

## Export osy do LandXML

COYPU zapíše aktivní osu zpět do souboru LandXML 1.2, například pro program CAD nebo pro jiný člen rodiny COYPU.

1. Na kartě **Projekt** klikněte ve skupině **Export** na **LandXML**
   (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd>).
2. Zvolte složku a název souboru. Navržený název je `COYPU_<název projektu>.xml`.
3. Klikněte na **Uložit**. Hlášení potvrdí *Osa byla exportována do LandXML* s názvem souboru a údajem
   **Počet prvků geometrie**.

Soubor obsahuje:

- jednotky, souřadnicový systém a vlastnosti projektu,
- směrové řešení (prvky **Line**, **Spiral**, **Curve**) – po optimalizaci optimalizovanou osu,
- podélný profil, pokud ho zdrojový soubor obsahoval: jeho lomové body se zakružovacími oblouky o poloměru
  5000 m, zmenšenými tam, kde by se dva sousední oblouky překrývaly (poloměry ze zdrojového souboru se
  nezachovávají),
- převýšení: navržené převýšení D, bylo-li vypočteno, jinak převýšení ze zdrojového souboru, jako kladné
  hodnoty v milimetrech, s rychlostí profilu V150 v každém bodě převýšení (nebo v_init tam, kde rychlost
  vypočtena nebyla).

Není-li načtena žádná osa, zobrazí se hlášení *Žádná data nejsou k dispozici. Proveďte nejprve výpočet.*

## Datová sada pro Karto

Při každém uložení projektu (a v každém záložním snímku) zapíše COYPU do souboru `.coypu` také datovou sadu pro
COYPU Karto, jako položku `karto/dataset.json`. Samostatný příkaz pro ni neexistuje. Datová sada obsahuje
identifikaci trati a projektu, osu koleje po 10 m (ve WGS 84 i ve zdrojových souřadnicích), začátky a konce
oblouků a přechodnic, zastávky a tři zastavovací vzory, rychlostní profily, vozidla a jízdní doby z matice
scénářů. Viz [Formáty souborů](10-file-formats.md#projektový-soubor-coypu).

Nelze-li datovou sadu sestavit, projekt se uloží bez ní a stavový řádek ukáže *Datovou sadu pro Karto se
nepodařilo sestavit, projekt byl uložen bez ní*.

## Přehled exportů

| Co | Kde | Formáty | Kapitola |
|---|---|---|---|
| Report geometrie | **Geometrie** › **Export** | text, PDF, Markdown, LaTeX, CSV | [4](04-cant-design.md#report-geometrie) |
| Tabulky mezních hodnot, ručně zadané rychlosti | **Nastavení pro GPK**, **Nastavení rychlostí** › **Exportovat do CSV** | CSV | [4](04-cant-design.md#nastavení-pro-gpk-mezní-hodnoty) |
| Přehled posunů | **Posuny** › **Export CSV** / **Export TXT** | CSV, text | [5](05-optimisation.md#přehled-posunů) |
| Jedno vozidlo, zastávky | **Exportovat vozidlo do CSV**, **Nastavení zastávek** › **Exportovat do CSV** | CSV | [6](06-vehicles-and-stops.md) |
| Report vozidla | **Simulace** › **Export reportu vozidla** | text, PDF, Markdown, LaTeX, CSV | [7](07-simulation.md#report-vozidla) |
| Matice scénářů | **Exportovat matici scénářů do CSV** | CSV | [7](07-simulation.md#matice-scénářů) |
| Jednotlivé grafy | pravé tlačítko myši na grafu | obrázek, data CSV | [7](07-simulation.md#práce-s-grafy) |
| Výsledky dávky | **Dávka** › **Export ZIP** | ZIP | [8](08-batch.md#export-dávky-do-archivu-zip) |
| Osa | **Projekt** › **Export** › **LandXML** | LandXML 1.2 | tato kapitola |

## Karta Nastavení

![Karta Nastavení pásu karet](../img/09-ribbon-settings.png)

| Skupina | Tlačítka |
|---|---|
| **Motiv** | **Auto** (*Systémový (auto)*: řídí se světlým nebo tmavým režimem Windows), **Světlý** (*Vždy světlý*), **Tmavý** (*Vždy tmavý*). Stavový řádek ukazuje aktivní motiv. |
| **Jazyk** | **Čeština**, **Deutsch**, **English**. Jazyk se změní okamžitě, bez restartu. |
| **Konfigurace** | **Mapa** (**Nastavení mapy**, viz [kapitola 3](03-loading-and-map.md#mapa)), **Vozidla**, **Zastávky**, **Jízdní řádové rezervy** (viz [kapitola 6](06-vehicles-and-stops.md)), **Mezní hodnoty** (viz [kapitola 4](04-cant-design.md#nastavení-pro-gpk-mezní-hodnoty)), **Zkratky** (viz níže) |
| **Předvolby** | **Export** (*Exportovat předvolby...*), **Import** (*Importovat předvolby...*) |

COYPU si mezi spuštěními pamatuje jazyk, motiv, jednotky, velikost okna a rozvržení panelů.

### Předvolby

Soubor předvoleb je soubor JSON s vaším osobním pracovním prostředím: rozvržením okna, motivem, jednotkami,
zkratkami a aliasy, nastavením plovoucího příkazového vstupu a vozidly z katalogu v jednotlivých pozicích
vozidel.

1. Ve skupině **Předvolby** klikněte na **Export**, zvolte název souboru (výchozí `config\presets.json` ve složce
   souboru `COYPU.exe`) a klikněte na **Uložit**.
2. Chcete-li předvolby použít, například na jiném počítači, klikněte na **Import**, zvolte soubor a potvrďte
   dotaz *Tímto se přepíše aktuální rozvržení, zkratky, motiv a jednotky. Pokračovat?* tlačítkem **Yes** (Ano).

Vozidla se obnovují podle názvu v katalogu, proto musí být stejná vozidla v katalogu i na tomto počítači.

### Klávesové zkratky a aliasy

1. Na kartě **Nastavení** klikněte na **Zkratky**. Dialog **Zkratky** uvádí každý příkaz s jeho názvem
   (**Příkaz**), aliasem (**Alias**) a klávesovou zkratkou (**Zkratka**).
2. Chcete-li změnit alias, dvakrát na něj klikněte a napište nový.
3. Chcete-li změnit klávesovou zkratku, klikněte na buňku ve sloupci **Zkratka** a stiskněte novou kombinaci
   kláves.
4. Nechcete-li, aby se při psaní otevíralo příkazové pole, zrušte zaškrtnutí **Povolit plovoucí příkazový
   vstup**; pole **Příkaz...** ve stavovém řádku funguje dál.
5. Klikněte na **OK**.

![Dialog Zkratky](../img/03-shortcuts.png)

Každý alias a každá zkratka musí být jedinečné, jinak **OK** ukáže *Duplicitní alias, zadejte pro každý příkaz
jedinečný alias.* nebo *Duplicitní klávesová zkratka, přiřaďte každému příkazu jedinečnou kombinaci kláves.*
Změny se ukládají do souboru `config\shortcuts.json` ve složce souboru `COYPU.exe`. Chcete-li se vrátit
k výchozímu nastavení, ukončete COYPU a tento soubor smažte.

## Skupina Relace

Skupina **Relace** na kartě **Projekt** má tři tlačítka: **Nápověda** (<kbd>F1</kbd>) zobrazí panel
**Nápověda**, **Feeder** otevře ve webovém prohlížeči webovou stránku COYPU Feeder a **Konec** ukončí COYPU.
Při ukončení se COYPU zeptá na neuložené změny a nejprve zastaví případný probíhající výpočet.

---

[Obsah](index.md) · Předchozí: [Dávkové zpracování a porovnání variant](08-batch.md) · Další: [Formáty souborů](10-file-formats.md)

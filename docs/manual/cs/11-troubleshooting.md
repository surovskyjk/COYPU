# 11 Řešení problémů a časté dotazy

[Obsah](index.md) · Předchozí: [Formáty souborů](10-file-formats.md)

## Spuštění COYPU

**Windows odmítá spustit `COYPU.exe`.**
Program není digitálně podepsán. V okně SmartScreen klikněte na **Další informace** a potom na **Přesto
spustit** (viz [Instalace](01-installation.md#první-spuštění)).

**Při spuštění se COYPU ptá *Našla se záloha neuloženého projektu. Chcete ji obnovit?***
COYPU nebylo minule řádně ukončeno. Kliknutím na **Ano** zálohu načtete a potom ji uložte; kliknutím na **Ne** ji
smažete (viz [Zálohy neuložené práce](09-projects-and-exports.md#zálohy-neuložené-práce)).

**Panely jsou na špatném místě nebo některý panel chybí.**
Zobrazte panel příkazem **Zobrazení** › **Panely**, nebo klikněte na stejné kartě na **Výchozí rozložení** a potvrďte
tlačítkem **Ano**.

**Soubor nelze přečíst nebo uložit.**
Hlášení uvádí, co dělat: **Vybrat jiný soubor…**, **Uložit jinam…** nebo **Zkusit znovu**. **Podrobnosti** ukážou
technický důvod. Dříve načtená data zůstanou beze změny.

## Mapa a načítání

**Mapa zůstává šedá.**
Mapa potřebuje připojení k internetu. Vše ostatní funguje i bez něj.

**Osa se v mapě zobrazuje na špatném místě, nebo vůbec.**
Souřadnicový systém souboru neodpovídá vstupnímu kódu EPSG. Nastavte ho v **Zobrazení** › **Mapa…**
(**Souřadnicový systém souboru LandXML (EPSG)**, výchozí `EPSG:5514`) a soubor načtěte znovu.

**V seznamu chybějí mapové podklady CARTO.**
Nabízejí se jen tehdy, je-li v **Nastavení mapy** zadán klíč CARTO.

**Soubor LandXML se načte, ale převýšení nebo podélný profil je plochý.**
Soubor neobsahuje elementy `CantStation` (COYPU použije nulové převýšení) nebo body `PVI` (COYPU použije
vodorovnou kolej). Viz [Formáty souborů](10-file-formats.md#landxml).

**Při připojení souboru se otevře okno *Zkontrolovat napojení*.**
Nový soubor se s osou překrývá, nechává mezeru nebo na ni v místě napojení nenavazuje. Zkontrolujte ho tlačítkem
**Ukázat v mapě** a potom zvolte **Oříznout a připojit** (nebo **Připojit**), případně **Zrušit** (viz [Připojení dalších souborů LandXML](03-loading-and-map.md#připojení-dalších-souborů-landxml)).

## Návrh převýšení

**Žádná rychlost není vyšší než 120 km/h.**
Výpočet začíná na hodnotě **Výchozí zkušební rychlost [km/h]** (ve výchozím stavu 120) a postupuje jen směrem dolů.
Zvyšte ji v **Geometrie** › **Meze normy…** a výpočet spusťte znovu (viz
[Návrh převýšení](04-cant-design.md#jak-výpočet-funguje)).

***Návrh pro … je jen předběžný.***
Výpočet u uvedených profilů nedosáhl ustálené rychlosti. Zvyšte **Krok snižování rychlosti** nebo snižte **Výchozí
zkušební rychlost** a spusťte výpočet znovu.

**Posoudit stávající je zašedlé.**
Je aktivní optimalizace osy. Skutečné převýšení patří k původní ose. Kliknutím na **Původní osa** se k ní vraťte, nebo
použijte **Navrhnout převýšení**.

**Čísla jsou šedá a panel uvádí *Po výpočtu se změnilo*.**
Výsledek je neaktuální, protože se změnil jeho vstup. Klikněte na **Spočítat znovu**. Do té doby ho nelze exportovat.

***Zatím nejsou žádné výsledky. Nejprve spusťte výpočet.***
Příkaz potřebuje osu nebo výsledek výpočtu. Načtěte osu a nejprve klikněte na **Navrhnout převýšení**.

**Optimalizace hlásí *Žádný prvek nebyl upraven*.**
Žádnou skupinu oblouků nebylo možné v mezích zlepšit. Hlášení uvádí důvody, například *Přímá je kratší než L min* nebo
*V mezích d max není možné zlepšení*. Zvyšte **Největší příčný posun d max [m]** nebo snižte **Nejmenší délka prvku
L min [m]**, případně zkontrolujte, co se smí v jednotlivých sestavách změnit (viz
[Které oblouky se optimalizují](05-optimisation.md#které-oblouky-se-optimalizují)).

## Simulace

***Vozidlo není pro zvolené rychlosti schváleno***
Hodnota **Největší nedostatek převýšení I [mm]** vozidla je nižší než nedostatek převýšení aktivního rychlostního
profilu. Zvolte v seznamu **Rychlostní profil** nižší profil, nebo vozidlo změňte (viz
[Rychlostní profily a schválení vozidel](07-simulation.md#rychlostní-profily-a-schválení-vozidel)).

**Rychlostní profil je v seznamu zašedlý.**
Zatím nemá data (nejprve navrhněte převýšení; **Traťová rychlost z TTP** potřebuje soubor XML TTP), nebo pro
něj není schváleno žádné vozidlo. Důvod uvádí bublinová nápověda.

***Na části trati vychází dovolená rychlost 0 km/h…***
Některé prvky jsou v tomto profilu omezeny na 0 km/h, takže by jimi vlak nikdy neprojel. Vyhledejte je
v reportu geometrie nebo v řádku **Rychlost** a zkontrolujte mezní hodnoty a návrhový přístup.

***Vlak je delší než celý úsek.***
Vozidlo je delší než trať. Zkontrolujte **Délka [m]** v okně **Vozidla**.

***Chybí osa nebo dovolené rychlosti…***
Před výpočtem jízdy načtěte osu a navrhněte převýšení (nebo načtěte soubor XML TTP).

***Počkejte, až skončí probíhající výpočet***
Najednou může běžet jen jeden výpočet. Počkejte na jeho konec, nebo ho ukončete tlačítkem **Zastavit** ve stavovém
řádku, a zkuste to znovu.

**Vlak v některých zastávkách nezastavuje.**
Vlak zastavuje jen v zastávkách aktivního zastavovacího vzoru. Zkontrolujte zaškrtnutí ve sloupcích **Os**,
**Sp** a **Ex** v okně **Zastávky** a pole **Aktivní zastavovací vzor**. Vzor potřebuje alespoň dvě
zastávky.

**Panel matice scénářů hlásí *Neaktuální…***
Od výpočtu matice se změnily zastávky, vozidla, rychlostní profily nebo osa. Klikněte na **Spočítat znovu…**.

## Vozidla

**Můj soubor vozidla se v katalogu nezobrazuje.**
Soubor musí mít příponu `.csv` a být ve složce `vehicles` vedle souboru `COYPU.exe`. V okně **Katalog vozidel**
klikněte na **Načíst znovu složku**, nebo COYPU spusťte znovu. Chybí-li v souboru název, vozidlo se v seznamu uvede pod
názvem souboru. Viz [Vozidlo (CSV)](10-file-formats.md#vozidlo-csv).

**Načíst tři základní vozidla hlásí chybějící vozidlo.**
Jedno ze tří vozidel katalogu není ve složce `vehicles` (například proto, že byl soubor přejmenován). Toto vozidlo
projektu zůstane beze změny.

## Dávka

**Spočítat varianty zobrazí hlášení, místo aby dávku spustilo.**
Hlášení uvádí, co chybí nebo je chybně, například *Přidejte alespoň jeden soubor LandXML*, *Přidejte alespoň jeden
zastavovací vzor*, *Přidejte alespoň jeden návrhový přístup* nebo *Krok musí být větší než 0*. Opravte to a klikněte znovu
na **Spočítat varianty**.

**Porovnání ukazuje u rychlosti jízdy `-` a u jízdní doby `--:--`.**
Tyto údaje patří vozidlu 1 a vozidlo 1 není schváleno pro **Dovolené rychlosti** dávky. Zvolte v části **Výstup** nižší
profil, nebo dejte na první místo schválené vozidlo (viz [Porovnání variant](08-batch.md#porovnání-variant)).

**Po restartu jsou výsledky dávky pryč.**
Výsledky dávky se do projektu neukládají. Před ukončením COYPU je exportujte tlačítkem **Export ZIP…**.

## Projekty

***project format version … is newer than supported version …***
Projekt byl uložen novější verzí COYPU. Aktualizujte COYPU (viz [Instalace](01-installation.md#aktualizace)).
Toto hlášení je i v české verzi anglicky.

***Projekt je uložen, ale bez dat pro COYPU Karto***
Projekt samotný je uložen úplně; chybí jen položka `karto/dataset.json`. Uložte ho znovu, až budou osa
a zastávky úplné.

**Okno Klávesové zkratky zůstane otevřené a hlásí, že se něco opakuje.**
Dva příkazy mají stejný psaný příkaz nebo stejnou kombinaci kláves. Jeden z nich změňte.

**Jak obnovím všechna nastavení?**
Ukončete COYPU, smažte složku `config` vedle souboru `COYPU.exe` a klíč registru
`HKEY_CURRENT_USER\Software\COYPU\COYPU` (viz
[Kde jsou uložena nastavení a data](01-installation.md#kde-jsou-uložena-nastavení-a-data)).

---

[Obsah](index.md) · Předchozí: [Formáty souborů](10-file-formats.md)

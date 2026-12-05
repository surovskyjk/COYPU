# 11 Řešení problémů a časté dotazy

[Obsah](index.md) · Předchozí: [Formáty souborů](10-file-formats.md)

## Spuštění COYPU

**Windows odmítá spustit `COYPU.exe`.**
Program není digitálně podepsán. V okně SmartScreen klikněte na **Další informace** a potom na **Přesto
spustit** (viz [Instalace](01-installation.md#první-spuštění)).

**Při spuštění se COYPU ptá *Byl nalezen neuložený záložní snímek. Chcete jej obnovit?***
COYPU nebyl minule řádně ukončen. Kliknutím na **Yes** (Ano) snímek načtete a potom ho uložte; kliknutím na
**No** (Ne) ho smažete (viz [Záložní snímky](09-projects-and-exports.md#záložní-snímky)).

**Panely jsou na špatném místě nebo některý panel chybí.**
Zobrazte panel na kartě **Zobrazení** ve skupině **Panely**, nebo klikněte ve skupině **Rozvržení** na
**Obnovit** a potvrďte tlačítkem **Yes** (Ano).

## Mapa a načítání

**Mapa zůstává šedá.**
Mapa potřebuje připojení k internetu. Vše ostatní funguje i bez něj.

**Osa se v mapě zobrazuje na špatném místě, nebo vůbec.**
Souřadnicový systém souboru neodpovídá vstupnímu kódu EPSG. Nastavte ho v **Nastavení** › **Konfigurace** ›
**Mapa** (**Souřadnicový systém LandXML na vstupu**, výchozí `EPSG:5514`) a soubor načtěte znovu.

**V seznamu chybějí mapové podklady CARTO.**
Nabízejí se jen tehdy, je-li v **Nastavení mapy** zadán API klíč CARTO.

**Soubor LandXML se načte, ale převýšení nebo podélný profil je plochý.**
Soubor neobsahuje elementy `CantStation` (COYPU použije nulové převýšení) nebo body `PVI` (COYPU použije
vodorovnou kolej). Viz [Formáty souborů](10-file-formats.md#landxml).

**Při připojení souboru se otevře okno *Kontrola napojení*.**
Nový soubor se s osou překrývá, nechává mezeru nebo na ni v místě napojení nenavazuje. Zkontrolujte ho tlačítkem
**Ukázat v mapě** a potom zvolte **Oříznout a připojit** (nebo **Připojit**), případně **Cancel** (Zrušit)
(viz [Připojení dalších souborů LandXML](03-loading-and-map.md#připojení-dalších-souborů-landxml)).

## Návrh převýšení

**Žádná rychlost není vyšší než 120 km/h.**
Výpočet začíná na hodnotě **Výchozí rychlost v_init [km/h]:** (ve výchozím stavu 120) a postupuje jen směrem
dolů. Zvyšte ji v **Nastavení pro GPK** a výpočet spusťte znovu (viz
[Návrh převýšení](04-cant-design.md#jak-výpočet-funguje)).

***Výpočet převýšení nekonvergoval pro …***
Výpočet u uvedených profilů nedosáhl stabilní rychlosti v rámci svého limitu; hodnoty jsou předběžné. Zvyšte
krok iterace nebo snižte výchozí rychlost a spusťte výpočet znovu.

**Skutečnost je zašedlá.**
Je aktivní optimalizace osy. Zřízené převýšení patří k importované geometrii. Kliknutím na **Vymazat opt.** se
vraťte k importované ose, nebo použijte **Návrh**.

***Žádná data nejsou k dispozici. Proveďte nejprve výpočet.***
Příkaz potřebuje osu nebo výsledek výpočtu. Načtěte osu a nejprve klikněte na **Návrh**.

**Optimalizace hlásí *Žádný prvek nebyl upraven*.**
Žádnou skupinu oblouků nebylo možné v mezích zlepšit. Hlášení uvádí důvody, například *Přímá kratší než L_min*
nebo *Žádné proveditelné zlepšení v mezích d_max*. Zvyšte **d_max** nebo snižte **L_min**, případně
zkontrolujte, které režimy sestav jsou zapnuté (viz
[Které oblouky se optimalizují](05-optimisation.md#které-oblouky-se-optimalizují)).

## Simulace

***Vozidlo 1: Vozidlo není schváleno pro aktivní rychlostní profil***
Hodnota **Max. nedostatek převýšení I [mm]:** vozidla je nižší než nedostatek převýšení aktivního rychlostního
profilu. Zvolte v seznamu **Rychlostní profil** nižší profil, nebo vozidlo změňte (viz
[Rychlostní profily a schválení vozidel](07-simulation.md#rychlostní-profily-a-schválení-vozidel)).

**Rychlostní profil je v seznamu zašedlý.**
Zatím nemá data (nejprve navrhněte převýšení; **Traťová rychlost z TTP** potřebuje soubor XML TTP), nebo pro
něj není schváleno žádné vozidlo. Důvod uvádí bublinová nápověda.

***Zvolený návrhový profil nedovoluje na části trati žádnou rychlost…***
Některé prvky jsou v tomto profilu omezeny na 0 km/h, takže by jimi vlak nikdy neprojel. Vyhledejte je
v reportu geometrie nebo v grafu rychlosti a zkontrolujte mezní hodnoty a návrhový přístup.

***Délka vlaku je větší než celková délka úseku!***
Vozidlo je delší než simulovaná trať. Zkontrolujte **Délka [m]** v dialogu **Nastavení parametrů vozidla**.

***Nejsou k dispozici data osy ani rychlostního profilu pro simulaci***
Před spuštěním simulace načtěte osu a navrhněte převýšení (nebo načtěte soubor XML TTP).

***Počkejte na dokončení probíhajícího výpočtu***
Ještě běží simulace, optimalizace, matice scénářů nebo dávka. Počkejte na její konec (nebo matici scénářů
zrušte tlačítkem **Zrušit matici** ve stavovém řádku) a zkuste to znovu.

**Simulace některé zastávky vynechává.**
Vlak zastavuje jen v zastávkách aktivního zastavovacího vzoru. Zkontrolujte zaškrtnutí ve sloupcích **Os**,
**Sp** a **Ex** v **Nastavení zastávek** a pole **Aktivní zastavovací vzor:**. Vzor potřebuje alespoň dvě
zastávky.

**Panel matice scénářů hlásí *Tyto výsledky jsou zastaralé…***
Od výpočtu matice se změnily zastávky, vozidla, rychlostní profily nebo osa. Klikněte na **Spustit znovu**.

**Tlačítko na pásu karet najednou ukazuje jiný popisek, například *Vypočítat rychlost vlaku* místo *Spustit
simulaci*.**
Některá tlačítka po změně svého stavu ukazují svůj úplný název. Jde o tentýž příkaz.

## Vozidla

**Můj soubor vozidla se v katalogu nezobrazuje.**
Soubor musí mít příponu `.csv` a být ve složce `vehicles` vedle souboru `COYPU.exe`. V okně **Katalog vozidel**
klikněte na **Znovu načíst**, nebo COYPU spusťte znovu. Chybí-li v souboru název, vozidlo se v seznamu uvede pod
názvem souboru. Viz [Vozidlo (CSV)](10-file-formats.md#vozidlo-csv).

**Načíst základní trojici hlásí chybějící vozidlo.**
Jedno ze tří vozidel katalogu není ve složce `vehicles` (například proto, že byl soubor přejmenován). Tato pozice
zůstane beze změny.

## Dávka

**Spustit v dialogu Dávkové zpracování zobrazí hlášení, místo aby dávku spustilo.**
Hlášení a řádek vlevo dole v dialogu uvádějí, co chybí nebo je chybně, například *Přidejte alespoň jeden soubor
LandXML*, *Přidejte alespoň jeden zastavovací vzor*, *Přidejte alespoň jeden návrhový přístup* nebo *Krok
citlivostní analýzy musí být větší než nula*. Opravte to a klikněte znovu na **Spustit**.

**Přehled ukazuje u dosažené rychlosti `-` a u jízdní doby `--:--`.**
Tyto údaje patří vozidlu 1 a vozidlo 1 není schváleno pro **Návrhový profil** dávky. Zvolte na záložce
**Výstup** nižší návrhový profil, nebo na pozici 1 dejte schválené vozidlo (viz
[Porovnání variant](08-batch.md#porovnání-variant)).

**Po restartu jsou výsledky dávky pryč.**
Výsledky dávky se do projektu neukládají. Před ukončením COYPU je exportujte tlačítkem **Export ZIP**.

## Projekty

***project format version … is newer than supported version …***
Projekt byl uložen novější verzí COYPU. Aktualizujte COYPU (viz [Instalace](01-installation.md#aktualizace)).
Toto hlášení je i v české verzi anglicky.

***Datovou sadu pro Karto se nepodařilo sestavit, projekt byl uložen bez ní***
Projekt samotný je uložen úplně; chybí jen položka `karto/dataset.json`. Uložte ho znovu, až budou osa
a zastávky úplné.

**Dialog Zkratky odmítá OK s hlášením *Duplicitní alias…* nebo *Duplicitní klávesová zkratka…*.**
Dva příkazy mají stejný alias nebo stejnou kombinaci kláves. Jeden z nich změňte.

**Jak obnovím všechna nastavení?**
Ukončete COYPU, smažte složku `config` vedle souboru `COYPU.exe` a klíč registru
`HKEY_CURRENT_USER\Software\COYPU\COYPU` (viz
[Kde jsou uložena nastavení a data](01-installation.md#kde-jsou-uložena-nastavení-a-data)).

---

[Obsah](index.md) · Předchozí: [Formáty souborů](10-file-formats.md)

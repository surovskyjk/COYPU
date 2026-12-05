# 2 Rychlý start

[Obsah](index.md) · Předchozí: [Instalace](01-installation.md) · Další: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md)

Tato kapitola vás jednou provede celým postupem: načtení osy, návrh převýšení, nastavení vlaků a zastávek,
spuštění simulace, odečtení jízdní doby a uložení projektu. Potřebujete jeden soubor LandXML se směrovým
řešením osy, například trať exportovanou nástrojem COYPU Feeder. Snímky obrazovky ukazují 18,2 km dlouhou
jednokolejnou trať exportovanou nástrojem COYPU Feeder (geometrie proložená podle OpenStreetMap, nikoli
zaměřená osa).

## Než začnete: souřadnicový systém

COYPU nečte souřadnicový systém ze souboru LandXML. Použije kód nastavený v dialogu **Nastavení mapy**, což je
**EPSG:5514** (S-JTSK / Křovák, používaný v České republice), pokud ho nezměníte.

1. Používá-li váš soubor jiný souřadnicový systém, otevřete kartu **Nastavení** a ve skupině **Konfigurace**
   klikněte na **Mapa**.
2. Do pole **Souřadnicový systém LandXML na vstupu** zadejte kód EPSG (například `EPSG:5514`).
3. Klikněte na **OK**.

## Krok za krokem

1. Spusťte COYPU. Otevře se nový prázdný projekt (v titulku okna *Bezejmenny.coypu*).
2. Na kartě **Projekt** klikněte ve skupině **Otevřít** na **LandXML** (nebo stiskněte <kbd>Ctrl</kbd>+<kbd>L</kbd>).
3. Vyberte soubor LandXML a klikněte na **Otevřít**. Obsahuje-li soubor více os, zvolte jednu v dialogu
   **Výběr osy** a klikněte na **OK**.
4. Zkontrolujte výsledek: osa je vykreslena v mapě, křivost se zobrazí v panelu **GPK a rychlostní profil**
   a podélný profil v panelu **Grafy - podélný profil**. Krok **1. Načíst LandXML** v panelu **Postup práce**
   zezelená.
5. Otevřete kartu **Geometrie** a ve skupině **Výpočet** klikněte na **Návrh** (nebo stiskněte
   <kbd>Ctrl</kbd>+<kbd>G</kbd>). COYPU navrhne převýšení a vypočte dovolené rychlosti profilů V100, V130,
   V150 a VK. Stavový řádek ukáže *Jádro: Geometrie spočtena*.
6. Otevřete kartu **Simulace** a ve skupině **Konfigurace** klikněte na **Vozidla**.
7. V dialogu **Nastavení parametrů vozidla** zvolte na kartě **Vozidlo 1** vozidlo ze seznamu **Katalog:**, nebo
   klikněte na **Načíst základní trojici** a potvrďte tlačítkem **Yes** (Ano); získáte tři typická vozidla.
   Klikněte na **OK**.
8. Ve skupině **Konfigurace** klikněte na **Zastávky**.
9. V dialogu **Nastavení zastávek** klikněte pro každou zastávku na **Přidat řádek** a zadejte její **Název
   zastávky** a **Staničení [km]**, nebo klikněte na **Načíst z CSV** a načtěte soubor zastávek. Potřebujete
   alespoň dvě zastávky. Klikněte na **OK**.
10. Ve skupině **Výpočet** klikněte na **Spustit simulaci** (nebo stiskněte <kbd>Ctrl</kbd>+<kbd>R</kbd>). Ve
    stavovém řádku se objeví ukazatel průběhu. Když zmizí, stavový řádek ukáže *Simulace dokončena* se
    seznamem vyhodnocených rychlostních profilů.
11. V pravé oblasti panelů klikněte na záložku **Statistika trati**. V seznamu **Vozidlo** zvolte vozidlo:
    karty ukazují **Celkový čas jízdy**, dobu **Počátek → Cíl** a dobu **Jízdní řád O→D** s jízdními řádovými
    rezervami.
12. Na kartě **Projekt** klikněte na **Uložit** (nebo stiskněte <kbd>Ctrl</kbd>+<kbd>S</kbd>), zvolte složku a název
    souboru a klikněte na **Uložit**. Projekt se zapíše jako jeden soubor `.coypu`.

![Výsledky simulace: rychlostní průběh tří vozidel nad dovolenou rychlostí V150, zastávky v grafech a v mapě](../img/02-quick-start-result.png)

Pokud hlášení uvádí, že vozidlo *není schváleno pro aktivní rychlostní profil*, je dovolený nedostatek
převýšení tohoto vozidla nižší než ten, pro který byl aktivní rychlostní profil navržen. Zvolte nižší profil
(například **V130 [km/h]**) v seznamu **Rychlostní profil** na kartě **Simulace**; viz
[Simulace jízdy](07-simulation.md#rychlostní-profily-a-schválení-vozidel).

## Co dál

- Upřesněte mezní hodnoty návrhu převýšení: [Návrh převýšení a rychlostní profily](04-cant-design.md).
- Přidejte traťové rychlosti ze souboru XML TTP: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md#načtení-traťových-rychlostí-z-xml-ttp).
- Porovnejte najednou zastavovací vzory a vozidla: [Matice scénářů](07-simulation.md#matice-scénářů).

---

[Obsah](index.md) · Předchozí: [Instalace](01-installation.md) · Další: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md)

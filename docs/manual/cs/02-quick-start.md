# 2 Rychlý start

[Obsah](index.md) · Předchozí: [Instalace](01-installation.md) · Další: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md)

Tato kapitola vás jednou provede celým postupem: načtení osy, návrh převýšení, nastavení vlaků a zastávek,
výpočet jízdy, odečtení jízdní doby a uložení projektu. Potřebujete jeden soubor LandXML se směrovým
řešením osy, například trať exportovanou nástrojem COYPU Feeder. Snímky obrazovky ukazují 18,2 km dlouhou
jednokolejnou trať exportovanou nástrojem COYPU Feeder (geometrie proložená podle OpenStreetMap, nikoli
zaměřená osa).

## Než začnete: souřadnicový systém

COYPU nečte souřadnicový systém ze souboru LandXML. Použije kód nastavený v okně **Nastavení mapy**, což je
**EPSG:5514** (S-JTSK / Křovák, používaný v České republice), pokud ho nezměníte.

1. Používá-li váš soubor jiný souřadnicový systém, otevřete kartu **Zobrazení** a klikněte na
   **Mapa…**.
2. Do pole **Souřadnicový systém souboru LandXML (EPSG)** zadejte kód EPSG (například `EPSG:5514`).
3. Klikněte na **Použít nastavení mapy**.

## Krok za krokem

Kroky práce jsou uvedeny vlevo pod nadpisem **Postup práce**. U každého kroku je jeho výsledek, hotový krok dostane
zatržítko a kliknutím se krok spustí. Stejné příkazy jsou na pásu karet.

1. Spusťte COYPU. Otevře se nový prázdný projekt.
2. Uprostřed prázdného listu klikněte na **Načíst LandXML…** (nebo stiskněte <kbd>Ctrl</kbd>+<kbd>L</kbd>).
3. Vyberte soubor LandXML a otevřete ho. Obsahuje-li soubor více os, zvolte jednu v okně **Vybrat osu** a klikněte na
   **Načíst osu**.
4. Zkontrolujte výsledek: osa je vykreslena v mapě a pod ní list ukazuje směrové poměry s poloměry a niveletu. Krok
   **Geometrie** uvádí počet prvků.
5. Otevřete kartu **Geometrie** a klikněte na **Navrhnout převýšení** (nebo stiskněte <kbd>Ctrl</kbd>+<kbd>G</kbd>).
   COYPU navrhne převýšení a vypočte dovolené rychlosti V100, V130, V150 a VK. Stavový řádek ukáže *Převýšení
   a rychlosti spočítány*.
6. Klikněte vlevo na krok **Vozidlo**, nebo na kartě **Simulace** na **Vozidla…**.
7. V seznamu **Katalog** vyberte vozidlo a klikněte na **Nahradit zobrazené**, nebo klikněte na **Načíst tři základní
   vozidla** a potvrďte. Klikněte na **Použít vozidla**.
8. Klikněte vlevo na krok **Zastávky**, nebo na kartě **Simulace** na **Zastávky…**.
9. Pro každou zastávku klikněte na **Přidat řádek** a zadejte **Název zastávky** a **Staničení [km]**, nebo klikněte
   na **Načíst z CSV…** a načtěte soubor zastávek. Potřebujete alespoň dvě zastávky. Klikněte na **Použít zastávky**.
10. Na kartě **Simulace** zvolte **Rychlostní profil**. V příkladu je to **V130**, protože jedno ze tří vozidel je
    schváleno jen do tohoto profilu. Potom klikněte na **Spočítat jízdu** (nebo stiskněte
    <kbd>Ctrl</kbd>+<kbd>R</kbd>). Stavový řádek ukazuje průběh a na konci *Jízda spočítána* se seznamem spočítaných
    rychlostních profilů.
11. Přečtěte si výsledek: jízda je vykreslena v řádku **Rychlost** a panel **Jízda** vpravo ukazuje **Jízdní doba**
    a **Největší rychlost**. **Podrobná statistika** pod ním uvádí také údaje **Jízdní doba mezi krajními zastávkami**
    a **Jízdní doba podle jízdního řádu** s rezervami.
12. Na kartě **Projekt** klikněte na **Uložit** (nebo stiskněte <kbd>Ctrl</kbd>+<kbd>S</kbd>), zvolte složku a název
    souboru a uložte ho. Projekt se zapíše jako jeden soubor `.coypu`.

![Výsledek výpočtu: jízda tří vozidel pod dovolenou rychlostí V130, zastávky v listu a v mapě](../img/02-quick-start-result.png)

Oranžové upozornění vpravo označuje něco ke kontrole. *Vozidlo není pro zvolené rychlosti schváleno* znamená, že
dovolený nedostatek převýšení vozidla je nižší než ten, pro který byl aktivní rychlostní profil navržen. Zvolte nižší
profil v seznamu **Rychlostní profil** na kartě **Simulace**; viz
[Simulace jízdy](07-simulation.md#rychlostní-profily-a-schválení-vozidel).

## Co dál

- Upřesněte mezní hodnoty návrhu převýšení: [Návrh převýšení a rychlostní profily](04-cant-design.md).
- Přidejte traťové rychlosti ze souboru XML TTP: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md#načtení-traťových-rychlostí-z-xml-ttp).
- Porovnejte najednou zastavovací vzory a vozidla: [Matice scénářů](07-simulation.md#matice-scénářů).

---

[Obsah](index.md) · Předchozí: [Instalace](01-installation.md) · Další: [Hlavní okno, načítání dat a mapa](03-loading-and-map.md)

# 1 Instalace

[Obsah](index.md) · Další: [Rychlý start](02-quick-start.md)

## Systémové požadavky

- **Windows.** Vydaná verze je jediný spustitelný soubor `COYPU.exe`. Instalační program ani práva
  správce nejsou potřeba.
- **Připojení k internetu při práci s mapou.** Mapa je webová stránka zobrazená uvnitř aplikace: knihovnu
  mapy načítá z veřejných serverů a mapové dlaždice z OpenStreetMap, ČÚZK nebo CARTO. Všechny výpočty fungují
  bez připojení; jen mapa zůstane prázdná.
- **Složka, do které můžete zapisovat**, pro `COYPU.exe` (například složka v *Dokumentech*). COYPU ukládá část
  své konfigurace vedle spustitelného souboru (viz [Kde jsou uložena nastavení a data](#kde-jsou-uložena-nastavení-a-data)).

Chcete-li COYPU spouštět ze zdrojového kódu (v libovolném systému, kde je k dispozici PySide6 s Qt WebEngine),
potřebujete Python a Git; při vývoji byl použit Python 3.14. Nainstalujte závislosti s pevně danými verzemi
a spusťte `main.py`:

```
pip install -r requirements.txt
python main.py
```

## Stažení

1. Otevřete repozitář COYPU na GitHubu a v pravém sloupci klikněte na **Releases**.
2. V nejnovějším vydání stáhněte soubor `COYPU.exe`.
3. Přesuňte `COYPU.exe` do složky, ve které ho chcete mít.

COYPU bude možné instalovat a aktualizovat také pomocí nástroje COYPU Launcher, až bude vydán.

## První spuštění

1. Dvakrát klikněte na `COYPU.exe`.
2. Program není digitálně podepsán, a proto může Windows SmartScreen nejprve zobrazit varování. Klikněte na
   **Další informace** a potom na **Přesto spustit**.
3. Otevře se hlavní okno s prázdným projektem. Nahoře je pás karet, vlevo kroky práce (**Postup práce**), uprostřed
   list trati a vpravo panely **Prvek** a **Jízda**. List je zatím prázdný a nabízí **Načíst LandXML…** a **Otevřít
   projekt…**. Stavový řádek ukazuje stav aplikace, souřadnicový systém a normu projektu.

![Hlavní okno po prvním spuštění s prázdným projektem: list nabízí načtení trati](../img/01-first-start.png)

4. Rozhraní se poprvé spustí v angličtině. Chcete-li jazyk změnit, klikněte na pravém konci pásu karet
   na **Look** (**Vzhled**) a pod **Language** (**Jazyk**) zvolte **Čeština**, **Deutsch** nebo **English**. Volba se
   zapamatuje.
5. Pokud COYPU nebylo minule řádně ukončeno, zeptá se **Obnovit projekt** – *Našla se záloha neuloženého
   projektu. Chcete ji obnovit?* Klikněte na **Ano**, chcete-li pokračovat v práci od poslední zálohy (otevře se jako
   neuložený projekt), nebo na **Ne**, chcete-li zálohu smazat.

Rozvržení okna, jazyk, vzhled a jednotky se při příštím spuštění obnoví. Původní uspořádání vrátíte tlačítkem **Výchozí
rozložení** na kartě **Zobrazení**.

## Kde jsou uložena nastavení a data

| Co | Kde |
|---|---|
| Jazyk, rozvržení okna, řádky listu, vzhled, jednotky, seznam nedávných projektů | registr Windows, `HKEY_CURRENT_USER\Software\COYPU\COYPU` (nastavení Qt aplikace) |
| Vaše klávesové zkratky a psané příkazy | `config\shortcuts.json` ve složce `COYPU.exe`, vytvoří se při prvním kliknutí na **Uložit zkratky** v okně **Klávesové zkratky** |
| Vaše vlastní soubory vozidel | `vehicles\` ve složce `COYPU.exe`; každý soubor `.csv` v této složce se při příštím spuštění objeví v katalogu vozidel |
| Export předvoleb (navržené umístění) | `config\presets.json` ve složce `COYPU.exe` |
| Záloha uloženého projektu | `<název projektu>.coypu.bak` vedle souboru projektu |
| Záloha projektu, který nebyl nikdy uložen | `config\untitled.coypu.bak` ve složce `COYPU.exe` |
| Klíč mapových podkladů CARTO | Správce pověření Windows, položka služby `COYPU` (nikdy v projektových souborech) |
| Vaše projekty, reporty a exporty | tam, kam je uložíte |

Záloha se zapisuje každých pět minut, dokud má projekt neuložené změny. Při řádném ukončení COYPU se smaže.

## Verze

Číslo verze najdete v aplikaci (karta **Projekt** › **Nápověda** › **O aplikaci…**) a ve vlastnostech souboru
`COYPU.exe` (pravé tlačítko myši › **Vlastnosti** › **Podrobnosti**).
COYPU ho také zapisuje do každého uloženého projektu `.coypu` a do hlavičky exportovaných souborů LandXML.

## Aktualizace

1. Ukončete COYPU.
2. Stáhněte nový `COYPU.exe` z nejnovějšího vydání.
3. Nahraďte starý `COYPU.exe` novým ve stejné složce.

Vaše nastavení v registru a složky `config\` a `vehicles\` vedle spustitelného souboru zůstanou zachovány.
Projekt zapsaný v novějším formátu, než jaký vaše COYPU zná, se odmítne otevřít; starší verzi proto
používejte jen pro projekty, které sama uložila.

## Odinstalace

1. Smažte `COYPU.exe` a případně složky `config\` a `vehicles\` vedle něj.
2. Volitelně: smažte klíč registru `HKEY_CURRENT_USER\Software\COYPU\COYPU`.
3. Volitelně: pokud jste uložili klíč CARTO, odstraňte položku `COYPU` ve Správci pověření Windows, nebo před
   smazáním programu vymažte pole **Klíč CARTO** v okně **Nastavení mapy**.

---

[Obsah](index.md) · Další: [Rychlý start](02-quick-start.md)

# 6 Vozidla, zastávky a jízdní řádové rezervy

[Obsah](index.md) · Předchozí: [Optimalizace osy](05-optimisation.md) · Další: [Simulace jízdy, grafy a jízdní doby](07-simulation.md)

Než lze jízdu simulovat, potřebuje COYPU vlaky (až pět vozidel) a zastávky. Obojí se nastavuje na kartě
**Simulace** ve skupině **Konfigurace** a obojí se ukládá do projektu.

| Tlačítko | Dialog | Zkratka |
|---|---|---|
| **Vozidla** | **Nastavení parametrů vozidla** | – |
| **Katalog** | **Katalog vozidel** | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| **Zastávky** | **Nastavení zastávek** | – |
| **Jízdní řádové rezervy** | **Jízdní řádové rezervy** | – |
| **m/s m** / **km/h km** | přepíná jednotky rychlostí a vzdáleností v grafech, statistice a reportech mezi m/s a m (výchozí) a km/h a km; tlačítko ukazuje aktivní jednotky | – |

**Vozidla**, **Zastávky** a **Jízdní řádové rezervy** jsou také na kartě **Nastavení** ve skupině
**Konfigurace**.

## Nastavení vozidel

1. Klikněte na **Vozidla** (nebo na krok **4. Vozidla** v panelu **Postup práce**). Otevře se dialog
   **Nastavení parametrů vozidla**.
2. Nastavte **Počet vozidel:** (1 až 5). Každé vozidlo má vlastní kartu **Vozidlo 1**, **Vozidlo 2**, … Nová karta
   začíná jako kopie poslední karty.
3. Na každé kartě zvolte vozidlo v seznamu **Katalog:**, nebo ponechte **-- Ruční zadání --** a hodnoty zadejte.
4. Klikněte na **OK**. Krok **4. Vozidla** v panelu **Postup práce** zezelená.

![Dialog Nastavení parametrů vozidla se třemi vozidly po načtení základní trojice](../img/06-vehicle-settings.png)

**Načíst základní trojici** nastaví přesně tři vozidla z katalogu: **DMU BR 650 (CD 840)**, **Generic BEMU**
a **Expres (230 km/h)**. Protože přepíše vozidla 1 až 3 a odstraní všechna další, nejprve si vyžádá potvrzení.
Název, který v katalogu chybí, se ohlásí a příslušné vozidlo zůstane beze změny.

**Procházet katalog...** otevře **Katalog vozidel** (viz níže) a zvolené vozidlo přiřadí otevřené kartě.

### Pole karty vozidla

| Pole | Význam |
|---|---|
| **Katalog:** | Vozidlo z katalogu, nebo **-- Ruční zadání --**. Volba vozidla z katalogu vyplní všechna pole. |
| **Název vozidla:** | Název použitý v grafech, statistice, reportech a matici scénářů. |
| **Maximální rychlost vlaku [km/h]** | Nejvyšší rychlost vozidla. |
| **Hmotnost [t]** | Hmotnost vlaku. |
| **Délka [m]** | Délka vlaku. Rychlostní omezení platí, dokud jím neprojede celý vlak. |
| **Brzdné zpomalení [m/s2]:** | Konstantní zpomalení zjednodušeného modelu brzdění, včetně odporů. |
| **Počáteční rychlost [km/h]**, **Koncová rychlost [km/h]** | Rychlost na začátku a na konci simulované trati (0 = rozjezd z klidu a zastavení). |
| **Max. nedostatek převýšení I [mm]:** | Nejvyšší nedostatek převýšení, pro který je vozidlo schváleno. Rozhoduje, na kterých rychlostních profilech smí vozidlo jet (viz [Rychlostní profily a schválení vozidel](07-simulation.md#rychlostní-profily-a-schválení-vozidel)). |
| **Rychlostní profil pro jízdu** | **Podle aktivního rychlostního profilu** (výchozí), **Ručně zadané rychlosti** (tabulka z **Geometrie** › **Rychlosti**) nebo **Neomezená rychlost**. |
| **Popis směru vpřed (rostoucí staničení):**, **Popis opačného směru (klesající staničení):** | Volitelné názvy obou směrů. Zůstanou-li prázdné, zní *výchozí zastávka → cílová zastávka*. |

**Importovat vozidlo z CSV** a **Exportovat vozidlo do CSV** čtou a zapisují jedno vozidlo ve formátu CSV
vozidla (viz [Formáty souborů](10-file-formats.md#vozidlo-csv)).

Sbalitelná část **Křivka tažné síly F(v)** vykresluje tažnou sílu vozidla v závislosti na rychlosti.
**Pokročilé (koeficienty)** ukazuje tabulky, ze kterých křivka vychází:

- **Jízdní odpor vozidla** – součinitele **Koeficient A**, **Koeficient B** a **Koeficient C** měrného jízdního
  odporu o = A + B·v + C·v² [N/kN], v v km/h,
- **Trakční parametry vozidla** – rychlostní pásma (**V_od [km/h]**, **V_do [km/h]**) se součiniteli tažné síly
  F = b0 + b1·v + b2·v² [kN],
- **Parametry vozidla** – **Součinitel rotující hmoty**, **Hmotnost vozidla** [t] a **Délka vlaku [m]**.

### Katalog vozidel

Katalog obsahuje všechny soubory CSV vozidel ve složce `vehicles`. Vydaná verze obsahuje čtyři vozidla:

| Vozidlo | Max. rychlost | Hmotnost | Délka | Max. nedostatek převýšení |
|---|---|---|---|---|
| **DMU BR 650 (CD 840)** | 120 km/h | 48,5 t | 25,5 m | 130 mm |
| **DMU CD 810** | 80 km/h | 27,3 t | 14 m | 150 mm |
| **Expres (230 km/h)** | 230 km/h | 400 t | 200 m | 150 mm |
| **Generic BEMU** | 160 km/h | 113,5 t | 52,9 m | 150 mm |

Všechna čtyři mají brzdné zpomalení 0,45 m/s².

Vlastní vozidlo přidáte tak, že jeho soubor CSV umístíte do složky `vehicles` vedle `COYPU.exe` (pokud složka
neexistuje, vytvořte ji). Soubor se stejným názvem jako dodaný soubor ho nahradí. Katalog se čte při spuštění;
kliknutím na **Znovu načíst** v **Katalogu vozidel** složku přečtete znovu bez restartu.

1. Na kartě **Simulace** klikněte na **Katalog** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>), nebo v dialogu
   **Nastavení parametrů vozidla** na **Procházet katalog...**.
2. V seznamu vlevo vyberte vozidlo. Karty ukazují **Maximální rychlost vlaku [km/h]**, **Hmotnost [t]**,
   **Délka [m]**, **Brzdné zpomalení [m/s2]:** a **Maximální tažná síla [kN]** a graf ukazuje křivku tažné síly.
3. Byl-li katalog otevřen z dialogu **Nastavení parametrů vozidla**, kliknutím na **Přiřadit aktivnímu vozidlu**
   použijete vybrané vozidlo na otevřené kartě. Otevřený z pásu karet slouží katalog jen k prohlížení.

![Katalog vozidel s křivkou tažné síly vybraného vozidla](../img/06-vehicle-catalog.png)

## Zastávky a zastavovací vzory

COYPU simuluje jízdu se zastaveními. Každá zastávka má název, staničení, dobu stání, volitelně obec a její
počet obyvatel a zaškrtnutí pro každý ze tří zastavovacích vzorů:

| Vzor | Popisek | Které zastávky obsahuje |
|---|---|---|
| **Os** | **Os (osobní)** | Ve výchozím stavu všechny zastávky. |
| **Sp** | **Sp (spěšný)** | Obě koncové zastávky a každou zastávku, jejíž počet obyvatel dosahuje **Práh obyvatel pro Sp:** (ve výchozím stavu 2000), dokud je zaškrtnuto **Automaticky**. |
| **Ex** | **Ex (expres)** | Obě koncové zastávky a zastávky, které zaškrtnete sami. |

Koncové zastávky jsou zastávky s nejnižším a nejvyšším staničením. Aktivní vzor je ten, který používají
simulace, mapa a statistika. Vzor potřebuje alespoň dvě zastávky.

1. Klikněte na **Zastávky** (nebo na krok **3. Zastávky** v panelu **Postup práce**). Otevře se dialog
   **Nastavení zastávek**.
2. Kliknutím na **Načíst z CSV** načtěte soubor zastávek, nebo pro každou zastávku klikněte na **Přidat řádek**
   a vyplňte **Název zastávky**, **Staničení [km]** a **Doba stání [s]**. **Odebrat řádek** smaže vybraný řádek.
3. Volitelně vyplňte **Obec** a **Počet obyvatel**; vzor Sp se řídí počtem obyvatel.
4. Zkontrolujte zaškrtnutí ve sloupcích **Os**, **Sp** a **Ex**. Zaškrtnutí, které ve sloupci **Sp** nebo **Ex**
   změníte ručně, je ruční změna: zobrazí se kurzívou (bublinová nápověda *Ruční změna*) a automatické
   pravidlo ho ponechá.
5. Zvolte **Aktivní zastavovací vzor:**. **Zastávek ve vzoru:** ukazuje počty, například *Os 6 · Sp 2 · Ex 2*.
6. Klikněte na **OK**.

![Dialog Nastavení zastávek se šesti zastávkami načtenými ze souboru CSV](../img/06-stops-settings.png)

Další ovládací prvky:

- **Výchozí doba stání [s]** (ve výchozím stavu 30 s) je doba stání nových řádků a načtených řádků bez ní.
- **Práh obyvatel pro Sp:** a **Automaticky** – zrušením zaškrtnutí **Automaticky** budete sloupec Sp upravovat
  jen ručně.
- **Zrušit ruční změny** odstraní všechna ruční zaškrtnutí Sp a Ex a znovu použije automatická pravidla.
- **Exportovat do CSV** zapíše tabulku ve formátu CSV zastávek (viz [Formáty souborů](10-file-formats.md#zastávky-csv)).

Má-li některý vzor méně než dvě zastávky, **OK** se zeptá *Tyto vzory mají méně než 2 zastávky: … Přesto
uložit?*. **OK** bez jakékoli změny neudělá nic. Změní-li se zastávky nebo aktivní vzor a simulace už existuje,
simulace se spustí znovu.

Aktivní vzor lze přepnout také seznamem **Zastavovací vzor** na kartě **Simulace**, který ukazuje počet
zastávek každého vzoru (například *Os (osobní) (zastávky: 6)*).

Každá zastávka dostane trvalý identifikátor (`s001`, `s002`, …), který se úpravou řádku nemění. Při načtení
souboru CSV si řádky, které odpovídají existující zastávce názvem a staničením s přesností 1 m, svůj
identifikátor ponechají.

## Jízdní řádové rezervy

COYPU vykazuje dvě jízdní doby: čistou jízdní dobu ze simulace a jízdní dobu podle jízdního řádu s jízdními
řádovými rezervami. Rezervy se nastavují pro každý zastavovací vzor zvlášť.

1. Na kartě **Simulace** klikněte na **Jízdní řádové rezervy**. Otevře se dialog **Jízdní řádové rezervy**.
2. Pro každý vzor (**Os (osobní)**, **Sp (spěšný)**, **Ex (expres)**) nastavte **Rezerva [%]** (výchozí 5,00),
   **Rezerva [min/100 km]** a **Pevná rezerva [min]** (výchozí 0,00).
3. Nastavte **Krok zaokrouhlení [min]:** (výchozí 0,50) a **Zaokrouhlení:** (**Na nejbližší krok**, **Nahoru**
   nebo **Dolů**).
4. Klikněte na **OK**.

![Dialog Jízdní řádové rezervy s výchozími hodnotami](../img/06-timetable-margins.png)

Jak uvádí dialog, procento se vztahuje na jízdní dobu, ostatní rezervy na celou jízdu; výsledek se zaokrouhlí
jednou a rozdělí na úseky. Pro jízdu s jízdní dobou R [s] (bez pobytů), délkou L [km] a dobou pobytů
v mezilehlých zastávkách D [s] platí:

S = R · (1 + p/100) + 60 · (m · L/100 + F) + D

kde p je **Rezerva [%]**, m je **Rezerva [min/100 km]** a F je **Pevná rezerva [min]**. S se jednou zaokrouhlí na
krok zaokrouhlení. Každý úsek mezi dvěma zastávkami pak dostane celý počet kroků a nikdy není v jízdním řádu
kratší než jeho čistá jízdní doba. Nevejdou-li se zaokrouhlené úseky do zaokrouhlené doby jízdy, doba jízdy se
zvýší na jejich součet. Jízdní doby podle jízdního řádu se počítají z uložených čistých dob, takže změna
rezervy nevyžaduje novou simulaci.

---

[Obsah](index.md) · Předchozí: [Optimalizace osy](05-optimisation.md) · Další: [Simulace jízdy, grafy a jízdní doby](07-simulation.md)

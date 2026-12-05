# 7 Simulace jízdy, grafy a jízdní doby

[Obsah](index.md) · Předchozí: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md) · Další: [Dávkové zpracování a porovnání variant](08-batch.md)

Je-li navrženo převýšení (nebo načteny traťové rychlosti z TTP), nastavena vozidla a zadány zastávky, COYPU
nasimuluje jízdu každého vozidla a vykáže čisté a jízdní doby. Příkazy jsou na kartě **Simulace**.

![Karta Simulace pásu karet](../img/07-ribbon-simulation.png)

| Ovládací prvek | Význam |
|---|---|
| **Spustit simulaci** (<kbd>Ctrl</kbd>+<kbd>R</kbd>) | Nasimuluje každé vozidlo na každém dostupném rychlostním profilu v obou směrech. |
| **Zobrazit opačný směr** | Ukáže jízdu od nejvyššího staničení k nejnižšímu. Oba směry se simulují vždy; přepíná se jen zobrazení. |
| **Zastavovací vzor** | Aktivní zastavovací vzor s počtem zastávek každého vzoru. |
| **Matice scénářů** | Jízdní doby pro kombinace rychlostního profilu, vozidla a zastavovacího vzoru. |
| **Rychlostní profil** | Aktivní rychlostní profil celé aplikace. |
| **Vozidla**, **Katalog**, **Zastávky**, **Jízdní řádové rezervy**, jednotky | Viz [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md). |
| **Report vozidla** / **Export reportu vozidla** | Report jízdy jednoho vozidla; vozidlo zvolte v rozbalovací nabídce. |

## Jak se jízda simuluje

Pohyb vlaku se integruje po 1 m podél osy:

- dopředný průchod zrychluje vlak jeho tažnou silou zmenšenou o jízdní odpor vozidla, odpor ze sklonu a odpor
  z oblouku, a nikdy nepřekročí rychlostní omezení,
- zpětný průchod brzdí před každým snížením rychlosti a před každou zastávkou konstantním brzdným zpomalením
  vozidla,
- výsledkem je v každém bodě nižší z obou rychlostí,
- rychlostní omezení v každém bodě je nejnižší omezení v délce jednoho vlaku, takže celý vlak musí opustit
  omezení dříve, než začne zrychlovat,
- vlak stojí v každé zastávce aktivního vzoru po dobu stání.

Rychlostním omezením vozidla je aktivní rychlostní profil, pokud vozidlo nemá v dialogu **Nastavení parametrů
vozidla** pole **Rychlostní profil pro jízdu** nastaveno na **Ručně zadané rychlosti** nebo **Neomezená
rychlost**. Maximální rychlost vozidla platí vždy.

## Spuštění simulace

1. Ověřte, že existuje rychlostní profil: navrhněte převýšení (**Geometrie** › **Návrh**) nebo načtěte soubor
   XML TTP.
2. Nastavte vozidla a zastávky (viz [kapitola 6](06-vehicles-and-stops.md)).
3. Na kartě **Simulace** zvolte **Zastavovací vzor** a **Rychlostní profil**.
4. Klikněte na **Spustit simulaci** (<kbd>Ctrl</kbd>+<kbd>R</kbd>, nebo krok **7. Spustit simulaci** v panelu
   **Postup práce**). Ve stavovém řádku se objeví ukazatel průběhu (*Simulace průchodu 3 z 8*).
5. Po dokončení stavový řádek ukáže *Simulace dokončena* s vyhodnocenými profily, například *(100, 130, 150)*.
   Tlačítko teď může ukazovat svůj úplný název *Vypočítat rychlost vlaku*; jde o tentýž příkaz.

COYPU simuluje každý rychlostní profil, který má data a pro který je schváleno alespoň jedno vozidlo, vždy
v obou směrech, a uchová všechny výsledky. Přepnete-li potom **Rychlostní profil** nebo **Zobrazit opačný směr**,
uložené výsledky se zobrazí ihned bez nového výpočtu. Po znovuotevření projektu se při prvním přepnutí na směr,
který není uložen, simulace jednou spustí.

![Výsledek simulace: rychlostní průběh tří vozidel, Statistika trati a mapa obarvená podle dovolené rychlosti](../img/02-quick-start-result.png)

### Rychlostní profily a schválení vozidel

Vozidlo smí jet na rychlostním profilu jen tehdy, je-li jeho **Max. nedostatek převýšení I [mm]:** alespoň
roven nedostatku převýšení tohoto profilu (V100: 100 mm, V130: 130 mm, V150: 150 mm, VK: 240 mm). **Traťová
rychlost z TTP** je otevřena každému vozidlu, stejně jako vozidlo s ručně zadanými nebo neomezenými rychlostmi.

- Ve všech seznamech **Rychlostní profil** je profil, který ještě nemá data nebo pro který není schváleno žádné
  vozidlo, zašedlý. Jeho bublinová nápověda uvádí důvod, například *Profil V150 není dostupný: aktivní vozidlo
  je schváleno do I = 130 mm*.
- Není-li jedno vozidlo schváleno pro aktivní profil, hlášení ho uvede: *Vozidlo 1: Vozidlo není schváleno pro
  aktivní rychlostní profil*. Ostatní vozidla se zobrazí normálně. Chcete-li vidět jízdu tohoto vozidla, zvolte
  nižší profil.
- Nelze-li simulovat žádný profil, hlášení *Není dostupný žádný rychlostní profil k simulaci* uvede důvod pro
  každý profil.

Další hlášení po simulaci: *Zvolený návrhový profil nedovoluje na části trati žádnou rychlost, jízdu proto nelze
simulovat. Zkontrolujte výpočet převýšení na prvcích omezených na 0 km/h.* a *Délka vlaku je větší než celková
délka úseku!*. Viz [Řešení problémů](11-troubleshooting.md).

## Grafy

### GPK a rychlostní profil

Dolní graf panelu **GPK a rychlostní profil** ukazuje dovolené rychlosti a po simulaci rychlost každého vozidla
(**Rychlost V1**, **Rychlost V2**, …) podle staničení. Zastávky jsou vyznačeny svislými čarami s názvy.

![Panel GPK a rychlostní profil po simulaci](../img/07-speed-profile.png)

### Grafy - kinematika

Panel **Grafy - kinematika** má čtyři grafy, každý s rychlostním omezením a výsledkem každého vozidla:

1. **Traťová rychlost - dráhový tachogram** – rychlost v závislosti na dráze,
2. **Traťová rychlost - časový tachogram** – rychlost v závislosti na čase,
3. **Vzdálenost - časový profil** – dráha v závislosti na čase, se zastávkami jako vodorovnými čarami,
4. **Průběh sil** – tažná síla, brzdná síla a odpor v závislosti na dráze.

![Panel Grafy - kinematika se čtyřmi grafy tří vozidel](../img/07-kinematics.png)

### Práce s grafy

- Najeďte myší nad graf: kurzor ukáže staničení ve všech grafech i v mapě a stavový řádek ukáže **Staničení:**.
- Křivky zapínáte a vypínáte na kartě **Datové řady**: skupiny **Převýšení**, **Rychlosti** a **Grafy - Jízdní
  doby** (**v-s**, **v-t**, **s-t**, **Síly**).
- Pravým tlačítkem myši otevřete místní nabídku grafu: **Rozbalit do velkého okna**, **Režim ovládání**
  (**Obdélníkové přiblížení**, **Posun myší**, **Zámek os**), **Svislé přiblížení**, **Obnovit pohled / přizpůsobit Y**,
  **Přepnout mřížku**, **Přepnout značky stanic**, **Zvýraznit řadu** a export grafu (obrázek nebo data CSV).
- Uvolněné okno má vlastní panel nástrojů s tlačítky **Přiblížit**, **Oddálit**, **Posun myší**, **Obnovit
  pohled** a **Export ve vysokém rozlišení**.

![Karta Datové řady pásu karet](../img/07-ribbon-data-series.png)

## Statistika trati

Panel **Statistika trati** shrnuje jízdu jednoho vozidla na aktivním rychlostním profilu.

1. V pravé oblasti panelů klikněte na záložku **Statistika trati** (nebo **Zobrazení** › **Panely** ›
   **Statistika**).
2. Zvolte **Rychlostní profil** a **Vozidlo**.
3. Přečtěte si karty:
   - **Celková délka** osy,
   - **Max. návrhová rychlost** rychlostního profilu a kde nastává,
   - **Max. dosažená rychlost** vozidla a kde nastává,
   - **Celkový čas jízdy** po celé ose,
   - **Počátek → Cíl** – čistá doba od první do poslední zastávky aktivního vzoru, včetně dob stání
     v mezilehlých zastávkách,
   - **Jízdní řád O→D** – tatáž jízda s jízdními řádovými rezervami a zaokrouhlením aktivního vzoru.
4. Rozbalením **Návrhové úseky**, **Dosažené úseky** a **Mezistaniční časy** zobrazíte tabulky po úsecích.

![Panel Statistika trati](../img/07-track-statistics.png)

## Matice scénářů

Matice scénářů vypočte čisté teoretické jízdní doby mnoha kombinací najednou: rychlostní profily × vozidla ×
zastavovací vzory × oba směry. Uchovává jen jízdní doby, nikoli celou jízdu.

1. Na kartě **Simulace** klikněte na **Matice scénářů**. Otevře se dialog **Matice scénářů**.
2. Zaškrtněte **Rychlostní profily (stupně GPK)**, **Vozidla** a **Zastavovací vzory**, které se mají zahrnout.
   Profil bez dat nebo bez schváleného vozidla zaškrtnout nelze. Dialog ukazuje počet průchodů výpočetním
   jádrem, například *18 průchodů výpočetním jádrem, oba směry včetně*.
3. Klikněte na **OK**. Průběh se ukazuje ve stavovém řádku; **Zrušit matici** výpočet zastaví po aktuálním
   průchodu.

![Dialog Matice scénářů](../img/07-scenario-matrix-dialog.png)

Výsledky se zobrazí v panelu **Matice scénářů** (na záložce vedle **Statistiky trati**): jeden řádek pro každé
vozidlo a vzor, jeden sloupec pro každý rychlostní profil.

- **Hodnoty:** přepíná mezi časy **Čisté (teoretické)** a **Jízdní řád** (s jízdními řádovými rezervami).
  **Rezervy...** otevře dialog **Jízdní řádové rezervy**; hodnoty podle jízdního řádu se aktualizují bez nového
  výpočtu.
- **Směr:** volí směr, označený popisy směrů vozidla.
- Kliknutím na buňku zobrazíte pod tabulkou její úseky: **Úsek**, **Délka [km]**, **Čistá [mm:ss]**, **Dle JŘ
  [mm:ss]**, **Pobyt [s]**, **Pobyt dle JŘ [s]** a **Max. rychlost [km/h]**, s řádkem **Celkem**.
- Buňka, kterou nebylo možné vypočítat, uvádí důvod: *není homologováno*, *žádná dovolená rychlost*, *chybí
  data trati*, *méně než 2 zastávky* nebo *vlak je delší než trať*.
- **Exportovat matici scénářů do CSV** zapíše každý scénář s jeho úseky a hodnotami podle jízdního řádu do
  jednoho souboru CSV (viz [Formáty souborů](10-file-formats.md#matice-scénářů-csv)).

![Panel Matice scénářů s úseky vybrané buňky](../img/07-scenario-matrix.png)

Matice se ukládá do projektu. Když se změní zastávky, vozidla, rychlostní profily nebo osa, panel ukáže *Tyto
výsledky jsou zastaralé…* a nabídne **Spustit znovu**, které otevře dialog s posledním výběrem. Do té doby
zůstanou viditelná stará čísla. Poznámka pod tabulkou úseků vysvětluje, kdy musela být jízda podle jízdního
řádu prodloužena nad zaokrouhlenou dobu, aby žádný úsek nebyl kratší než jeho čistá jízdní doba.

Matici nelze spustit, dokud běží simulace nebo dávka (*Počkejte na dokončení probíhajícího výpočtu*).

## Report vozidla

1. Na kartě **Simulace** klikněte na **Report vozidla** a v nabídce zvolte vozidlo. Hlavní pohled ukáže stránku
   **Report**.
2. Přečtěte si souhrn jízdy (celková jízdní doba, průměrná rychlost, maximální rychlost), souhrn energie
   (**Trakce [kWh]**, **Brzda [kWh]**), časy příjezdu, odjezdu a stání v každé zastávce a tabulku jízdy po 10 m:
   staničení, čas, rychlost, zrychlení, tažnou sílu, brzdnou sílu a odpor.
3. Chcete-li report uložit, klikněte na **Export reportu vozidla**, zvolte vozidlo a typ souboru: text, PDF,
   Markdown, LaTeX nebo CSV. CSV obsahuje jen tabulku jízdy, a to s každým vypočteným bodem místo každého
   desátého.

![Report vozidla na stránce Report](../img/07-vehicle-report.png)

---

[Obsah](index.md) · Předchozí: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md) · Další: [Dávkové zpracování a porovnání variant](08-batch.md)

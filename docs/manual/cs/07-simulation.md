# 7 Simulace jízdy, grafy a jízdní doby

[Obsah](index.md) · Předchozí: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md) · Další: [Dávkové zpracování a porovnání variant](08-batch.md)

Je-li navrženo převýšení (nebo načteny traťové rychlosti z TTP), nastavena vozidla a zadány zastávky, COYPU
nasimuluje jízdu každého vozidla a vykáže čisté a jízdní doby. Příkazy jsou na kartě **Simulace**.

![Karta Simulace pásu karet](../img/07-ribbon-simulation.png)

| Ovládací prvek | Význam |
|---|---|
| **Spočítat jízdu** (<kbd>Ctrl</kbd>+<kbd>R</kbd>) | Spočítá každé vozidlo na každém dostupném rychlostním profilu v obou směrech. |
| **Zastavovací vzor** | Aktivní zastavovací vzor s počtem zastávek každého vzoru. |
| **Rychlostní profil** | Aktivní rychlostní profil celé aplikace. |
| **Opačný směr** | Ukáže jízdu proti směru staničení. Oba směry se počítají vždy; přepíná se jen zobrazení. |
| **Vozidla…**, **Katalog…**, **Zastávky…**, **Rezervy…** | Viz [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md). |
| **Scénáře…** | Jízdní doby pro kombinace rychlostního profilu, vozidla a zastavovacího vzoru. |
| **Report** / **Export** | Report jízdy jednoho vozidla; vozidlo zvolte v nabídce. |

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

Rychlostním omezením vozidla je aktivní rychlostní profil, pokud vozidlo nemá v okně **Vozidla** pole **Dovolené rychlosti pro jízdu** nastaveno na **Ručně zadané rychlosti** nebo **Bez omezení**. Maximální rychlost vozidla platí vždy.

## Výpočet jízdy

1. Ověřte, že existuje rychlostní profil: navrhněte převýšení (**Geometrie** › **Navrhnout převýšení**) nebo načtěte soubor
   XML TTP.
2. Nastavte vozidla a zastávky (viz [kapitola 6](06-vehicles-and-stops.md)).
3. Na kartě **Simulace** zvolte **Zastavovací vzor** a **Rychlostní profil**.
4. Klikněte na **Spočítat jízdu** (<kbd>Ctrl</kbd>+<kbd>R</kbd>) nebo na krok **Jízda** vlevo. Stavový řádek ukazuje
   průběh (*Počítá se jízda 3 z 8*). **Zastavit** výpočet ukončí.
5. Po dokončení stavový řádek ukáže *Jízda spočítána* s rychlostními profily, například *(100, 130, 150)*.

![Stavový řádek během výpočtu s průběhem a tlačítkem Zastavit](../img/07-running.png)

COYPU simuluje každý rychlostní profil, který má data a pro který je schváleno alespoň jedno vozidlo, vždy
v obou směrech, a uchová všechny výsledky. Přepnete-li potom **Rychlostní profil** nebo **Opačný směr**,
uložené výsledky se zobrazí ihned bez nového výpočtu. Po znovuotevření projektu se při prvním přepnutí na směr,
který není uložen, jízda jednou spočítá.

Změní-li se zastávky nebo zastavovací vzor, jízda se spočítá znovu sama. Po jiných změnách zůstane stará jízda v listu
šedě a panel **Jízda** nabídne **Spočítat znovu**.

![Výsledek výpočtu: rychlost tří vozidel a dovolená rychlost V130 v listu trati](../img/02-quick-start-result.png)

### Rychlostní profily a schválení vozidel

Vozidlo smí jet na rychlostním profilu jen tehdy, je-li jeho **Největší nedostatek převýšení I [mm]** alespoň
roven nedostatku převýšení tohoto profilu (V100: 100 mm, V130: 130 mm, V150: 150 mm, VK: 240 mm). **Traťová
rychlost z TTP** je otevřena každému vozidlu, stejně jako vozidlo s ručně zadanými nebo neomezenými rychlostmi.

- Ve všech seznamech **Rychlostní profil** je profil, který ještě nemá data nebo pro který není schváleno žádné
  vozidlo, zašedlý. Jeho bublinová nápověda uvádí důvod, například *V150 nelze použít: vozidlo je schváleno do
  I = 130 mm*.
- Není-li jedno vozidlo schváleno pro aktivní profil, panel **Jízda** uvádí *Vozidlo není pro zvolené
  rychlosti schváleno*. Ostatní vozidla se zobrazí normálně. Chcete-li vidět jízdu tohoto vozidla, zvolte
  nižší profil.
- Nelze-li použít žádný profil, hlášení *Chybí dovolené rychlosti pro výpočet jízdy* uvede důvod pro
  každý profil.

Další hlášení po výpočtu: *Na části trati vychází dovolená rychlost 0 km/h, jízdu proto nelze spočítat. Zkontrolujte
převýšení na těchto prvcích.* a *Vlak je delší než celý úsek.* Viz [Řešení problémů](11-troubleshooting.md).

## Průběhy jízdy

### Rychlost v listu trati

Řádek **Rychlost** ukazuje dovolenou rychlost a rychlost každého vozidla (v<sub>1</sub>, v<sub>2</sub>, …) podle
staničení. Jeho záhlaví uvádí rychlosti a čas od rozjezdu v místě kurzoru. Zastávky jsou vyznačeny svislými čarami přes
všechny řádky. Řádek **Trakční síla** ukazuje tažnou sílu, brzdnou sílu a odpor; zapnete ho v seznamu vlevo.

### Panel Průběhy jízdy

**Zobrazení** › **Panely** › **Průběhy jízdy** otevře panel se čtyřmi grafy, každý s výsledky všech vozidel:

1. **Rychlost podle dráhy** – s dovolenou rychlostí,
2. **Rychlost podle času** – s dovolenou rychlostí,
3. **Dráha podle času** – se zastávkami jako vodorovnými čarami,
4. **Síly podle dráhy** – tažná síla, brzdná síla a odpor.

![Panel Průběhy jízdy se čtyřmi grafy tří vozidel](../img/07-kinematics.png)

### Práce s grafy

- Najeďte myší nad graf: kurzor ukáže staničení ve všech grafech i v mapě a stavový řádek ukáže **Staničení**.
- Datové řady zapínáte a vypínáte tlačítkem **…** vedle řádku vlevo.
- Pravým tlačítkem myši otevřete nabídku grafu: **Otevřít ve velkém okně**, **Ovládání grafu** (**Přiblížit výřezem**,
  **Posouvat myší**, **Uzamknout osy**), **Svislé přiblížení**, **Zobrazit celý graf**, **Zobrazit mřížku**, **Zobrazit
  zastávky**, **Zvýraznit řadu** a export grafu (obrázek nebo data CSV).
- Velké okno má vlastní panel nástrojů s tlačítky **Přiblížit**, **Oddálit**, **Posouvat myší**, **Zobrazit celý graf**
  a **Exportovat obrázek…**.

![Nabídka datových řad jednoho řádku](../img/04-row-menu.png)

## Statistika trati

Panel **Statistika trati** shrnuje jízdu jednoho vozidla na aktivním rychlostním profilu.

1. V panelu **Jízda** klikněte na **Podrobná statistika** (nebo **Zobrazení** › **Panely** › **Statistika trati**).
2. Zvolte **Rychlostní profil** a **Vozidlo**.
3. Přečtěte si karty:
   - **Délka trati**,
   - **Největší dovolená rychlost** rychlostního profilu a kde nastává,
   - **Největší rychlost jízdy** vozidla a kde nastává,
   - **Jízdní doba celé trasy** po celé ose,
   - **Jízdní doba mezi krajními zastávkami** – čistá doba od první do poslední zastávky aktivního vzoru, včetně dob stání
     v mezilehlých zastávkách,
   - **Jízdní doba podle jízdního řádu** – tatáž jízda s jízdními řádovými rezervami a zaokrouhlením aktivního vzoru.
4. Rozbalením **Dovolené rychlosti v úsecích**, **Rychlosti jízdy v úsecích** a **Jízdní doby mezi zastávkami** zobrazíte tabulky po úsecích.

![Panel Statistika trati](../img/07-track-statistics.png)

## Matice scénářů

Matice scénářů vypočte čisté teoretické jízdní doby mnoha kombinací najednou: rychlostní profily × vozidla ×
zastavovací vzory × oba směry. Uchovává jen jízdní doby, nikoli celou jízdu.

1. Na kartě **Simulace** klikněte na **Scénáře…**. Otevře se okno **Matice scénářů**.
2. Zaškrtněte **Dovolené rychlosti**, **Vozidla** a **Zastavovací vzory**, které se mají zahrnout.
   Profil bez dat nebo bez schváleného vozidla zaškrtnout nelze. Okno ukazuje počet jízd, například *Počet jízd
   k výpočtu: 18 (oba směry)*.
3. Klikněte na **Spočítat scénáře**. Průběh se ukazuje ve stavovém řádku; **Zastavit** výpočet ukončí po aktuální
   jízdě.

![Okno Matice scénářů](../img/07-scenario-matrix-dialog.png)

Výsledky se zobrazí v panelu **Matice scénářů** (také **Zobrazení** › **Panely** › **Matice scénářů**): jeden řádek pro každé
vozidlo a vzor, jeden sloupec pro každý rychlostní profil.

- **Jízdní doby** přepíná mezi časy **Bez rezerv** a **Podle jízdního řádu** (s jízdními řádovými rezervami).
  **Rezervy…** otevřou okno **Rezervy jízdního řádu**; hodnoty podle jízdního řádu se aktualizují bez nového
  výpočtu.
- **Směr** volí směr, označený popisy směrů vozidla.
- Kliknutím na buňku zobrazíte pod tabulkou její úseky: **Úsek**, **Délka [km]**, **Bez rezerv**, **Podle jízdního řádu**, **Pobyt [s]**, **Pobyt podle j. ř. [s]** a **Největší rychlost [km/h]**, s řádkem **Celkem**.
- Buňka, kterou nebylo možné vypočítat, uvádí důvod: *vozidlo není schváleno*, *dovolená rychlost 0 km/h*, *chybí
  data trati*, *méně než 2 zastávky* nebo *vlak je delší než trať*.
- **Exportovat CSV…** zapíše každý scénář s jeho úseky a hodnotami podle jízdního řádu do
  jednoho souboru CSV (viz [Formáty souborů](10-file-formats.md#matice-scénářů-csv)).

![Panel Matice scénářů s úseky vybrané buňky](../img/07-scenario-matrix.png)

Matice se ukládá do projektu. Když se změní zastávky, vozidla, rychlostní profily nebo osa, panel ukáže *Neaktuální:
od výpočtu se změnily zastávky, vozidla, dovolené rychlosti nebo osa.* a nabídne **Spočítat znovu…**, které otevře okno
s posledním výběrem. Do té doby zůstanou stará čísla viditelná šedě a nelze je exportovat. Poznámka pod tabulkou úseků vysvětluje, kdy musela být jízda podle jízdního
řádu prodloužena nad zaokrouhlenou dobu, aby žádný úsek nebyl kratší než jeho čistá jízdní doba.

Scénáře nelze spustit, dokud běží jiný výpočet (*Počkejte, až skončí probíhající výpočet*).

## Report jízdy

1. Na kartě **Simulace** klikněte na **Report** a v nabídce zvolte vozidlo. Uprostřed okna se otevře stránka **Report**.
2. Přečtěte si souhrn jízdy (celková jízdní doba, průměrná rychlost, maximální rychlost), souhrn energie
   (**Trakce [kWh]**, **Brzda [kWh]**), časy příjezdu, odjezdu a stání v každé zastávce a tabulku jízdy po 10 m:
   staničení, čas, rychlost, zrychlení, tažnou sílu, brzdnou sílu a odpor.
3. Chcete-li report uložit, klikněte na **Export**, zvolte vozidlo a typ souboru: text, PDF,
   Markdown, LaTeX nebo CSV. CSV obsahuje jen tabulku jízdy, a to s každým vypočteným bodem místo každého
   desátého.

![Report jízdy vozidla na stránce Report](../img/07-vehicle-report.png)

---

[Obsah](index.md) · Předchozí: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md) · Další: [Dávkové zpracování a porovnání variant](08-batch.md)

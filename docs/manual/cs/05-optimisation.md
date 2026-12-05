# 5 Optimalizace osy

[Obsah](index.md) · Předchozí: [Návrh převýšení a rychlostní profily](04-cant-design.md) · Další: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md)

Optimalizace osy je volitelný krok mezi načtením osy a návrhem převýšení. Zvětšuje poloměry směrových oblouků
a prodlužuje přechodnice, ale jen tak daleko, aby nová osa koleje zůstala uvnitř meze příčného posunu kolem
importované osy. Stávající trať pak může nést vyšší rychlost bez nové trasy.

Optimalizace mění jen směrové řešení. Převýšení a rychlosti sama nepřepočítává: po každé optimalizaci znovu
navrhněte převýšení (karta **Geometrie** › **Návrh**).

## Místo v postupu práce

1. Načtěte osu (a máte-li je, i traťové rychlosti z XML TTP).
2. Optimalizujte osu (volitelně) – tato kapitola.
3. Navrhněte převýšení na ose, která je nyní aktivní, a spusťte simulaci.

Aktivní je vždy jen jedna osa. Importovaná osa zůstává uchována: každá optimalizace začíná znovu od importované
osy, takže dvě spuštění se nikdy nesčítají a k importované ose se můžete kdykoli vrátit.

## Spuštění optimalizace

1. Na kartě **Geometrie** klikněte ve skupině **Optimalizace** na **Optimalizovat**
   (<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd>, nebo krok **5. Optimalizace osy (volitelné)** v panelu
   **Postup práce**). Otevře se dialog **Optimalizace geometrie koleje**.

   ![Dialog Optimalizace geometrie koleje s výchozími hodnotami](../img/05-optimization-dialog.png)

2. Nastavte mez posunu a omezení délek:

   | Pole | Výchozí | Dovolené hodnoty | Význam |
   |---|---|---|---|
   | **Maximální příčný posun d_max [m]:** | 0,5 | 0,05 až 1,50 | Žádný bod nové osy nesmí být od importované osy dál než tato hodnota. |
   | **Minimální délka prvku L_min [m]:** | 25,0 | větší než 0 | Nejkratší kruhový oblouk a nejkratší zbývající přímá. |
   | **Maximální délka přechodnice L_k,max [m]:** | 250,0 | ne menší než L_min | Horní mez optimalizované přechodnice. Přechodnice, která je delší už při importu, se nezkracuje. |
   | **Omezit maximální poloměr oblouku** | vypnuto, 10000 m | 100 až 99000 m | Volitelný strop zvětšeného poloměru. |

3. V části **Režimy optimalizace sestav** zvolte režim pro každou sestavu prvků:
   - **Přímá-Oblouk-Přímá** (kruhový oblouk bez přechodnic): **Neoptimalizovat** nebo
     **3 - Pouze zvětšení poloměru (C)**.
   - **Přímá-Přechodnice-Oblouk-Přechodnice-Přímá** (oblouk s přechodnicemi ve tvaru klotoidy):
     **Neoptimalizovat** nebo jeden z pěti režimů v tabulce níže.
4. Zvolili-li jste režim 5, nastavte **Poměr rozdělení posunu** posuvníkem nebo poli **Podíl pro poloměr C [%]:**
   a **Podíl pro přechodnice S [%]:** (výchozí 50 : 50).
5. Klikněte na **Optimalizovat**. Stavový řádek ukazuje průběh (*Probíhá optimalizace trasy... 3/16 skupin
   oblouků*).
6. Okno se zprávou oznámí výsledek, například *Optimalizace aplikována: 8 upravených prvků | Max. posun: 500.0 mm
   v km 10.180 | Průměrný posun: 143.8 mm*. Klikněte na **OK**.

   ![Hlášení o výsledku optimalizace](../img/05-optimization-outcome.png)

7. Na kartě **Geometrie** klikněte na **Návrh** a navrhněte převýšení pro novou osu.

Je-li některá hodnota mimo rozsah, hlášení uvede problém (například *d_max musí být mezi 0,05 a 1,50 m* nebo
*Vyberte režim alespoň pro jednu sestavu*) a dialog zůstane otevřený.

### Režimy optimalizace

| Režim | Poloměr | Přechodnice | Použití |
|---|---|---|---|
| **1 - Posun oblouku a prodloužení přechodnic (C+S)** | roste | rostou úměrně poloměru | zachová sklon vzestupnice importovaného návrhu |
| **2 - Pouze prodloužení přechodnic (S)** | beze změny | rostou | zvyšuje rychlost díky pozvolnější změně nedostatku převýšení |
| **3 - Pouze zvětšení poloměru (C)** | roste | beze změny | jediný režim pro sestavu Přímá-Oblouk-Přímá |
| **4 - Obrácený posun (C+S)** | klesá | rostou | tam, kde rychlost omezuje sklon vzestupnice, nikoli poloměr |
| **5 - Zvolený poměr rozdělení posunu (C / S)** | roste podle svého podílu | rostou podle svého podílu | rozdělí mez posunu mezi poloměr a přechodnice; 100 : 0 se chová jako režim 3 |

Každý režim zachovává poměr délek vstupní a výstupní přechodnice importovaného oblouku.

### Které oblouky se optimalizují

COYPU posuzuje skupiny obloukových prvků mezi dvěma přímými. Upravují se jen skupiny **Přímá-Oblouk-Přímá**
a **Přímá-Přechodnice-Oblouk-Přechodnice-Přímá**. Každá jiná skupina zůstane přesně v importované podobě
a důvod se vykáže, například:

- *Protisměrný oblouk se neoptimalizuje* – dva opačně orientované oblouky bez přímé mezi nimi,
- *Složená geometrie není podporována*, *Přechodnice není klotoida*,
- *Chybí navazující přímá*, *Přímá kratší než L_min*,
- *Žádné proveditelné zlepšení v mezích d_max*, *Sestava vypnuta*.

Nepodařilo-li se změnit žádnou skupinu, okno se zprávou uvede *Žádný prvek nebyl upraven. Omezující
podmínky:* a vypíše, kolik skupin zastavil který důvod.

Přímou mezi dvěma oblouky sdílejí oba: oblouk ji smí využít jen tak, aby z ní zůstalo alespoň L_min (nebo
tolik, kolik měla, byla-li už kratší). Protože zvětšené oblouky zkracují vrcholy, je optimalizovaná trať
o něco kratší než importovaná; všechna staničení za změnou se přepočítají od začátku osy. Zastávky, měřené
převýšení, podélný profil a rychlostníky TTP se posunou spolu se staničením, takže si zachovají svou fyzickou
polohu.

## Výsledky

Po optimalizaci:

- mapa ukazuje importovanou osu jako šedou čárkovanou čáru pod optimalizovanou osou a barevnou tepelnou čáru
  (**Příčný posun [mm]**) nad každým úsekem, kde posun přesahuje 5 mm; po najetí myší na čáru uvidíte prvek,
  starý a nový poloměr, staničení a místní posun,
- graf křivosti ponechá importovanou křivost jako tlumenou čárkovanou křivku (**Původní křivost 1/R**),
- tlačítko **Graf pos.** ve skupině **Optimalizace** přidá třetí graf, **Příčný posun [mm]**, s mezí ±d_max.
  *Posun dovnitř (ke středu oblouku, R roste)* je kladný, *Posun ven (k vrcholu VB, R klesá)* je záporný,
- dříve vypočtené převýšení, rychlosti a výsledky simulace se smažou, protože patří ke staré geometrii.
  **Skutečnost** není k dispozici, dokud je optimalizace aktivní.

![Panel GPK po optimalizaci: převýšení a křivost, dovolené rychlosti a graf příčného posunu s mezí d_max](../img/05-slew-plot.png)

### Přehled posunů

Ve skupině **Optimalizace** klikněte na **Posuny**. Okno **Přehled příčných posunů trasy** uvádí souhrnné
údaje (vyhodnocená délka, posunutá délka, největší posun, mez posunu) a jeden řádek pro každou skupinu oblouků:
staničení, sestavu, **R_pův [m]** a **R_nov [m]**, délky přechodnic před optimalizací a po ní, největší místní
posun a jeho polohu, posun na vstupní přechodnici, v oblouku a na výstupní přechodnici a stav. Jakmile je
převýšení navrženo, sloupce **v_pův [km/h]**, **v_nov [km/h]** a **dv [km/h]** ukazují změnu rychlosti
v každém oblouku.

![Okno Přehled příčných posunů trasy](../img/05-slew-report.png)

Hodnoty posunu jsou místní maxima, nikoli rovnoběžné odsazení: při pevných vrcholech se zvětšený oblouk nejvíce
posune ve svém vrcholu a v tečnových bodech vůbec.

Tabulku uložíte tlačítkem **Export CSV** nebo **Export TXT**, okno zavřete tlačítkem **Zavřít**. Okno může zůstat
otevřené, zatímco pracujete.

## Návrat k importované ose

Ve skupině **Optimalizace** klikněte na **Vymazat opt.**, nebo v dialogu **Optimalizace geometrie koleje** na
**Obnovit původní osu**. Importovaná osa se opět stane aktivní a všechny výsledky optimalizace se odstraní.
Poté znovu spusťte návrh převýšení.

---

[Obsah](index.md) · Předchozí: [Návrh převýšení a rychlostní profily](04-cant-design.md) · Další: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md)

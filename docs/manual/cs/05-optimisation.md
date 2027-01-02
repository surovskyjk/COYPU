# 5 Optimalizace osy

[Obsah](index.md) · Předchozí: [Návrh převýšení a rychlostní profily](04-cant-design.md) · Další: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md)

Optimalizace osy je volitelný krok mezi načtením osy a návrhem převýšení. Zvětšuje poloměry směrových oblouků
a prodlužuje přechodnice, ale jen tak daleko, aby nová osa koleje zůstala uvnitř meze příčného posunu kolem
importované osy. Stávající trať pak může nést vyšší rychlost bez nové trasy.

Optimalizace mění jen směrové řešení. Převýšení a rychlosti sama nepřepočítává: po každé optimalizaci znovu
navrhněte převýšení (karta **Geometrie** › **Navrhnout převýšení**).

## Místo v postupu práce

1. Načtěte osu (a máte-li je, i traťové rychlosti z XML TTP).
2. Optimalizujte osu (volitelně) – tato kapitola.
3. Navrhněte převýšení na ose, která je nyní aktivní, a spočítejte jízdu.

Aktivní je vždy jen jedna osa. Importovaná osa zůstává uchována: každá optimalizace začíná znovu od importované
osy, takže dvě spuštění se nikdy nesčítají a k importované ose se můžete kdykoli vrátit.

## Spuštění optimalizace

1. Na kartě **Geometrie** klikněte na **Optimalizovat osu…** (<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd>, nebo krok
   **Návrh převýšení** › **Optimalizace osy**). Otevře se okno **Optimalizace osy**.

   ![Okno Optimalizace osy s výchozími hodnotami](../img/05-optimization-dialog.png)

2. Nastavte mez posunu a omezení délek:

   | Pole | Výchozí | Dovolené hodnoty | Význam |
   |---|---|---|---|
   | **Největší příčný posun d max [m]** | 0,5 | 0,05 až 1,50 | Žádný bod nové osy nesmí být od importované osy dál než tato hodnota. |
   | **Nejmenší délka prvku L min [m]** | 25,0 | větší než 0 | Nejkratší kruhový oblouk a nejkratší zbývající přímá. |
   | **Největší délka přechodnice Lk max [m]** | 250,0 | ne menší než L_min | Horní mez optimalizované přechodnice. Přechodnice, která je delší už při importu, se nezkracuje. |
   | **Omezit poloměr oblouku** | vypnuto, 10000 m | 100 až 99000 m | Volitelný strop zvětšeného poloměru. |

3. V části **Co se má v sestavách prvků změnit** zvolte, co se smí v každé sestavě změnit:
   - **Přímá – oblouk – přímá** (kruhový oblouk bez přechodnic): **Neměnit** nebo
     **3 – Pouze zvětšit poloměr**.
   - **Přímá – přechodnice – oblouk – přechodnice – přímá** (oblouk s přechodnicemi ve tvaru klotoidy):
     **Neměnit** nebo jeden z pěti režimů v tabulce níže.
4. Zvolili-li jste režim 5, nastavte **Rozdělení posunu** posuvníkem nebo poli **Pro poloměr oblouku [%]**
   a **Pro přechodnice [%]** (výchozí 50 : 50).
5. Klikněte na **Optimalizovat**. Stavový řádek ukazuje průběh (*Optimalizuje se osa… 3 z 16 oblouků*). **Zastavit**
   ukončí výpočet po právě počítaném oblouku a trať zůstane tak, jak byla načtena.
6. Stavový řádek oznámí výsledek: počet změněných prvků, největší posun s jeho polohou a průměrný posun.
7. Na kartě **Geometrie** klikněte na **Navrhnout převýšení** a navrhněte převýšení pro novou osu.

Je-li některá hodnota mimo rozsah, okno ji označí, uvede, co je dovoleno (například *Vyberte změnu alespoň u jedné
sestavy*), a zůstane otevřené.

### Režimy optimalizace

| Režim | Poloměr | Přechodnice | Použití |
|---|---|---|---|
| **1 – Posunout oblouk a prodloužit přechodnice** | roste | rostou úměrně poloměru | zachová sklon vzestupnice importovaného návrhu |
| **2 – Pouze prodloužit přechodnice** | beze změny | rostou | zvyšuje rychlost díky pozvolnější změně nedostatku převýšení |
| **3 – Pouze zvětšit poloměr** | roste | beze změny | jediný režim pro sestavu Přímá-Oblouk-Přímá |
| **4 – Obrácený posun** | klesá | rostou | tam, kde rychlost omezuje sklon vzestupnice, nikoli poloměr |
| **5 – Rozdělit posun v zadaném poměru** | roste podle svého podílu | rostou podle svého podílu | rozdělí mez posunu mezi poloměr a přechodnice; 100 : 0 se chová jako režim 3 |

Každý režim zachovává poměr délek vstupní a výstupní přechodnice importovaného oblouku.

### Které oblouky se optimalizují

COYPU posuzuje skupiny obloukových prvků mezi dvěma přímými. Upravují se jen skupiny **Přímá – oblouk – přímá**
a **Přímá – přechodnice – oblouk – přechodnice – přímá**. Každá jiná skupina zůstane přesně v importované podobě
a důvod se vykáže, například:

- *Protisměrné oblouky se neoptimalizují* – dva opačně orientované oblouky bez přímé mezi nimi,
- *Složený oblouk nelze optimalizovat*, *Přechodnice není klotoida*,
- *Chybí navazující přímá*, *Přímá je kratší než L min*,
- *V mezích d max není možné zlepšení*, *Sestava nebyla vybrána*.

Nepodařilo-li se změnit žádnou skupinu, hlášení uvede *Žádný prvek nebyl upraven. Důvody:* a
vypíše, kolik skupin zastavil který důvod.

Přímou mezi dvěma oblouky sdílejí oba: oblouk ji smí využít jen tak, aby z ní zůstalo alespoň L_min (nebo
tolik, kolik měla, byla-li už kratší). Protože zvětšené oblouky zkracují vrcholy, je optimalizovaná trať
o něco kratší než importovaná; všechna staničení za změnou se přepočítají od začátku osy. Zastávky, měřené
převýšení, podélný profil a rychlostníky TTP se posunou spolu se staničením, takže si zachovají svou fyzickou
polohu.

## Výsledky

Po optimalizaci:

- mapa ukazuje původní osu čárkovaně pod optimalizovanou a barevnou čáru (**Příčný posun [mm]**) nad každým úsekem, kde
  posun přesahuje 5 mm; po najetí myší na čáru uvidíte prvek, starý a nový poloměr, staničení a místní posun,
- řádek **Směrové poměry** ponechá původní křivost čárkovaně (**Původní křivost 1/R**),
- list dostane řádek **Posuny osy** s příčným posunem a jeho mezemi ±d max; zapnete ho v seznamu vlevo. Posun dovnitř
  oblouku (poloměr roste) je kladný, posun vně oblouku (poloměr klesá) je záporný,
- dříve vypočtené převýšení, rychlosti a jízdy se smažou, protože patří ke staré geometrii. **Posoudit stávající** není
  k dispozici, dokud je optimalizace aktivní.

![List trati po optimalizaci a novém návrhu, dole řádek s posuny osy](../img/05-slew-plot.png)

### Přehled posunů

Na kartě **Geometrie** klikněte na **Posuny osy…**. Okno uvádí souhrnné údaje (délka trati, délka posunutých úseků,
největší posun, zadané meze) a jeden řádek pro každý oblouk: staničení, sestavu prvků, **R původní [m]** a **R nový
[m]**, délky přechodnic před optimalizací a po ní, největší posun a jeho polohu, posun na první přechodnici, v oblouku
a na druhé přechodnici a výsledek. Jakmile je převýšení navrženo, sloupce **V původní [km/h]**, **V nová [km/h]**
a **ΔV [km/h]** ukazují změnu rychlosti v každém oblouku.

![Okno Přehled příčných posunů](../img/05-slew-report.png)

Hodnoty posunu jsou místní maxima, nikoli rovnoběžné odsazení: při pevných vrcholech se zvětšený oblouk nejvíce
posune ve svém vrcholu a v tečnových bodech vůbec.

Tabulku uložíte tlačítkem **Exportovat CSV…** nebo **Exportovat TXT…**, okno zavřete tlačítkem **Zavřít**. Okno může zůstat
otevřené, zatímco pracujete.

## Návrat k importované ose

Na kartě **Geometrie** klikněte na **Původní osa**, nebo v okně **Optimalizace osy** na
**Vrátit původní osu**. Importovaná osa se opět stane aktivní a všechny výsledky optimalizace se odstraní.
Poté znovu spusťte návrh převýšení.

---

[Obsah](index.md) · Předchozí: [Návrh převýšení a rychlostní profily](04-cant-design.md) · Další: [Vozidla, zastávky a jízdní řádové rezervy](06-vehicles-and-stops.md)

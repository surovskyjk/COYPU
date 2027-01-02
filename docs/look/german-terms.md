# German terms that need a check

These German texts of COYPU Speed are my best choice, but I am not sure that a German railway engineer would say them
so. Please have them checked by someone who works with them. The terms of the COYPU UI manual (Überhöhung,
Überhöhungsfehlbetrag, Übergangsbogen, Kilometrierung, Gradiente, Fahrzeit) are used as the manual gives them.

The texts are in `translations/de.json`. Only the texts on the screen are meant here. Saved reports and CSV files
have their own texts (keys `file.…`), which stay as they were.

## Most important

| Čeština | English | Deutsch now | Why I am not sure | Other possibility |
|---|---|---|---|---|
| D, I (značky) | D, I (symbols) | *D*, *I* | German rules often write *u* and *u*<sub>f</sub>. The program mixed both. It now uses *D* and *I* everywhere, as in EN 13803 and ČSN 73 6360-1, which the project uses. | *u*, *u*<sub>f</sub> everywhere |
| směrové poměry (řádek listu) | horizontal alignment (row of the sheet) | Krümmungsband | The manual has "Trassierung im Grundriss". The row draws the curvature, which is called Krümmungsband, and the long term does not fit into the column. | Trassierung im Grundriss |
| rychlostní profil | speed profile | Geschwindigkeitsprofil | May be understood as the speed of the train, not as the permitted speed for one cant deficiency. | Geschwindigkeitsband |
| rezervy jízdního řádu | timetable margins | Fahrplanzuschläge, Zuschläge | The percentage on the running time may be called Regelzuschlag, the fixed part Bauzuschlag. | Fahrzeitzuschläge |
| dávka | batch | Stapel, Stapel starten… | A word of computing, not of railways. | Variantenrechnung |
| součinitel sklonu vzestupnice n | cant gradient factor n | Rampenfaktor der Überhöhungsrampe n | Literal translation. | Rampenneigung 1 : n |
| součinitel změny nedostatku převýšení nI | cant deficiency change factor nI | Faktor der Änderung des Überhöhungsfehlbetrags nI | Literal translation, I know no common German term. | – |
| náhlá změna nedostatku převýšení ΔI | abrupt change of cant deficiency ΔI | Plötzliche Änderung des Überhöhungsfehlbetrags ΔI | Literal translation. | Unvermittelte Änderung des Überhöhungsfehlbetrags |

## Others

| Čeština | English | Deutsch now | Why I am not sure | Other possibility |
|---|---|---|---|---|
| návrhový přístup | design approach | Entwurfsansatz | The choice is between standard, limit and extreme values. | Trassierungswerte |
| norma / mezní / maximální hodnoty | standard / limit / maximum | Standard, Grenzwert, Maximum | German rules have Regelwert, Ermessensgrenzwert and Zustimmungswert, but their meaning is not the same as in the ČSN. | Regelwert, Grenzwert, Ausnahmewert |
| posoudit stávající | assess as-built | Bestand prüfen | – | Vorhandene Überhöhung prüfen |
| výchozí zkušební rychlost | initial trial speed | Anfängliche Versuchsgeschwindigkeit | Versuchsgeschwindigkeit may suggest a test run. | Startwert der Geschwindigkeit |
| posuny osy | slews | Verschiebungen, Querverschiebung | – | Gleisverschiebung, Verschwenkung |
| sestava prvků | element group | Elementfolge | – | Trassierungselementfolge |
| list trati | track sheet | Streckenblatt | A new word of this program. | Streckenband |
| průběhy jízdy | run charts | Fahrtverlauf | – | Fahrschaubilder |
| jízda | run | Fahrt | – | Zugfahrt |
| zastavovací vzor | stopping pattern | Haltemuster | – | Haltekonzept |
| Os, Sp, Ex | local, semi-fast, express | Os (Nahverkehr), Sp (Eilzug), Ex (Express) | The Czech kinds of trains have no exact German match. | Regionalbahn, Regionalexpress, Fernverkehr |
| definiční úsek, kód TUDÚ | definition section, TUDÚ code | Definitionsabschnitt, TUDÚ-Code | These exist only in the Czech network. | Keep the Czech name |
| celostátní (kategorie trati) | national (line category) | National | – | Hauptbahn |
| součinitel rotujících hmot | rotating mass factor | Faktor der umlaufenden Massen | – | Massenfaktor, Drehmassenzuschlag |
| trakční parametry | vehicle traction | Traktionsparameter des Fahrzeugs | – | Zugkraftparameter |
| vozidlo schváleno do I | vehicle approved up to I | zugelassen bis I | – | – |
| panely | panels | Bereiche | – | Fenster, Paletten |

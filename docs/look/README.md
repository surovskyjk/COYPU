# COYPU Speed in the shared look: overview and proposals

Source: [COYPU_UI](https://github.com/surovskyjk/COYPU_UI), manual 1.0.0 (commit `287e103`). Nothing here changes the app. No layout is built until one proposal is approved.

## 1. Speed today

![Main screen, Simulation tab](img/today-simulation.png)

1440 × 900, Czech, light theme. The line in this picture is read back from the drawing in the design manual, because the repository has no sample LandXML, so its values are only approximate. The map ground is empty because the test machine cannot reach the map servers.

**Main window:** 7 ribbon tabs, the map in the middle, and 11 panels that can be moved, floated and closed: Workflow, Geometry and speed, Vertical alignment, Kinematics, Statistics, Scenario matrix, LandXML source and data, TTP source and data, Help. The middle can also show the report or the comparison of variants.

**Windows:** Project properties, Vehicles, Vehicle catalog, Stops, Timetable margins, Scenario matrix, Limits of the standard, Design approach, Manual speeds, Alignment optimization, Slew report, Map settings, Shortcuts, Purge data, Batch (6 tabs), Batch progress, choice of alignment, choice of TTP section, seam review, detached chart.

**Colours, fonts and sizes written in the code**

| Where | What |
|---|---|
| `theme_manager.py` | two palettes, green and red for on and off, the whole style sheet |
| `plot_widgets.py` | 22 series, 25 vehicle colours, 10 variant colours, legend at 7 pt |
| `map_viewer.py` | axis, seam and station colours, two red-yellow-green scales, 10 px labels |
| `workflow_dock.py`, `ui_kit.py` | their own copies of light and dark colours, 9 px captions |
| `ribbon.py`, `gui.py` | labels 9 and 10 px |
| `xml_editor.py` | 5 syntax colours for each theme, Consolas 9 pt |
| `kinematics_dock.py`, `graphs_dock.py`, `profile_dock.py`, `scenario_matrix_dock.py`, `track_stats_dock.py`, `profile_state.py`, `floating_command_input.py`, `icons.py` | single colours and sizes |

**Works well and should stay:** one cursor shared by the charts, the map and the status bar. Calculation in the background with progress. Both directions calculated at once. Every shortcut and command alias. Recovery after a crash. The warning before the imported data is replaced. Three complete languages with the same 911 texts.

**Does not work well:** Czech labels in the ribbon are cut ("Vypo…laku", "Nast…idla") and the ribbon scrolls sideways at 1440 px. Legends lie over the first kilometres. Gradient labels cover the vertical alignment. Only one and a half of eight workflow steps are visible.

## 2. Proposals

All three use the same ribbon, the same parts and the same line 092 from the manual. They differ in what is beside the sheet.

### A. One sheet, with columns on both sides (recommended)

![A, light](img/A-light.png)

Good for the whole job from the file to the report: the workflow, all rows on one chainage and the element at the cursor are visible together. It costs width: the charts get about half of the window, less than in B and C.

[Dark](img/A-dark.png) · [1280 × 720](img/A-1280x720.png). This is the arrangement of the manual, with the commands Speed really has.

### B. Map on top, sheet over the full width

![B, light](img/B-light.png)

Good for long lines and for work with the map: the charts are the widest of the three and the map has room for a real base map. It costs height: the rows are lower, the map leaves the sheet, and the workflow lies across the top, which the manual wants on the left.

### C. Sheet with a table of elements

![C, light](img/C-light.png)

Good for checking element by element: the table and the cursor move together, and a value stands beside its neighbours. It costs the panel of the element, about a quarter of the height of the sheet, and the workflow shows no results, only signs.

## 3. Where every command went

![All five tabs at 1280 px](img/ribbon-tabs.png)

Seven tabs become five. It is the same in A, B and C. All shortcuts stay.

| Today | New place |
|---|---|
| **Project:** New, Open, Save, Save as, Recent, Properties, Export LandXML, Feeder, Exit | Projekt, same names |
| Open: autodetect, LandXML, TTP, file | Projekt, Načíst data |
| Append: autodetect, LandXML, TTP | Projekt, Připojit |
| Clean: all, LandXML, TTP, Purge | Projekt, Vymazat |
| Help | Projekt, Nápověda, new there: O aplikaci |
| **Geometry:** design cant, as-built cant | Geometrie, Navrhnout převýšení and Posoudit stávající |
| Clean cants, clean speeds | Geometrie, Vymazat |
| Limits, Approach, Speeds | Geometrie, Meze normy, Přístup, Ruční rychlosti |
| Optimization, Clear optimization, Slew report | Geometrie, Optimalizovat osu, Původní osa, Posuny osy |
| Slew plot on and off | row in the sheet, list of rows |
| Report, Export, Append slew summary | Geometrie, Report and Export, the slew summary is a tick in the export |
| **Simulation:** Calculate, direction, pattern, Scenario matrix, speed profile, Vehicles, Catalog, Stops, Margins, vehicle report, vehicle export | Simulace, all in the ribbon |
| Units km/h or m/s | Vzhled |
| **Batch:** Batch, Compare, Export ZIP | Dávka |
| Batch variant and Load variant (today in View) | Dávka |
| **View:** Map, Report, Comparison | Zobrazení, List trati, Report, Porovnání variant. The map is a part of the sheet |
| 11 panels | Workflow in the left column, Geometry, Speed and Vertical alignment are rows of the sheet, Statistics is in the right column, Kinematics, Scenarios and Help under Panely, four XML panels under Zdroj XML |
| Reset layout, Fold, Unfold | Zobrazení, Výchozí rozložení. Fold and Unfold under Zdroj XML |
| **Data series:** 22 switches | the button ··· at each row, in B and C also Řádky |
| **Settings:** theme, language | Vzhled, with accent and chart colours |
| Map settings, Shortcuts, Presets export and import | Zobrazení, Mapa, Zkratky, Předvolby |
| Vehicles, Stops, Margins, Limits (a second time in Settings) | only once, in Simulace and Geometrie |
| Command field in the status bar | field at the top right |
| Speed profile above the charts (second selector) | only once, in Simulace |
| Map panel: zoom, fit, base map, railways, stations, colouring, details, measure | on the map, Podklad opens the layers. In A at 1280 × 720 and in C it opens from Zobrazení, Mapa |

The eight steps of the workflow become six. "Load TTP" joins Geometrie and "Optimization" joins Návrh převýšení, because both are optional.

## 4. New work hidden in the pictures

These things are in the manual but Speed cannot do them today. They are part of step c only if you want them there:

- the list "Ke kontrole", which looks for places such as element 19
- the panel of the element at the cursor with arrows
- "Ověřit výpočet" with the formula and the clause of the standard
- search by station and kilometre in the command field, today it knows only command aliases
- undo, which is missing in Speed, so the pictures leave out the two arrows

## 5. For the design project: what the manual does not solve or gets wrong

1. **Many series at once.** Speed compares up to 5 vehicles and 10 variants. The manual has 4 series colours.
2. **Colour scale on the map.** Speed and slew are drawn as a red-yellow-green scale. The manual forbids rainbow, red and orange, but gives no scale to use instead.
3. **Charts over time.** Speed and distance over time do not share the chainage, so they do not fit the sheet.
4. **Sign of cant.** Speed draws the cant of left curves below zero. The manual draws all cant above zero.
5. **Movable panels.** People can float panels on a second monitor today. The manual knows only fixed places.
6. **Shortcut.** The manual shows Ctrl R as "Opačný směr". In Speed it runs the simulation, and it stays so.
7. **What the name spells.** The manual says "for Yielding Potential", Speed says "for Yielding of Potential".
8. **Font for code.** XML needs a font with fixed width. The manual has none.
9. **Icons.** Missing: base map, append, fold and unfold, zoom with a glass, station building, units, batch.
10. **Colours of XML syntax** have no tokens.

## 6. Where the project and the manual disagree

- The README says the theme follows the system. The manual says light is the default.
- The project has no tests in the repository: `tests/` is in `.gitignore`. "All tests pass" cannot be checked by anybody else.

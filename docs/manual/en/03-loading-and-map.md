# 3 Main window, loading data and the map

[Contents](index.md) · Previous: [Quick start](02-quick-start.md) · Next: [Cant design and speed profiles](04-cant-design.md)

## The main window

![Main window with a loaded alignment: ribbon, Workflow panel, map, vertical profile and the track geometry plot](../img/03-alignment-loaded.png)

The window has four parts:

- **Ribbon** at the top with the tabs **Project**, **Geometry**, **Simulation**, **Batch**, **View**,
  **Data series** and **Settings**. Buttons carry short captions; hover over a button to see its full name in
  the tooltip. If the ribbon is wider than the window, use the arrows at its ends to scroll it.
- **Central view** in the middle: the **Map**, the **Report** page or the **Variant comparison** dashboard.
  Switch between them on the **View** tab, **Central view** group.
- **Panels** around the central view. Each panel can be moved, docked, tabbed or floated as a separate window
  with the buttons in its title bar. Show or hide a panel on the **View** tab, **Panels** group. To return to
  the default arrangement, click **Reset** in the **Layout** group and confirm with **Yes**.
- **Status bar** at the bottom: **Engine:** shows the last operation, **Chainage:** shows the position
  under the mouse in any plot or on the map, **Theme:** shows the colour theme, and the **Command...** field
  accepts typed commands.

![Project tab of the ribbon](../img/03-ribbon-project.png)

### Panels

| Panel | Content |
|---|---|
| **Workflow** | Eight buttons for the typical order of work: **1. Load LandXML**, **2. Load XML TTP**, **3. Stations**, **4. Trains**, **5. Optimize alignment (optional)**, **6. Design cant (GPK)**, **7. Run simulation**, **8. Export report**. Each button runs the matching command; finished steps turn green. |
| **LandXML - source**, **XML TTP - source** | The text of the loaded files with syntax highlighting and folding (**View** tab › **Layout** › **Fold all** / **Unfold all**). |
| **LandXML - data**, **XML TTP - data** | Tables of the parsed data: stationing, cant, radius, curvature and elevation; TTP speed signs. |
| **Track geometry and speed profile** | Cant, cant deficiency and curvature over the chainage, and below it the speed limits and the simulated runs. |
| **Plots - Profile** | Vertical profile (elevation) with the gradients in ‰. |
| **Plots - Kinematics** | Speed-distance, speed-time, distance-time and force plots of the simulation. |
| **Track Statistics** | Lengths, speeds and travel times as cards and tables. |
| **Scenario matrix** | Travel times for combinations of speed profile, vehicle and stopping pattern. |
| **Help** | The technical README of the application with a search field (**Project** tab › **Help**, <kbd>F1</kbd>). |

All plots share one chainage cursor: moving the mouse over one plot moves the cursor in the others and on the
map. Right-click a plot for its context menu (export as SVG, PNG or CSV, detach to a large window, grid and
station markers). The **Data series** tab turns individual curves on and off.

### Typed commands and keyboard shortcuts

When no text field has the keyboard focus, start typing a letter: a small command box opens next to the mouse
pointer and suggests the matching command. Press <kbd>Enter</kbd> to run it or <kbd>Esc</kbd> to close the box.
You can also type into the **Command...** field in the status bar. A command is found by its alias or by its
name, for example:

| Alias | Command | Shortcut |
|---|---|---|
| `landxml` | Open and parse LandXML | <kbd>Ctrl</kbd>+<kbd>L</kbd> |
| `open` | Autodetect and parse LandXML or XML TTP | <kbd>Ctrl</kbd>+<kbd>O</kbd> |
| `ttp` | Open and parse XML TTP | <kbd>Ctrl</kbd>+<kbd>T</kbd> |
| `gpk` | Design cant (calculate D, I and speeds) | <kbd>Ctrl</kbd>+<kbd>G</kbd> |
| `gpki` | As-built calculation (I and speeds, D unchanged) | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> |
| `optimize` | Alignment optimisation | <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd> |
| `run` | Run simulation | <kbd>Ctrl</kbd>+<kbd>R</kbd> |
| `matrix` | Scenario matrix | – |
| `timetable` | Timetable margins | – |
| `vehicles` | Vehicle catalog | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| `batch` | Batch processing | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| `variants` | Variant comparison dashboard | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| `newproject` | New project | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| `openproject` | Open project | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| `saveproject` | Save project | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| `saveprojectas` | Save project as | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| `metadata` | Project properties | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| `exportxml` | Export alignment to LandXML | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd> |
| `exportreport` | Export geometry report | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>E</kbd> |
| `clean` | Clean all data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> |
| `purge` | Purge data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> |
| `help` | Help panel | <kbd>F1</kbd> |

Further aliases without a shortcut: `cleanlandxml`, `cleanttp`, `cleancants`, `cleanspeeds`, `resetlayout`,
`batchzip`, `exportpresets`, `importpresets`, `optslew`, `clearslew`, `reportslew`. You can change aliases and
shortcuts, and switch the floating command box off, in **Settings** tab › **Configuration** › **Shortcuts**
(see [Projects, exports and settings](09-projects-and-exports.md#keyboard-shortcuts-and-aliases)).

## Loading an alignment from LandXML

COYPU reads the horizontal alignment (lines, clothoid transition curves, circular curves), the cant stations
and the vertical profile (PVI points) of one alignment of a LandXML file.

1. Check the coordinate system first: **Settings** tab › **Configuration** › **Map** › **Input EPSG coordinate
   system of LandXML** (default `EPSG:5514`). COYPU does not take it from the file.
2. On the **Project** tab, click **LandXML** in the **Open** group (<kbd>Ctrl</kbd>+<kbd>L</kbd>). Or click
   **Auto detect** (<kbd>Ctrl</kbd>+<kbd>O</kbd>), which recognises LandXML and XML TTP files by themselves.
3. Select the file and click **Open**.
4. If the file holds several alignments, select one in the **Select Alignment** dialog and click **OK**.

The previous alignment is replaced. The alignment appears on the map, in the **LandXML - source** and
**LandXML - data** panels and in the plots. A file without cant stations is read with zero cant, a file
without a vertical profile as level track.

The **File** button in the **Open** group only shows any text file in the **LandXML - source** panel without
parsing it.

### Appending further LandXML files

A longer corridor can be built from several files.

1. Load the first file as described above.
2. On the **Project** tab, click **LandXML** in the **Append** group (or **Auto detect** in the same group).
3. Select the next file.

When the new file overlaps the alignment, leaves a chainage gap or does not meet it at the seam, the
**Check the seam** window opens. It lists how the file joins, the chainage overlap or gap, the offset and the
change of direction at the seam, and the elements on both sides.

4. Click **Show on map** to frame the seam on the map; the new file is drawn dashed. The window stays open
   while you pan the map.
5. Click **Trim and append** (or **Append** when there is nothing to trim) to merge the file, or **Cancel** to
   leave the alignment unchanged. When trimming, the existing alignment is kept and the element of the new
   file that crosses the seam is cut so that both meet in one point.

If the files are more than 100 m apart, the window warns you to check the connection on the map.

## Loading line speeds from XML TTP

XML TTP files are the track-parameter tables of the Czech national railway infrastructure in XML form
(root element `ArrayOfTab6b`). COYPU reads the positions and values of the speed signs and uses them as the
**TTP Speed Limits** profile.

1. On the **Project** tab, click **XML TTP** in the **Open** group (<kbd>Ctrl</kbd>+<kbd>T</kbd>).
2. Select the file and click **Open**.
3. In the **Select Sections for TTP** dialog, select one or more sections (shown as chainage ranges), or tick
   **Load all sections**.
4. Tick **Crop to LandXML data range** to keep only the part covered by the loaded alignment (available once
   an alignment is loaded).
5. Click **OK**.

Further TTP files are added with **XML TTP** in the **Append** group.

## Removing data

| Button (Project tab) | Effect |
|---|---|
| **Clean** › **All** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd>) | Removes all loaded and calculated data. |
| **Clean** › **LandXML** | Removes the alignment data. |
| **Clean** › **XML TTP** | Removes the TTP speeds. |
| **Clean** › **Purge** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>) | Opens **Purge Data**: remove single loaded files (**Loaded segments** › **Remove selected**), the **Calculation results (speed profiles, GPK)**, the **Stations / stops**, or tick **Complete reset (entire project)**. |

![Purge Data dialog with the list of loaded segments and the additional purge scopes](../img/09-purge-data.png)

## The map

The map shows the active alignment on a basemap. The floating control panel in its top-left corner has
three groups:

- **View**: zoom in, zoom out and **Fit** (zoom to the whole alignment).
- **Layers**: the basemap list (**OpenStreetMap**, **ČÚZK Orthophoto**, and the CARTO maps **CartoDB
  Voyager** and **CartoDB Dark**, which are offered only when a CARTO API key is set), the **Railways** button
  with a transparency slider (OpenRailwayMap overlay), the **Stations** button (stop markers) and the
  alignment style: **Single Color**, **By Element Type** or **By Speed Limit**.
- **Tools**: **Element details** shows the stationing, radii and length of the element under the mouse;
  **Measure** lets you click points on the map and shows the total distance.

![Map coloured by element type, with the floating map controls](../img/03-map-element-types.png)

With **By Speed Limit**, the alignment is coloured by the speed of the selected speed profile and a colour
scale is shown at the top of the map. After an alignment optimisation, the imported alignment is drawn as a
dashed grey line under the optimised one, and a heat line marks the lateral slew.

More options are in **Settings** tab › **Configuration** › **Map** (**Map Settings** dialog): the input EPSG
code, the **Base Map**, the **Draw Mode**, the **Speed Profile for Map** (for the speed colouring; shown only when the **Draw Mode** is **By Speed Limit**) and the
**CARTO API key**. The key is stored in the Windows credential vault for your user account and never in
project files; leave the field empty to use OpenStreetMap. The dialog explains where to obtain a key.

![Upper part of the Map Settings dialog](../img/03-map-settings.png)

The map credits its sources in the bottom-right corner (for example © OpenStreetMap contributors, © ČÚZK).
The map needs an internet connection; without it the panel stays grey, but nothing else is affected.

---

[Contents](index.md) · Previous: [Quick start](02-quick-start.md) · Next: [Cant design and speed profiles](04-cant-design.md)

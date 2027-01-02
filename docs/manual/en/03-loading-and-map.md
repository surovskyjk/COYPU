# 3 Main window, loading data and the map

[Contents](index.md) · Previous: [Quick start](02-quick-start.md) · Next: [Cant design and speed profiles](04-cant-design.md)

## The main window

![Main window with a loaded alignment: ribbon, steps of the work, track sheet and the panels Element and Run](../img/03-alignment-loaded.png)

The window has five parts:

- **Ribbon** at the top with the tabs **Project**, **Geometry**, **Simulation**, **Batch** and **View**. The blue
  button is the main command of the tab. Hover over a button to see its full name. If the ribbon is wider than the
  window, use the arrows at its ends to scroll it. To the right of the tabs is the name of the project and the field
  *Command, station or km (Ctrl K)*. **Look** at the right end changes the theme, the colours, the language and the units
  (see [Look of the application](09-projects-and-exports.md#look-of-the-application)).
- **Left column** with the steps of the work (**Workflow**) and the list of the rows of the sheet (**On the sheet**).
- **Track sheet** in the middle: the map and the charts one under another, all over the same chainage. The **View**
  tab switches between **Track sheet**, **Report** and **Compare variants**.
- **Right column** with the panels **Element** and **Run**.
- **Status bar** at the bottom: the state of the application, the coordinate system, the standard and the number of
  warnings. While something is being calculated, it shows the progress and the button **Stop**.

![Project tab of the ribbon](../img/03-ribbon-project.png)

### Steps of the work

Each step shows its result and a sign of its state. A click starts the step; **Geometry**, **Cant design** and
**Report** open a menu, because they have more commands.

| Sign | Meaning |
|---|---|
| empty circle | The step has not been done yet. |
| tick | The step is done. |
| orange triangle | The step is done, but something should be checked. The panel on the right says what. |
| circular arrow | The result is out of date, because its input has changed. |
| red sign | The calculation failed. |

### Track sheet

Under **On the sheet** you choose the rows: **Map**, **Horizontal alignment**, **Cant**, **Vertical alignment**,
**Speed** and **Tractive force**. The button **…** beside a row opens its menu with the data series it can show (see
[Reading the results](04-cant-design.md#reading-the-results)). **Grid** switches the grid of the charts: **None**,
**Coarse** or **Millimetre**.

- Move the mouse over the sheet: the cursor shows the same place in every row and on the map, and the headings on
  the left show the values at that place.
- Click the sheet to hold the cursor there, click the cursor again to release it. <kbd>←</kbd> and <kbd>→</kbd>
  move it, with <kbd>Ctrl</kbd> they go to the previous or next element. <kbd>Esc</kbd> releases it.
- Zoom with the mouse wheel, with the buttons beside **Chainage**, or with <kbd>+</kbd> and <kbd>−</kbd>.
  <kbd>Home</kbd> shows the whole line.

### Panels Element and Run

**Element** shows the element under the cursor: its start, length, radius, cant, cant deficiency and permitted speed,
with the limit beside the value. The arrows at the top go to the previous and the next element. **Verify
calculation** shows the formula of the cant deficiency with the numbers of this element. Orange messages under the
values list the places to check; **Go to** shows the place on the sheet.

**Run** shows the vehicle, the running time and the highest speed. **Detailed statistics** opens the full tables (see
[Line statistics](07-simulation.md#line-statistics)).

### Out of date results

When you change the line, the stops, the vehicles, the permitted speeds or the limits after a calculation, the old
result stays on the sheet, but its numbers are grey. The step gets the circular arrow and the panel says what has
changed. Click **Calculate again**. Until then the result cannot be exported. A saved project opens with its results
as current, because the file does not record what they were calculated with.

### Further panels

The **View** tab › **Panels** shows or hides the panels. Further panels than those on the screen are:

| Panel | Content |
|---|---|
| **Line statistics** | Lengths, speeds and running times as cards and tables. |
| **Run charts** | Speed by distance and by time, distance by time, and forces. |
| **Scenario matrix** | Running times for combinations of speed profile, vehicle and stopping pattern. |
| **Help** | The technical README of the application with a search field (**Project** tab › **Help**, <kbd>F1</kbd>). |

**XML source** on the same tab shows the text of the loaded files (**LandXML – source file**, **XML TTP – source
file**) and tables of the loaded data (**LandXML – loaded data**, **XML TTP – loaded data**). A panel can be moved,
docked or detached as a separate window with the buttons in its title bar. **Default layout** returns to the original
arrangement.

### Typed commands and keyboard shortcuts

When no text field has the keyboard focus, start typing a letter: a small command box opens next to the mouse
pointer and suggests the matching command. Press <kbd>Enter</kbd> to run it or <kbd>Esc</kbd> to close the box.
You can also press <kbd>Ctrl</kbd>+<kbd>K</kbd> and type into the field at the top right. It also finds places: type
the name of a stop or a chainage in km, and the sheet goes there. A command is found by its typed command or by its
name, for example:

| Typed command | Command | Shortcut |
|---|---|---|
| `landxml` | Open LandXML | <kbd>Ctrl</kbd>+<kbd>L</kbd> |
| `open` | Open LandXML or XML TTP, recognised by itself | <kbd>Ctrl</kbd>+<kbd>O</kbd> |
| `ttp` | Open XML TTP | <kbd>Ctrl</kbd>+<kbd>T</kbd> |
| `gpk` | Design cant (calculate D, I and speeds) | <kbd>Ctrl</kbd>+<kbd>G</kbd> |
| `gpki` | As-built calculation (I and speeds, D unchanged) | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> |
| `optimize` | Alignment optimisation | <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd> |
| `run` | Run simulation | <kbd>Ctrl</kbd>+<kbd>R</kbd> |
| `matrix` | Scenario matrix | – |
| `timetable` | Timetable margins | – |
| `vehicles` | Vehicle catalogue | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| `batch` | Calculate variants | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| `variants` | Compare variants | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| `newproject` | New project | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| `openproject` | Open project | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| `saveproject` | Save project | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| `saveprojectas` | Save project as | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| `metadata` | Project properties | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| `exportxml` | Export alignment to LandXML | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd> |
| `exportreport` | Export geometry report | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>E</kbd> |
| `clean` | Clear all data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd> |
| `purge` | Clear data | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> |
| `help` | Help panel | <kbd>F1</kbd> |

Further typed commands without a shortcut: `cleanlandxml`, `cleanttp`, `cleancants`, `cleanspeeds`, `resetlayout`,
`batchzip`, `exportpresets`, `importpresets`, `optslew`, `clearslew`, `reportslew`. You can change the typed commands and shortcuts, and switch the small command box off, in **View** tab ›
**Shortcuts…** (see [Projects, exports and settings](09-projects-and-exports.md#keyboard-shortcuts-and-typed-commands)).

## Loading an alignment from LandXML

COYPU reads the horizontal alignment (lines, clothoid transition curves, circular curves), the cant stations
and the vertical profile (PVI points) of one alignment of a LandXML file.

1. Check the coordinate system first: **View** tab › **Map…** › **Coordinate system of the LandXML file (EPSG)**
   (default `EPSG:5514`). COYPU does not take it from the file.
2. On the **Project** tab, click **Load data** and choose **Open LandXML…** (<kbd>Ctrl</kbd>+<kbd>L</kbd>). Or choose
   **Open LandXML or XML TTP…** (<kbd>Ctrl</kbd>+<kbd>O</kbd>), which recognises the type of the file by itself.
3. Select the file and open it.
4. If the file holds several alignments, select one in the **Select alignment** window and click **Load alignment**.

The previous alignment is replaced. The alignment appears on the map and on the sheet. A file without cant stations is read with zero cant, a file
without a vertical profile as level track.

A file that cannot be read, or that holds no alignment, does not replace the line that is already loaded. A message
says what is wrong and offers **Choose another file…**.

**Open file (shown as LandXML)** in the same menu only shows any text file in the **LandXML – source file** panel
without reading the alignment.

### Appending further LandXML files

A longer corridor can be built from several files.

1. Load the first file as described above.
2. On the **Project** tab, click **Append** and choose **Append LandXML to the alignment…**.
3. Select the next file.

When the new file overlaps the alignment, leaves a chainage gap or does not meet it at the seam, the
**Check the join** window opens. It lists how the file joins, the chainage overlap or gap, the offset and the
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
**Line speed from TTP** profile.

1. On the **Project** tab, click **Load data** and choose **Open XML TTP…** (<kbd>Ctrl</kbd>+<kbd>T</kbd>).
2. Select the file and open it.
3. In the **Select sections** window, select one or more sections (shown as chainage ranges), or tick
   **Load all sections**.
4. Tick **Crop to the LandXML range** to keep only the part covered by the loaded alignment (available once
   an alignment is loaded).
5. Click **Load sections**.

Further TTP files are added with **Append** › **Append XML TTP…**.

## Removing data

The commands are on the **Project** tab under **Clear**:

| Command | Effect |
|---|---|
| **Clear data…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>) | Opens a window where you remove single loaded files (**Loaded files** › **Remove selected**) or clear the **Calculation results (cant, speeds, run)**, the **Stops** or **The whole project**. |
| **Clear LandXML data** | Removes the alignment. |
| **Clear TTP data** | Removes the speeds from XML TTP. |
| **Clear all** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>C</kbd>) | Removes all loaded and calculated data. |

![Window Clear data with the list of loaded files and what else can be cleared](../img/09-purge-data.png)

## The map

The map is the first row of the sheet. To see it larger, click **…** beside **Map** in the left column and choose **Map
over the whole sheet**. Drag the map with the mouse and zoom with the wheel.

The button **Base map** in the heading of the row opens the controls of the map:

![Controls of the map](../img/03-map-controls.png)

- **View**: zoom in, zoom out and **Whole line**.
- **Layers**: the base map (**OpenStreetMap**, **ČÚZK orthophoto**, and the CARTO maps **CartoDB Voyager** and
  **CartoDB dark**, which need a CARTO key), the **Railway network** with a slider for its transparency
  (OpenRailwayMap), the **Stops**, and the colour of the alignment: **Single colour**, **By element type** or **By
  permitted speed**.
- **Tools**: **Element details** shows the chainage, radius and length of the element under the mouse; **Measure**
  lets you click points on the map and shows the total distance.

![Map over the whole sheet, the alignment coloured by element type](../img/03-map-element-types.png)

With **By permitted speed**, the alignment is coloured by the selected speed profile and a colour scale is shown at
the top of the map. After an alignment optimisation, the original alignment is drawn as a dashed line under the new
one, and a coloured line marks the lateral shift.

More options are in **View** tab › **Map…**: the coordinate system of the LandXML file, the **Base map**, the
**Alignment colour**, **Speeds on the map** (only with **By permitted speed**) and the **CARTO key**. The key is
stored in the Windows credential vault for your user account and never in project files; leave the field empty to use
OpenStreetMap. The window explains where to obtain a key.

![Window Map settings](../img/03-map-settings.png)

The map credits its sources in the bottom-right corner (for example © OpenStreetMap contributors, © ČÚZK).
The map needs an internet connection; without it the row stays grey, but nothing else is affected.

---

[Contents](index.md) · Previous: [Quick start](02-quick-start.md) · Next: [Cant design and speed profiles](04-cant-design.md)

# 9 Projects, exports and settings

[Contents](index.md) · Previous: [Batch calculation and comparison of variants](08-batch.md) · Next: [File formats](10-file-formats.md)

## Projects

A COYPU project is one `.coypu` file that holds all your work on a line. The commands are on the **Project**
tab:

| Button | What it does | Shortcut |
|---|---|---|
| **New** | Starts an empty project. | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| **Open…** | Opens a project. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| **Save** | Saves the project. | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| **Save as…** | Saves the project under a new name. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| **Recent** | Opens one of the last five projects. | – |
| **Properties…** | Shows the project properties. | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| **Export LandXML…** | Saves the alignment as LandXML. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd> |

The name of the project is shown to the left of the command field (*Untitled* before the first save). An asterisk `*` after
it means that the project has unsaved changes.

### Starting a new project

1. On the **Project** tab, click **New**.
2. If the open project has unsaved changes, COYPU asks *The project has unsaved changes. Do you want to save them first?*. Click **Save**, **Discard** or **Cancel**.
3. All data is cleared and the **Project properties** window opens. Fill in at least the **Project title** and
   click **Apply properties** (see [Project properties](#project-properties)).
4. Load the data as described in [Main window, loading data and the map](03-loading-and-map.md).

### Saving a project

1. Click **Save** (<kbd>Ctrl</kbd>+<kbd>S</kbd>). The first time, a window for the file name opens.
2. Choose a folder and a file name. The suggested name is made from the project title, for example
   `Kralupy_nad_Vltavou_Neratovice_study.coypu` (accented letters are dropped, spaces and punctuation become `_`).
3. Save the file. The status bar shows *Project saved*.

**Save as…** always asks for a new file name; the project then continues under the new name.

### Opening a project

1. Click **Open…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd>), or click **Recent** and choose a file from the list.
2. Answer the question about unsaved changes, if it appears.
3. Choose the `.coypu` file and open it. The status bar shows *Project loaded*.

The charts, the map, the tables and the reports appear as they were saved; nothing needs to be calculated again. The
file does not record what the results were calculated with, so COYPU shows them as current. **Recent** › **Clear list** empties the list; files that no longer exist are left out
of it automatically.

A project saved by a newer COYPU version with a newer file format is refused with a message. Projects of older
versions are converted when they are opened; save them to keep the converted form.

### What a project contains

| Saved in the project | Not saved in the project |
|---|---|
| the text of every imported LandXML and XML TTP file, so the project does not need the original files any more | the results of a batch (export them with **Export ZIP…**, see [chapter 8](08-batch.md#exporting-the-batch-to-a-zip-archive)) |
| the project properties | the CARTO API key of the map |
| the limits, design approach, manual speeds, vehicles, stops, stopping patterns and timetable margins | |
| the calculated cant, cant deficiency, speed profiles, optimisation and simulation results, the geometry report and the scenario matrix | |
| the window layout, theme, language, units, shown page and the map settings and position | |
| the Karto dataset (see [below](#karto-dataset)) | |

### Backups of unsaved work

While a project has unsaved changes, COYPU saves a backup every five minutes in the background (the status
bar says *Backup saved*):

- for a saved project, next to the project file, as `<project name>.coypu.bak`,
- for a project that was never saved, as `config\untitled.coypu.bak` in the folder of `COYPU.exe`.

The backup is deleted when you save the project, start a new one, or close COYPU normally. If COYPU was not
closed normally, the next start asks *A backup of an unsaved project was found. Do you want to restore it?*. Click **Yes** to load
it; the restored work is marked as unsaved, so save it. Click **No** to delete the backup.

## Project properties

Click **Properties…** (<kbd>Ctrl</kbd>+<kbd>I</kbd>) to open the **Project properties** window.

![Window Project properties](../img/09-project-properties.png)

| Group | Fields |
|---|---|
| **Project** | **Project title**, **Author or designer**, **Contract number**, **Date**, **Standard** (a list of suggestions, or type your own), **Notes** |
| **Line** | **Line number**, **Line name**, **Line category** (**Not specified**, **Regional**, **National**, **TEN-T**, **User-defined**), **Custom category** (only for **User-defined**) |
| **Section identifiers (optional)** | **Track section**, **Definition section**, **TUDÚ code** |
| **Coordinate system** | **Coordinate system** (default `S-JTSK / Bpv`), **EPSG code** (default `EPSG:5514`), **Horizontal datum** (default `S-JTSK`), **Vertical datum** (default `Bpv`) |

All fields are optional. They are used in the suggested file names, in the header of the LandXML export and in
the Karto dataset. The **EPSG code** here is only a description for the export; the coordinate system the
files are read in is set in **Map settings** (see [The map](03-loading-and-map.md#the-map)).

## Exporting the alignment to LandXML

COYPU writes the active alignment back to a LandXML 1.2 file, for example for a CAD program or for another
member of the COYPU family.

1. On the **Project** tab, click **Export LandXML…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd>).
2. Choose a folder and a file name. The suggested name is `COYPU_<project title>.xml`.
3. Save the file. The status bar confirms *Alignment exported to LandXML* with the number of elements.

The file contains:

- the units, the coordinate system and the project properties,
- the horizontal alignment (**Line**, **Spiral**, **Curve** elements) – after an optimisation, the optimised
  alignment,
- the vertical profile, if the source file had one: its intersection points with circular vertical curves of
  5000 m radius, reduced where two neighbouring curves would overlap (the radii of the source file are not
  kept),
- the cant: the designed cant D if it has been calculated, otherwise the cant of the source file, as positive
  values in millimetres, with the speed of the V150 profile at every cant station (or v_init where no speed
  has been calculated).

If no alignment is loaded, COYPU offers to load one. A designed cant that is out of date is not exported; COYPU offers
to calculate it again first.

## Karto dataset

Every time a project is saved (and in every backup), COYPU also writes a dataset for COYPU Karto into
the `.coypu` file, as the entry `karto/dataset.json`. There is no separate command for it. The dataset contains
the line and project identification, the centreline every 10 m (WGS 84 and source coordinates), the start and
end points of the curves and transitions, the stops and the three stopping patterns, the speed profiles, the
vehicles and the travel times of the scenario matrix. See [File formats](10-file-formats.md#coypu-project-file).

If the dataset cannot be built, the project is saved without it and the status bar says *The project is saved, but without the data for
COYPU Karto*.

## Overview of the exports

| What | Where | Formats | Chapter |
|---|---|---|---|
| Geometry report | **Geometry** › **Export** | Text, PDF, Markdown, LaTeX, CSV | [4](04-cant-design.md#geometry-report) |
| Limits, manual speeds | **Limits…**, **Manual speeds…** › **Export to CSV…** | CSV | [4](04-cant-design.md#track-geometry-limits) |
| Overview of the shifts | **Slews…** › **Export CSV…** / **Export TXT…** | CSV, Text | [5](05-optimisation.md#overview-of-the-shifts) |
| One vehicle, stops | **Vehicles…** › **Export vehicle to CSV…**, **Stops…** › **Export to CSV…** | CSV | [6](06-vehicles-and-stops.md) |
| Run report | **Simulation** › **Export** | Text, PDF, Markdown, LaTeX, CSV | [7](07-simulation.md#run-report) |
| Scenario matrix | **Scenario matrix** panel › **Export CSV…** | CSV | [7](07-simulation.md#scenario-matrix) |
| Single charts | right-click a chart | image, CSV data | [7](07-simulation.md#working-with-charts) |
| Batch results | **Batch** › **Export ZIP…** | ZIP | [8](08-batch.md#exporting-the-batch-to-a-zip-archive) |
| Alignment | **Project** › **Export LandXML…** | LandXML 1.2 | this chapter |

## Look of the application

**Look** is at the right end of every tab of the ribbon:

| Menu | Choice |
|---|---|
| **Theme** | **Follow the system** (the light or dark mode of Windows), **Light**, **Paper**, **Dark**, **Contrast** |
| **Chart colours** | **Calm**, **Colourful**, **Black and white** |
| **Accent** | **Blue**, **Teal**, **Violet**, **Graphite** – the colour of the main buttons and of the selection |
| **Language** | **Čeština**, **Deutsch**, **English** |
| **Units** | km/h and km (default), or m/s and m |

A change applies at once, without a restart. COYPU remembers the look, the language, the units, the window size and
the layout of the panels between sessions.

## The View tab

![View tab of the ribbon](../img/09-ribbon-view.png)

| Button | What it does |
|---|---|
| **Track sheet**, **Report**, **Compare variants** | Switch the page in the middle of the window. |
| **Panels**, **XML source** | Show or hide the panels (see [chapter 3](03-loading-and-map.md#further-panels)). |
| **Default layout** | Returns to the original arrangement of the window. |
| **Map…** | Opens **Map settings** (see [chapter 3](03-loading-and-map.md#the-map)). |
| **Shortcuts…** | Opens **Keyboard shortcuts** (see below). |
| **Presets** | **Import presets…** and **Export presets…** |

### Presets

A preset file is a JSON file with your personal working environment: the window layout, the theme, the units,
the shortcuts and typed commands, the setting of the small command box, and the vehicles from the catalogue.

1. Click **Presets** › **Export presets…**, choose a file name (default `config\presets.json` in the folder of
   `COYPU.exe`) and save it.
2. To apply it, for example on another computer, click **Presets** › **Import presets…**, choose the file and confirm
   *This replaces your window layout, shortcuts, theme and units. Do you want to continue?*.

Vehicles are restored by their catalogue name, so the same vehicles must be in the catalogue of that computer.

### Keyboard shortcuts and typed commands

1. On the **View** tab, click **Shortcuts…**. The **Keyboard shortcuts** window lists every command with its
   **Command** name, **Typed command** and **Shortcut**.
2. To change a typed command, double-click it and type the new one.
3. To change a shortcut, click the **Shortcut** cell and press the new key combination.
4. Untick **Type commands at the cursor** if you do not want the command box to open when you start
   typing; the command field at the top right keeps working.
5. Click **Save shortcuts**.

![Window Keyboard shortcuts](../img/03-shortcuts.png)

Every typed command and every shortcut must be different. Otherwise the window stays open and says *A typed command is
used twice. Enter a different one for each command.* or *A keyboard shortcut is used twice. Enter a different one for
each command.* The changes are saved in `config\shortcuts.json` in the folder of `COYPU.exe`. To go back to the
defaults, close COYPU and delete that file.

## Help, Feeder and Exit

These buttons are at the end of the **Project** tab. **Help** opens the **Help** panel (<kbd>F1</kbd>) or **About…**
with the version and the licences. **Feeder** opens the web page of COYPU Feeder in your web browser. **Exit** closes
COYPU; it asks about unsaved changes and stops any running calculation first.

---

[Contents](index.md) · Previous: [Batch calculation and comparison of variants](08-batch.md) · Next: [File formats](10-file-formats.md)

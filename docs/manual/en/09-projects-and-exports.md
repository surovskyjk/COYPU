# 9 Projects, exports and settings

[Contents](index.md) · Previous: [Batch processing and variant comparison](08-batch.md) · Next: [File formats](10-file-formats.md)

## Projects

A COYPU project is one `.coypu` file that holds all your work on a line. The commands are on the **Project**
tab, **Project** group:

| Button | Full name | Shortcut |
|---|---|---|
| **New** | *New Project* | <kbd>Ctrl</kbd>+<kbd>N</kbd> |
| **Open** | *Open Project...* | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd> |
| **Save** | *Save Project* | <kbd>Ctrl</kbd>+<kbd>S</kbd> |
| **Save As** | *Save Project As...* | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>S</kbd> |
| **Properties** | *Project Properties* | <kbd>Ctrl</kbd>+<kbd>I</kbd> |
| **Recent Projects** | the last five projects opened or saved | – |

The window title shows the project file name (`Untitled.coypu` before the first save). An asterisk `*` after
it means that the project has unsaved changes.

### Starting a new project

1. On the **Project** tab, click **New**.
2. If the open project has unsaved changes, COYPU asks *This project has unsaved changes. Save them before
   continuing?*. Click **Save**, **Discard** or **Cancel**.
3. All data is cleared and the **Project Properties** dialog opens. Fill in at least the **Project title:** and
   click **OK** (see [Project properties](#project-properties)).
4. Load the data as described in [Main window, loading data and the map](03-loading-and-map.md).

### Saving a project

1. Click **Save** (<kbd>Ctrl</kbd>+<kbd>S</kbd>). The first time, the **Save Project As...** dialog opens.
2. Choose a folder and a file name. The suggested name is made from the project title, for example
   `Kralupy_nad_Vltavou_Neratovice_study.coypu` (accented letters are dropped, spaces and punctuation become `_`).
3. Click **Save**. The status bar shows *Project saved*.

**Save As** always asks for a new file name; the project then continues under the new name.

### Opening a project

1. Click **Open** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>O</kbd>), or click **Recent Projects** and choose a
   file from the list.
2. Answer the question about unsaved changes, if it appears.
3. Choose the `.coypu` file and click **Open**. The status bar shows *Project loaded*.

The plots, the map, the tables and the reports appear exactly as they were saved; nothing needs to be
calculated again. **Recent Projects** › **Clear list** empties the list; files that no longer exist are left out
of it automatically.

A project saved by a newer COYPU version with a newer file format is refused with a message. Projects of older
versions are converted when they are opened; save them to keep the converted form.

### What a project contains

| Saved in the project | Not saved in the project |
|---|---|
| the text of every imported LandXML and XML TTP file, so the project does not need the original files any more | the results of a batch (export them with **Export ZIP**, see [chapter 8](08-batch.md#exporting-the-batch-to-a-zip-archive)) |
| the project properties | the CARTO API key of the map |
| the norm limits, design approach, manual speed limits, vehicles, stops, stopping patterns and timetable margins | |
| the calculated cant, cant deficiency, speed profiles, optimisation and simulation results, the geometry report and the scenario matrix | |
| the window layout, theme, language, units, central view and the map settings and position | |
| the Karto dataset (see [below](#karto-dataset)) | |

### Recovery snapshots

While a project has unsaved changes, COYPU writes a recovery snapshot every five minutes in the background (the
status bar says *Recovery snapshot saved*):

- for a saved project, next to the project file, as `<project name>.coypu.bak`,
- for a project that was never saved, as `config\untitled.coypu.bak` in the folder of `COYPU.exe`.

The snapshot is deleted when you save the project, start a new one, or close COYPU normally. If COYPU was not
closed normally, the next start asks *An unsaved recovery snapshot was found. Restore it?*. Click **Yes** to load
it; the restored work is marked as unsaved, so save it. Click **No** to delete the snapshot.

## Project properties

Click **Properties** (<kbd>Ctrl</kbd>+<kbd>I</kbd>) to open the **Project Properties** dialog.

![Project Properties dialog](../img/09-project-properties.png)

| Group | Fields |
|---|---|
| **Identification** | **Project title:**, **Author / engineer:**, **Project / contract number:**, **Date / timestamp:**, **Target standard / norm:** (a list of suggestions, or type your own), **Description / notes:** |
| **Line** | **Line number:**, **Line name:**, **Line category:** (**Not specified**, **Regional**, **National**, **TEN-T**, **User-defined**), **Custom category:** (only for **User-defined**) |
| **Section identifiers (optional)** | **Track section:**, **Definition section:**, **Track unit code (TUDU):** |
| **Coordinate system** | **Coordinate system:** (default `S-JTSK / Bpv`), **EPSG code:** (default `EPSG:5514`), **Horizontal datum:** (default `S-JTSK`), **Vertical datum:** (default `Bpv`) |

All fields are optional. They are used in the suggested file names, in the header of the LandXML export and in
the Karto dataset. The **EPSG code:** here is only a description for the export; the coordinate system the
files are read in is set in **Map Settings** (see [The map](03-loading-and-map.md#the-map)).

## Exporting the alignment to LandXML

COYPU writes the active alignment back to a LandXML 1.2 file, for example for a CAD program or for another
member of the COYPU family.

1. On the **Project** tab, click **LandXML** in the **Export** group (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd>).
2. Choose a folder and a file name. The suggested name is `COYPU_<project title>.xml`.
3. Click **Save**. A message confirms *Alignment exported to LandXML* with the file name and the number of
   **Geometry elements**.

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

If no alignment is loaded, the message *No data available. Calculate values first.* appears.

## Karto dataset

Every time a project is saved (and in every recovery snapshot), COYPU also writes a dataset for COYPU Karto into
the `.coypu` file, as the entry `karto/dataset.json`. There is no separate command for it. The dataset contains
the line and project identification, the centreline every 10 m (WGS 84 and source coordinates), the start and
end points of the curves and transitions, the stops and the three stopping patterns, the speed profiles, the
vehicles and the travel times of the scenario matrix. See [File formats](10-file-formats.md#coypu-project-file).

If the dataset cannot be built, the project is saved without it and the status bar says *The Karto dataset
could not be built, the project was saved without it*.

## Overview of the exports

| What | Where | Formats | Chapter |
|---|---|---|---|
| Geometry report | **Geometry** › **Export** | Text, PDF, Markdown, LaTeX, CSV | [4](04-cant-design.md#geometry-report) |
| Norm limit tables, manual speed limits | **Track Geometry Settings**, **Speed Limits Settings** › **Export to CSV** | CSV | [4](04-cant-design.md#track-geometry-settings-norm-limits) |
| Slew summary | **Slew rep.** › **Export CSV** / **Export TXT** | CSV, Text | [5](05-optimisation.md#slew-report) |
| One vehicle, stops | **Export vehicle to CSV**, **Stops Settings** › **Export to CSV** | CSV | [6](06-vehicles-and-stops.md) |
| Vehicle report | **Simulation** › **Export Vehicle Report** | Text, PDF, Markdown, LaTeX, CSV | [7](07-simulation.md#vehicle-report) |
| Scenario matrix | **Export scenario matrix to CSV** | CSV | [7](07-simulation.md#scenario-matrix) |
| Single plots | right-click a plot | image, CSV data | [7](07-simulation.md#working-with-plots) |
| Batch results | **Batch** › **Export ZIP** | ZIP | [8](08-batch.md#exporting-the-batch-to-a-zip-archive) |
| Alignment | **Project** › **Export** › **LandXML** | LandXML 1.2 | this chapter |

## The Settings tab

![Settings tab of the ribbon](../img/09-ribbon-settings.png)

| Group | Buttons |
|---|---|
| **Theme** | **Auto** (*System default (auto)*: follows the light or dark mode of Windows), **Light** (*Always light*), **Dark** (*Always dark*). The status bar shows the active theme. |
| **Language** | **Čeština**, **Deutsch**, **English**. The language changes at once, without a restart. |
| **Configuration** | **Map** (**Map Settings**, see [chapter 3](03-loading-and-map.md#the-map)), **Vehicles**, **Stops**, **Timetable margins** (see [chapter 6](06-vehicles-and-stops.md)), **Norm limits** (see [chapter 4](04-cant-design.md#track-geometry-settings-norm-limits)), **Shortcuts** (see below) |
| **Presets** | **Export** (*Export Presets...*), **Import** (*Import Presets...*) |

COYPU remembers the language, the theme, the units, the window size and the panel layout between sessions.

### Presets

A preset file is a JSON file with your personal working environment: the window layout, the theme, the units,
the shortcuts and aliases, the floating command box setting, and the catalog vehicles of the vehicle slots.

1. Click **Export** in the **Presets** group, choose a file name (default `config\presets.json` in the folder of
   `COYPU.exe`) and click **Save**.
2. To apply it, for example on another computer, click **Import**, choose the file and confirm *This replaces
   your current layout, shortcuts, theme and units. Continue?* with **Yes**.

Vehicles are restored by their catalog name, so the same vehicles must be in the catalog of that computer.

### Keyboard shortcuts and aliases

1. On the **Settings** tab, click **Shortcuts**. The **Shortcuts** dialog lists every command with its
   **Command** name, **Alias** and **Shortcut**.
2. To change an alias, double-click it and type the new one.
3. To change a shortcut, click the **Shortcut** cell and press the new key combination.
4. Untick **Enable Dynamic Floating Command Input** if you do not want the command box to open when you start
   typing; the **Command...** field in the status bar keeps working.
5. Click **OK**.

![Shortcuts dialog](../img/03-shortcuts.png)

Every alias and every shortcut must be unique, otherwise **OK** shows *Duplicate alias, please use a unique
alias for each command.* or *Duplicate shortcut, please assign a unique key combination to each command.* The
changes are saved in `config\shortcuts.json` in the folder of `COYPU.exe`. To go back to the defaults, close
COYPU and delete that file.

## The Session group

The **Session** group on the **Project** tab has three buttons: **Help** (<kbd>F1</kbd>) shows the **Help**
panel, **Feeder** opens the web page of COYPU Feeder in your web browser, and **Exit** closes COYPU. On closing,
COYPU asks about unsaved changes and stops any running calculation first.

---

[Contents](index.md) · Previous: [Batch processing and variant comparison](08-batch.md) · Next: [File formats](10-file-formats.md)

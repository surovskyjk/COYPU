# COYPU user manual

[Česká verze](../cs/index.md) · [Manual home](../README.md)

COYPU is a desktop application for railway track geometry analysis and train performance simulation.
You load the horizontal alignment of a line from a LandXML file (optionally together with the line speeds
from an XML TTP file), and COYPU:

- designs the cant (D) and the cant deficiency (I) of every element and computes the permissible speed for
  four speed profiles (**V100**, **V130**, **V150** and **VK** for tilting trains),
- can optionally optimise the alignment inside a lateral slew envelope (larger radii, longer transition
  curves),
- simulates the run of up to five trains in both directions, with stops, and reports running and travel
  times,
- compares many variants in one batch run and exports reports, LandXML and a `.coypu` project file.

The name COYPU stands for *Cant Optimizer for Yielding of Potential and Utilization*. The full name of this
application is **COYPU Speed**. The interface is available in English, Czech and German (**Look** › **Language**,
at the right end of the ribbon). The screenshots in this manual show the English interface.

## Where COYPU sits in the COYPU family

1. **COYPU Feeder** turns OpenStreetMap railway lines into LandXML 1.2 alignments. COYPU opens such files
   like any other LandXML file, and the **Feeder** button on the **Project** tab opens the COYPU Feeder project
   page in your web browser.
2. **COYPU** (this application) designs the cant, computes the speed profiles, simulates the runs and saves
   everything in a `.coypu` project.
3. **COYPU Karto** draws travel-time maps from `.coypu` projects. Every `.coypu` file that COYPU saves
   contains a dataset prepared for it (`karto/dataset.json`, see [File formats](10-file-formats.md)).
4. **COYPU Builder** (3D modelling, kinematic playback, BIM) is a separate tool in early development.

## Contents

1. [Installation](01-installation.md) – system requirements, download, first start, settings, update, uninstall
2. [Quick start](02-quick-start.md) – from an empty window to a first travel time
3. [Main window, loading data and the map](03-loading-and-map.md) – ribbon, steps of the work, track sheet, LandXML and XML TTP import, map
4. [Cant design and speed profiles](04-cant-design.md) – limits, design approach, design and as-built calculation, geometry report
5. [Alignment optimisation](05-optimisation.md) – limit of the lateral shift, what can be changed, overview of the shifts
6. [Vehicles, stops and timetable margins](06-vehicles-and-stops.md) – vehicles and their catalogue, stopping patterns Os / Sp / Ex, margins
7. [Calculation of the run, charts and running times](07-simulation.md) – calculation of the run, run charts, line statistics, scenario matrix, run reports
8. [Batch calculation and comparison of variants](08-batch.md) – choice of the variants, presets, comparison, ZIP export
9. [Projects, exports and settings](09-projects-and-exports.md) – `.coypu` projects, backups, LandXML export, presets, shortcuts, look of the application
10. [File formats](10-file-formats.md) – every file COYPU reads or writes
11. [Troubleshooting and FAQ](11-troubleshooting.md) – error messages and common problems

The in-application help (**Help** button on the **Project** tab, or <kbd>F1</kbd>) shows the technical README
of the application with a search field.

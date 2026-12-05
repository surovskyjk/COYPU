# 11 Troubleshooting and FAQ

[Contents](index.md) · Previous: [File formats](10-file-formats.md)

## Starting COYPU

**Windows refuses to start `COYPU.exe`.**
The build is not code-signed. In the SmartScreen window click **More info** and then **Run anyway** (see
[Installation](01-installation.md#first-start)).

**At the start COYPU asks *An unsaved recovery snapshot was found. Restore it?***
COYPU was not closed normally last time. Click **Yes** to load the snapshot and then save it, or **No** to
delete it (see [Recovery snapshots](09-projects-and-exports.md#recovery-snapshots)).

**The panels are in the wrong place or a panel is missing.**
Show the panel on the **View** tab, **Panels** group, or click **Reset** in the **Layout** group and confirm
with **Yes**.

## Map and loading

**The map stays grey.**
The map needs an internet connection. Everything else works without it.

**The alignment appears in the wrong place on the map, or not at all.**
The coordinate system of the file does not match the input EPSG code. Set it in **Settings** › **Configuration**
› **Map** (**Input EPSG coordinate system of LandXML**, default `EPSG:5514`) and load the file again.

**The CARTO basemaps are missing from the list.**
They are offered only when a CARTO API key is entered in **Map Settings**.

**A LandXML file loads, but the cant or the vertical profile is flat.**
The file has no `CantStation` elements (COYPU uses zero cant) or no `PVI` points (COYPU uses a level track). See
[File formats](10-file-formats.md#landxml).

**The *Check the seam* window opens when I append a file.**
The new file overlaps the alignment, leaves a gap or does not meet it at the seam. Check it with **Show on map**,
then choose **Trim and append** (or **Append**) or **Cancel** (see
[Appending further LandXML files](03-loading-and-map.md#appending-further-landxml-files)).

## Cant design

**No speed is higher than 120 km/h.**
The solver starts at the **Initial Speed v_init [km/h]:** (120 by default) and only goes down from there. Raise
it in **Track Geometry Settings** and calculate again (see [Cant design](04-cant-design.md#how-the-calculation-works)).

***The cant design did not converge for …***
The solver did not reach a stable speed within its budget for the listed profiles; the values are provisional.
Raise the iteration step or lower the initial speed and run the calculation again.

**As built is greyed out.**
An alignment optimisation is active. The installed cant belongs to the imported geometry. Click **Clear opt.**
to return to the imported alignment, or use **Design**.

***No data available. Calculate values first.***
The command needs an alignment or a calculation result. Load an alignment and click **Design** first.

**The optimisation says *No element was modified*.**
No curve group could be improved within the limits. The message lists the reasons, for example *Straight
shorter than L_min* or *No feasible improvement within d_max*. Raise **d_max** or lower **L_min**, or check
which pattern modes are switched on (see [Which curves are optimised](05-optimisation.md#which-curves-are-optimised)).

## Simulation

***Vehicle 1: Vehicle is not certified for the active speed profile***
The vehicle's **Max cant deficiency I [mm]:** is below the cant deficiency of the active speed profile. Choose a
lower profile in the **Speed profile** list, or change the vehicle (see
[Speed profiles and vehicle certification](07-simulation.md#speed-profiles-and-vehicle-certification)).

**A speed profile is greyed out in the list.**
It has no data yet (design the cant first; **TTP Speed Limits** needs an XML TTP file), or no vehicle is
certified for it. The tooltip gives the reason.

***The selected design profile permits no speed on part of the line…***
Some elements are limited to 0 km/h in that profile, so the train could never pass. Look for them in the
geometry report or the speed plot, and check the norm limits and the design approach.

***Train length is greater than the total section length!***
The vehicle is longer than the simulated line. Check **Length [m]** in **Vehicle Settings**.

***No alignment or speed profile data to simulate against***
Load an alignment and design the cant (or load an XML TTP file) before you run the simulation.

***Wait for the running calculation to finish***
A simulation, an optimisation, a scenario matrix or a batch is still running. Wait until it ends (or cancel the
scenario matrix with **Cancel matrix** in the status bar) and try again.

**The simulation ignores some stops.**
The train stops only at the stops of the active stopping pattern. Check the ticks in the **Os**, **Sp** and
**Ex** columns of **Stops Settings** and the **Active stopping pattern:**. A pattern needs at least two stops.

**The scenario matrix panel says *These results are out of date…***
The stops, vehicles, speed profiles or the alignment have changed since the matrix was computed. Click
**Re-run**.

**A ribbon button suddenly shows a different caption, for example *Calculate train speed* instead of *Run
simulation*.**
Some buttons show their full name after their state has changed. It is the same command.

## Vehicles

**My vehicle file does not appear in the catalog.**
The file must have the extension `.csv` and be in the `vehicles` folder next to `COYPU.exe`. Click **Rescan** in
the **Vehicle Catalog** or restart COYPU. If the name is missing in the file, the vehicle is listed under the file
name. See [Vehicle CSV](10-file-formats.md#vehicle-csv).

**Load baseline trio reports a missing vehicle.**
One of the three catalog vehicles is not in the `vehicles` folder (for example because a file was renamed). That
slot is left unchanged.

## Batch

**Run in the Batch Processing dialog shows a message instead of starting the batch.**
The message, and the line at the bottom left of the dialog, say what is missing or wrong, for example *Add at
least one LandXML file*, *Add at least one stopping pattern*, *Add at least one design approach* or *Sweep step
must be greater than zero*. Correct it and click **Run** again.

**The dashboard shows `-` for the achieved speed and `--:--` for the travel time.**
These figures are those of vehicle 1, and vehicle 1 is not certified for the batch **Design profile**. Choose a
lower design profile in the **Output** tab, or put a certified vehicle into slot 1 (see
[Variant comparison dashboard](08-batch.md#variant-comparison-dashboard)).

**The batch results are gone after a restart.**
Batch results are not saved in the project. Export them with **Export ZIP** before you close COYPU.

## Projects

***project format version … is newer than supported version …***
The project was saved by a newer COYPU. Update COYPU (see [Installation](01-installation.md#update)).

***The Karto dataset could not be built, the project was saved without it***
The project itself is saved completely; only the `karto/dataset.json` entry is missing. Save again after the
alignment and the stops are complete.

**The Shortcuts dialog refuses OK with *Duplicate alias…* or *Duplicate shortcut…*.**
Two commands have the same alias or the same key combination. Change one of them.

**How do I reset all settings?**
Close COYPU, delete the `config` folder next to `COYPU.exe` and the registry key
`HKEY_CURRENT_USER\Software\COYPU\COYPU` (see
[Where settings and data live](01-installation.md#where-settings-and-data-live)).

---

[Contents](index.md) · Previous: [File formats](10-file-formats.md)

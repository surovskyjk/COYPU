# 11 Troubleshooting and FAQ

[Contents](index.md) · Previous: [File formats](10-file-formats.md)

## Starting COYPU

**Windows refuses to start `COYPU.exe`.**
The build is not code-signed. In the SmartScreen window click **More info** and then **Run anyway** (see
[Installation](01-installation.md#first-start)).

**At the start COYPU asks *A backup of an unsaved project was found. Do you want to restore it?***
COYPU was not closed normally last time. Click **Yes** to load the backup and then save it, or **No** to
delete it (see [Backups of unsaved work](09-projects-and-exports.md#backups-of-unsaved-work)).

**The panels are in the wrong place or a panel is missing.**
Show the panel with **View** › **Panels**, or click **Default layout** on the same tab and confirm with **Yes**.

**A file cannot be read or saved.**
The message says what to do: **Choose another file…**, **Save elsewhere…** or **Try again**. **Details** shows the
technical reason. The data that was loaded before stays as it was.

## Map and loading

**The map stays grey.**
The map needs an internet connection. Everything else works without it.

**The alignment appears in the wrong place on the map, or not at all.**
The coordinate system of the file does not match the input EPSG code. Set it in **View** › **Map…**
(**Coordinate system of the LandXML file (EPSG)**, default `EPSG:5514`) and load the file again.

**The CARTO maps are missing from the list.**
They are offered only when a CARTO key is entered in **Map settings**.

**A LandXML file loads, but the cant or the vertical profile is flat.**
The file has no `CantStation` elements (COYPU uses zero cant) or no `PVI` points (COYPU uses a level track). See
[File formats](10-file-formats.md#landxml).

**The *Check the seam* window opens when I append a file.**
The new file overlaps the alignment, leaves a gap or does not meet it at the seam. Check it with **Show on map**,
then choose **Trim and append** (or **Append**) or **Cancel** (see
[Appending further LandXML files](03-loading-and-map.md#appending-further-landxml-files)).

## Cant design

**No speed is higher than 120 km/h.**
The calculation starts at the **Initial trial speed [km/h]** (120 by default) and only goes down from there. Raise
it in **Geometry** › **Limits…** and calculate again (see [Cant design](04-cant-design.md#how-the-calculation-works)).

***The design for … is only provisional.***
The calculation did not reach a stable speed for the listed profiles. Raise the **Speed reduction step** or lower the
**Initial trial speed** and calculate again.

**Assess as-built is greyed out.**
An alignment optimisation is active. The as-built cant belongs to the original alignment. Click **Original axis**
to return to it, or use **Design cant**.

**The numbers are grey and the panel says *Changed after the calculation*.**
The result is out of date, because its input has changed. Click **Calculate again**. Until then it cannot be exported.

***There are no results yet. Run the calculation first.***
The command needs an alignment or a calculation result. Load an alignment and click **Design cant** first.

**The optimisation says *No element was changed*.**
No curve group could be improved within the limits. The message lists the reasons, for example *The straight is shorter
than L min* or *No improvement is possible within d max*. Raise **Maximum lateral shift d max [m]** or lower **Minimum
element length L min [m]**, or check what may change in each group (see
[Which curves are optimised](05-optimisation.md#which-curves-are-optimised)).

## Simulation

***The vehicle is not approved for the selected speeds***
The vehicle's **Maximum cant deficiency I [mm]** is below the cant deficiency of the active speed profile. Choose a
lower profile in the **Speed profile** list, or change the vehicle (see
[Speed profiles and approval of vehicles](07-simulation.md#speed-profiles-and-approval-of-vehicles)).

**A speed profile is greyed out in the list.**
It has no data yet (design the cant first; **Line speed from TTP** needs an XML TTP file), or no vehicle is approved for it. The tooltip gives the reason.

***The permitted speed is 0 km/h on part of the line…***
Some elements are limited to 0 km/h in that profile, so the train could never pass. Look for them in the
geometry report or in the row **Speed**, and check the limits and the design approach.

***The train is longer than the whole section.***
The vehicle is longer than the line. Check **Length [m]** in the **Vehicles** window.

***The alignment or the permitted speeds are missing…***
Load an alignment and design the cant (or load an XML TTP file) before you calculate the run.

***Wait until the running calculation finishes***
Only one calculation can run at a time. Wait until it ends, or end it with **Stop** in the status bar, and try again.

**The train does not stop at some stops.**
The train stops only at the stops of the active stopping pattern. Check the ticks in the **Os**, **Sp** and
**Ex** columns of the **Stops** window and the **Active stopping pattern**. A pattern needs at least two stops.

**The scenario matrix panel says *Out of date…***
The stops, vehicles, speed profiles or the alignment have changed since the matrix was computed. Click
**Calculate again…**.

## Vehicles

**My vehicle file does not appear in the catalogue.**
The file must have the extension `.csv` and be in the `vehicles` folder next to `COYPU.exe`. Click **Reload
folder** in the **Vehicle catalogue** window or restart COYPU. If the name is missing in the file, the vehicle is listed under the file
name. See [Vehicle CSV](10-file-formats.md#vehicle-csv).

**Load the three basic vehicles reports a missing vehicle.**
One of the three vehicles of the catalogue is not in the `vehicles` folder (for example because a file was renamed). That
vehicle of the project is left unchanged.

## Batch

**Calculate variants shows a message instead of starting.**
The message says what is missing or wrong, for example *Add at least one LandXML file*, *Add at least one stopping
pattern*, *Add at least one design approach* or *The step must be greater than 0*. Correct it and click **Calculate
variants** again.

**The comparison shows `-` for the run speed and `--:--` for the running time.**
These figures are those of vehicle 1, and vehicle 1 is not approved for the **Permitted speeds** of the batch. Choose a
lower profile in the part **Output**, or put an approved vehicle in the first place (see
[Comparison of variants](08-batch.md#comparison-of-variants)).

**The batch results are gone after a restart.**
Batch results are not saved in the project. Export them with **Export ZIP…** before you close COYPU.

## Projects

***project format version … is newer than supported version …***
The project was saved by a newer COYPU. Update COYPU (see [Installation](01-installation.md#update)).

***The project is saved, but without the data for COYPU Karto***
The project itself is saved completely; only the `karto/dataset.json` entry is missing. Save again after the
alignment and the stops are complete.

**The window Keyboard shortcuts stays open and says that something is used twice.**
Two commands have the same typed command or the same key combination. Change one of them.

**How do I reset all settings?**
Close COYPU, delete the `config` folder next to `COYPU.exe` and the registry key
`HKEY_CURRENT_USER\Software\COYPU\COYPU` (see
[Where settings and data live](01-installation.md#where-settings-and-data-live)).

---

[Contents](index.md) · Previous: [File formats](10-file-formats.md)

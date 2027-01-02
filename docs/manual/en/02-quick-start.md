# 2 Quick start

[Contents](index.md) · Previous: [Installation](01-installation.md) · Next: [Main window, loading data and the map](03-loading-and-map.md)

This chapter takes you once through the whole chain: load an alignment, design the cant, set up the trains
and the stops, run the simulation, read the travel time and save the project. You need one LandXML file with
a horizontal alignment, for example a line exported by COYPU Feeder. The screenshots use an 18.2 km single
line exported by COYPU Feeder (a fitted OpenStreetMap geometry, not a surveyed alignment).

## Before you start: the coordinate system

COYPU does not read the coordinate system from the LandXML file. It uses the code set in **Map settings**,
which is **EPSG:5514** (S-JTSK / Křovák, used in the Czech Republic) unless you change it.

1. If your file uses another coordinate system, open the **View** tab and click **Map…**.
2. Type the EPSG code into **Coordinate system of the LandXML file (EPSG)** (for example `EPSG:5514`).
3. Click **Apply map settings**.

## Step by step

The steps of the work are listed on the left under **Workflow**. Each step shows its result and gets a tick when it
is done, and a click on a step starts it. The same commands are on the ribbon.

1. Start COYPU. A new, empty project is open.
2. Click **Load LandXML…** in the middle of the empty sheet (or press <kbd>Ctrl</kbd>+<kbd>L</kbd>).
3. Select your LandXML file and open it. If the file contains several alignments, choose one in the **Select
   alignment** window and click **Load alignment**.
4. Check the result: the alignment is drawn on the map, and under it the sheet shows the horizontal alignment with
   the radii and the vertical alignment. The step **Geometry** shows the number of elements.
5. Open the **Geometry** tab and click **Design cant** (or press <kbd>Ctrl</kbd>+<kbd>G</kbd>). COYPU designs the
   cant and computes the permitted speeds V100, V130, V150 and VK. The status bar says *Cant and speeds calculated*.
6. Click the step **Vehicle** on the left, or **Vehicles…** on the **Simulation** tab.
7. Select a vehicle in the **Catalogue** list and click **Replace shown**, or click **Load the three basic
   vehicles** and confirm. Click **Apply vehicles**.
8. Click the step **Stops** on the left, or **Stops…** on the **Simulation** tab.
9. Click **Add row** for every stop and type its **Stop name** and **Chainage [km]**, or click **Import from CSV…**
   to load a stops file. You need at least two stops. Click **Apply stops**.
10. On the **Simulation** tab, choose the **Speed profile**. In the example it is **V130**, because one of the three
    vehicles is approved only up to this profile. Then click **Calculate run** (or press
    <kbd>Ctrl</kbd>+<kbd>R</kbd>). The status bar shows the progress and, at the end, *Run calculated* with the list
    of the calculated speed profiles.
11. Read the result: the run is drawn in the **Speed** row of the sheet, and the panel **Run** on the right shows the
    **Running time** and the **Highest speed**. **Detailed statistics** under it also gives the **Running time, first
    to last stop** and the **Running time by the timetable** with the margins.
12. On the **Project** tab, click **Save** (or press <kbd>Ctrl</kbd>+<kbd>S</kbd>), choose a folder and a file name
    and save. The project is written as one `.coypu` file.

![Result of the calculation: the run of three vehicles under the permitted speed V130, stops on the sheet and on the map](../img/02-quick-start-result.png)

An orange message on the right marks something to check. *The vehicle is not approved for the selected speeds* means
that the permitted cant deficiency of the vehicle is lower than the one the active speed profile was designed for.
Choose a lower profile in the **Speed profile** list on the **Simulation** tab; see
[Calculation of the run](07-simulation.md#speed-profiles-and-approval-of-vehicles).

## What next

- Refine the cant design limits: [Cant design and speed profiles](04-cant-design.md).
- Add line speeds from an XML TTP file: [Main window, loading data and the map](03-loading-and-map.md#loading-line-speeds-from-xml-ttp).
- Compare stopping patterns and vehicles at once: [Scenario matrix](07-simulation.md#scenario-matrix).

---

[Contents](index.md) · Previous: [Installation](01-installation.md) · Next: [Main window, loading data and the map](03-loading-and-map.md)

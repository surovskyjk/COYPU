# 2 Quick start

[Contents](index.md) · Previous: [Installation](01-installation.md) · Next: [Main window, loading data and the map](03-loading-and-map.md)

This chapter takes you once through the whole chain: load an alignment, design the cant, set up the trains
and the stops, run the simulation, read the travel time and save the project. You need one LandXML file with
a horizontal alignment, for example a line exported by COYPU Feeder. The screenshots use an 18.2 km single
line exported by COYPU Feeder (a fitted OpenStreetMap geometry, not a surveyed alignment).

## Before you start: the coordinate system

COYPU does not read the coordinate system from the LandXML file. It uses the code set in **Map Settings**,
which is **EPSG:5514** (S-JTSK / Křovák, used in the Czech Republic) unless you change it.

1. If your file uses another coordinate system, open the **Settings** tab and click **Map** in the
   **Configuration** group.
2. Type the EPSG code into **Input EPSG coordinate system of LandXML** (for example `EPSG:5514`).
3. Click **OK**.

## Step by step

1. Start COYPU. A new, empty project is open (*Untitled.coypu* in the window title).
2. On the **Project** tab, click **LandXML** in the **Open** group (or press <kbd>Ctrl</kbd>+<kbd>L</kbd>).
3. Select your LandXML file and click **Open**. If the file contains several alignments, choose one in the
   **Select Alignment** dialog and click **OK**.
4. Check the result: the alignment is drawn on the map, the curvature appears in the **Track geometry and
   speed profile** panel and the vertical profile in **Plots - Profile**. Step **1. Load LandXML** in the
   **Workflow** panel turns green.
5. Open the **Geometry** tab and click **Design** in the **Calculate** group (or press
   <kbd>Ctrl</kbd>+<kbd>G</kbd>). COYPU designs the cant and computes the permissible speeds of the profiles
   V100, V130, V150 and VK. The status bar says *Engine: Geometry calculated*.
6. Open the **Simulation** tab and click **Vehicles** in the **Configuration** group.
7. In the **Vehicle Settings** dialog, choose a vehicle from the **Catalog** list on the **Vehicle 1** tab,
   or click **Load baseline trio** and confirm with **Yes** to get three typical vehicles. Click **OK**.
8. Click **Stops** in the **Configuration** group.
9. In the **Stops Settings** dialog, click **Add Row** for every stop and type its **Stop Name** and
   **Stationing [km]**, or click **Import from CSV** to load a stops file. You need at least two stops.
   Click **OK**.
10. Click **Run simulation** in the **Calculate** group (or press <kbd>Ctrl</kbd>+<kbd>R</kbd>). A progress
    bar appears in the status bar. When it disappears, the status bar says *Simulation finished* with the
    list of evaluated speed profiles.
11. Click the **Track Statistics** tab in the right-hand panel area. Choose a vehicle in the **Vehicle** list:
    the cards show the **Total travel time**, the **Origin → Destination** time and the **Scheduled O→D**
    time with timetable margins.
12. On the **Project** tab, click **Save** (or press <kbd>Ctrl</kbd>+<kbd>S</kbd>), choose a folder and a file
    name and click **Save**. The project is written as one `.coypu` file.

![Simulation results: speed profile of three vehicles over the permissible speed V150, stops shown in the plots and on the map](../img/02-quick-start-result.png)

If a message box says that a vehicle *is not certified for the active speed profile*, that vehicle's
permitted cant deficiency is lower than the one the active speed profile was designed for. Choose a lower
profile (for example **V130 [km/h]**) in the **Speed profile** list on the **Simulation** tab; see
[Run simulation](07-simulation.md#speed-profiles-and-vehicle-certification).

## What next

- Refine the cant design limits: [Cant design and speed profiles](04-cant-design.md).
- Add line speeds from an XML TTP file: [Main window, loading data and the map](03-loading-and-map.md#loading-line-speeds-from-xml-ttp).
- Compare stopping patterns and vehicles at once: [Scenario matrix](07-simulation.md#scenario-matrix).

---

[Contents](index.md) · Previous: [Installation](01-installation.md) · Next: [Main window, loading data and the map](03-loading-and-map.md)

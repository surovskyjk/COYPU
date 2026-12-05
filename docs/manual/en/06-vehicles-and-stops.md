# 6 Vehicles, stops and timetable margins

[Contents](index.md) · Previous: [Alignment optimisation](05-optimisation.md) · Next: [Run simulation, plots and travel times](07-simulation.md)

Before a run can be simulated, COYPU needs the trains (up to five vehicles) and the stops. Both are set on the
**Simulation** tab, **Configuration** group, and both are saved in the project.

| Button | Dialog | Shortcut |
|---|---|---|
| **Vehicles** | **Vehicle Settings** | – |
| **Catalog** | **Vehicle Catalog** | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| **Stops** | **Stops Settings** | – |
| **Timetable margins** | **Timetable margins** | – |
| **m/s m** / **km/h km** | switches the units of speeds and distances in the plots, statistics and reports between m/s and m (default) and km/h and km; the button shows the active units | – |

**Vehicles**, **Stops** and **Timetable margins** are also on the **Settings** tab, **Configuration** group.

## Vehicle settings

1. Click **Vehicles** (or step **4. Trains** in the **Workflow** panel). The **Vehicle Settings** dialog opens.
2. Set **Number of vehicles:** (1 to 5). Every vehicle has its own tab **Vehicle 1**, **Vehicle 2**, … A new tab
   starts as a copy of the last one.
3. On each tab, choose a vehicle in the **Catalog:** list, or keep **-- Manual --** and type the values.
4. Click **OK**. Step **4. Trains** in the **Workflow** panel turns green.

![Vehicle Settings dialog with three vehicles after Load baseline trio](../img/06-vehicle-settings.png)

**Load baseline trio** sets exactly three vehicles from the catalog: **DMU BR 650 (CD 840)**, **Generic BEMU**
and **Expres (230 km/h)**. Because it overwrites vehicles 1 to 3 and removes any further ones, it asks for
confirmation first. A name that is missing from the catalog is reported and that vehicle is left unchanged.

**Browse catalog...** opens the **Vehicle Catalog** (see below) and assigns the chosen vehicle to the tab that
is open.

### Fields of a vehicle tab

| Field | Meaning |
|---|---|
| **Catalog:** | Vehicle from the catalog, or **-- Manual --**. Choosing a catalog vehicle fills all fields. |
| **Vehicle name:** | Name used in plots, statistics, reports and the scenario matrix. |
| **Max Train Speed [km/h]** | Highest speed of the vehicle. |
| **Mass [t]** | Mass of the train. |
| **Length [m]** | Train length. A speed restriction applies until the whole train has passed it. |
| **Braking Deceleration [m/s2]:** | Constant deceleration of the simplified braking model, resistances included. |
| **Initial Speed [km/h]**, **Final Speed [km/h]** | Speed at the start and at the end of the simulated line (0 = standing start and stop). |
| **Max cant deficiency I [mm]:** | Highest cant deficiency the vehicle is certified for. It decides which speed profiles the vehicle may run on (see [Speed profiles and vehicle certification](07-simulation.md#speed-profiles-and-vehicle-certification)). |
| **Speed Profile** | **Follow active speed profile** (default), **Manual Speed Limits** (the table from **Geometry** › **Speeds**) or **Unlimited Speed**. |
| **Forward label (rising chainage):**, **Reverse label (falling chainage):** | Optional names of the two directions. Left empty, they read *origin stop → destination stop*. |

**Import vehicle from CSV** and **Export vehicle to CSV** read and write one vehicle in the vehicle CSV format
(see [File formats](10-file-formats.md#vehicle-csv)).

The collapsible section **Tractive effort curve F(v)** plots the tractive effort of the vehicle over the
speed. **Advanced (coefficients)** shows the tables behind it:

- **Vehicle Resistance** – coefficients **Coefficient A**, **Coefficient B** and **Coefficient C** of the
  specific running resistance o = A + B·v + C·v² [N/kN], v in km/h,
- **Vehicle Traction** – speed bands (**V_from [km/h]**, **V_to [km/h]**) with the coefficients of the
  tractive effort F = b0 + b1·v + b2·v² [kN],
- **Vehicle Parameters** – **Rotation Mass Coefficient**, **Vehicle Weight** [t] and **Train Length [m]**.

### Vehicle catalog

The catalog lists every vehicle CSV file in the `vehicles` folder. The release contains four vehicles:

| Vehicle | Max speed | Mass | Length | Max cant deficiency |
|---|---|---|---|---|
| **DMU BR 650 (CD 840)** | 120 km/h | 48.5 t | 25.5 m | 130 mm |
| **DMU CD 810** | 80 km/h | 27.3 t | 14 m | 150 mm |
| **Expres (230 km/h)** | 230 km/h | 400 t | 200 m | 150 mm |
| **Generic BEMU** | 160 km/h | 113.5 t | 52.9 m | 150 mm |

All four use a braking deceleration of 0.45 m/s².

To add your own vehicle, place its CSV file in the `vehicles` folder next to `COYPU.exe` (create the folder if
it does not exist). A file with the same name as a bundled one replaces it. The catalog is read at start; click
**Rescan** in the **Vehicle Catalog** to read the folder again without restarting.

1. Click **Catalog** on the **Simulation** tab (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>), or **Browse
   catalog...** in **Vehicle Settings**.
2. Select a vehicle in the list on the left. The cards show **Max Train Speed [km/h]**, **Mass [t]**,
   **Length [m]**, **Braking Deceleration [m/s2]:** and **Peak tractive force [kN]**, and the plot shows the
   tractive effort curve.
3. When the catalog was opened from **Vehicle Settings**, click **Assign to active vehicle** to use the
   selected vehicle on the open tab. Opened from the ribbon, the catalog is for browsing only.

![Vehicle Catalog with the tractive effort curve of the selected vehicle](../img/06-vehicle-catalog.png)

## Stops and stopping patterns

COYPU simulates the run with stops. Every stop has a name, a chainage, a dwell time, optionally the
municipality and its population, and a tick for each of the three stopping patterns:

| Pattern | Caption | Which stops it contains |
|---|---|---|
| **Os** | **Os (local)** | Every stop by default. |
| **Sp** | **Sp (semi-fast)** | The two end stops and every stop whose population reaches the **Sp population threshold** (2000 by default), while **Automatic** is ticked. |
| **Ex** | **Ex (express)** | The two end stops plus the stops you tick yourself. |

The end stops are the stops with the lowest and the highest chainage. The active pattern is the one the
simulation, the map and the statistics use. A pattern needs at least two stops.

1. Click **Stops** (or step **3. Stations** in the **Workflow** panel). The **Stops Settings** dialog opens.
2. Click **Import from CSV** to load a stops file, or click **Add Row** for each stop and fill in **Stop Name**,
   **Stationing [km]** and **Dwell Time [s]**. **Remove Row** deletes the selected row.
3. Optional: fill in **Municipality** and **Population**; the Sp pattern follows the population.
4. Check the ticks in the **Os**, **Sp** and **Ex** columns. A tick you change by hand in **Sp** or **Ex** is a
   manual override: it is shown in italics (tooltip *Manual override*) and the automatic rule leaves it alone.
5. Choose the **Active stopping pattern:**. **Stops per pattern:** shows the counts, for example
   *Os 6 · Sp 2 · Ex 2*.
6. Click **OK**.

![Stops Settings dialog with six stops imported from a CSV file](../img/06-stops-settings.png)

Further controls:

- **Default Dwell Time [s]** (30 s by default) is the dwell time of new rows and of imported rows without one.
- **Sp population threshold:** and **Automatic** – untick **Automatic** to edit the Sp column only by hand.
- **Reset overrides** clears every manual Sp and Ex tick and applies the automatic rules again.
- **Export to CSV** writes the table in the stops CSV format (see [File formats](10-file-formats.md#stops-csv)).

If a pattern has fewer than two stops, **OK** asks *These patterns have fewer than 2 stops: … Save anyway?*.
**OK** without any change does nothing. When the stops or the active pattern change and a simulation already
exists, the simulation runs again.

The active pattern can also be switched with the **Stopping pattern** list on the **Simulation** tab, which
shows the number of stops of each pattern (for example *Os (local) (stops: 6)*).

Every stop gets a stable identifier (`s001`, `s002`, …) that does not change when you edit the row. When a CSV
is imported, rows that match an existing stop by name and by chainage within 1 m keep their identifier.

## Timetable margins

COYPU reports two travel times: the raw run time of the simulation and a scheduled time with recovery margins.
The margins are set per stopping pattern.

1. Click **Timetable margins** on the **Simulation** tab. The **Timetable margins** dialog opens.
2. For each pattern (**Os (local)**, **Sp (semi-fast)**, **Ex (express)**), set **Margin [%]** (default 5.00),
   **Margin [min/100 km]** and **Fixed margin [min]** (default 0.00).
3. Set the **Rounding step [min]:** (default 0.50) and **Rounding:** (**To the nearest step**, **Up** or
   **Down**).
4. Click **OK**.

![Timetable margins dialog with the default values](../img/06-timetable-margins.png)

As the dialog says, the percentage applies to the running time, the other margins to the whole journey; the
result is rounded once and split over the legs. For a journey with the running time R [s] (without dwells),
the length L [km] and the intermediate dwell time D [s]:

S = R · (1 + p/100) + 60 · (m · L/100 + F) + D

where p is **Margin [%]**, m is **Margin [min/100 km]** and F is **Fixed margin [min]**. S is rounded once to the
rounding step. Every leg between two stops is then given a whole number of steps and is never scheduled shorter
than its raw running time. If the rounded legs do not fit into the rounded journey time, the journey time is
raised to their sum. Scheduled times are calculated from the stored raw times, so changing a margin needs no new
simulation.

---

[Contents](index.md) · Previous: [Alignment optimisation](05-optimisation.md) · Next: [Run simulation, plots and travel times](07-simulation.md)

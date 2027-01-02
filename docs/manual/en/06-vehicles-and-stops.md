# 6 Vehicles, stops and timetable margins

[Contents](index.md) · Previous: [Alignment optimisation](05-optimisation.md) · Next: [Calculation of the run, charts and running times](07-simulation.md)

Before a run can be calculated, COYPU needs the trains (up to five vehicles) and the stops. Both are set on the
**Simulation** tab or with the steps **Vehicle** and **Stops** on the left, and both are saved in the project.

| Button | Window | Shortcut |
|---|---|---|
| **Vehicles…** | **Vehicles** | – |
| **Catalogue…** | **Vehicle catalogue** | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> |
| **Stops…** | **Stops** | – |
| **Margins…** | **Timetable margins** | – |

The units of speeds and distances in the charts, statistics and reports are chosen in **Look** › **Units**: km/h and km
(default) or m/s and m.

## Vehicles

The **Vehicles** window lists the vehicles of the project on the left, under **In the project**, and the **Catalogue**
below them. The values and the chart of the selected vehicle are on the right.

1. Click **Vehicles…** or the step **Vehicle**.
2. To add a vehicle, select it in the **Catalogue** and click **Add**. **Find a vehicle** filters the list.
   **Replace shown** gives the values of the selected catalogue vehicle to the shown vehicle of the project.
3. **Copy** adds a copy of the shown vehicle, **Remove** removes the shown vehicle. A project has one to five vehicles.
4. Change the values on the right where necessary.
5. Click **Apply vehicles**.

![Window Vehicles with the three basic vehicles](../img/06-vehicle-settings.png)

**Load the three basic vehicles** sets exactly three vehicles from the catalogue: **DMU BR 650 (CD 840)**, **Generic
BEMU** and **Expres (230 km/h)**. Because it overwrites vehicles 1 to 3 and removes any further ones, it asks for
confirmation first. A name that is missing from the catalogue is reported and that vehicle is left unchanged.

A value that is not a number is marked in red with a message under it, and the window stays open until it is corrected.

### Values of a vehicle

| Field | Meaning |
|---|---|
| **Vehicle name** | Name used in the charts, statistics, reports and the scenario matrix. |
| **Maximum train speed [km/h]** | Highest speed of the vehicle. |
| **Mass [t]** | Mass of the train. |
| **Length [m]** | Train length. A speed restriction applies until the whole train has passed it. |
| **Braking deceleration [m/s²]** | Constant deceleration of the simplified braking model, resistances included. At least 0.01 m/s². |
| **Initial speed [km/h]**, **Final speed [km/h]** | Speed at the start and at the end of the simulated line (0 = standing start and stop). |
| **Maximum cant deficiency I [mm]** | Highest cant deficiency the vehicle is approved for. It decides which speed profiles the vehicle may run on (see [Speed profiles and approval of vehicles](07-simulation.md#speed-profiles-and-approval-of-vehicles)). |
| **Permitted speeds for the run** | **As selected on the Simulation tab** (default), **Manual speeds** (the table from **Geometry** › **Manual speeds…**) or **Unlimited**. In the section **Permitted speeds and names of runs**. |
| **Name of the run along the chainage**, **Name of the run against the chainage** | Optional names of the two directions. Left empty, they read *origin stop → destination stop*. |

**Import vehicle from CSV…** and **Export vehicle to CSV…** read and write one vehicle in the vehicle CSV format
(see [File formats](10-file-formats.md#vehicle-csv)).

The chart shows the tractive force of the vehicle over the speed. **Resistance and traction coefficients** opens the tables behind it:

- **Vehicle resistance** – coefficients **Coefficient A**, **Coefficient B** and **Coefficient C** of the
  specific running resistance o = A + B·v + C·v² [N/kN], v in km/h,
- **Vehicle traction** – speed bands (**V from [km/h]**, **V to [km/h]**) with the coefficients of the
  tractive effort F = b0 + b1·v + b2·v² [kN],
- **Vehicle parameters** – **Rotating mass factor**, **Mass [t]** and **Train length [m]**.

### Vehicle catalogue

The catalogue lists every vehicle CSV file in the `vehicles` folder. The release contains four vehicles:

| Vehicle | Max speed | Mass | Length | Max cant deficiency |
|---|---|---|---|---|
| **DMU BR 650 (CD 840)** | 120 km/h | 48.5 t | 25.5 m | 130 mm |
| **DMU CD 810** | 80 km/h | 27.3 t | 14 m | 150 mm |
| **Expres (230 km/h)** | 230 km/h | 400 t | 200 m | 150 mm |
| **Generic BEMU** | 160 km/h | 113.5 t | 52.9 m | 150 mm |

All four use a braking deceleration of 0.45 m/s².

To add your own vehicle, place its CSV file in the `vehicles` folder next to `COYPU.exe` (create the folder if
it does not exist). A file with the same name as a bundled one replaces it. The catalogue is read at start; click **Reload folder** in the **Vehicle catalogue** window to read the folder
again without restarting.

**Catalogue…** on the **Simulation** tab (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>) is for browsing only. Select a
vehicle in the list on the left: the cards show its main values and the chart its tractive force. To use a vehicle in
the project, open **Vehicles…**.

![Window Vehicle catalogue with the tractive force of the selected vehicle](../img/06-vehicle-catalog.png)

## Stops and stopping patterns

COYPU simulates the run with stops. Every stop has a name, a chainage, a dwell time, optionally the
municipality and its population, and a tick for each of the three stopping patterns:

| Pattern | Caption | Which stops it contains |
|---|---|---|
| **Os** | **Os (local)** | Every stop by default. |
| **Sp** | **Sp (semi-fast)** | The two end stops and every stop whose population reaches the value **Population for Sp from** (2000 by default), while **Automatic** is ticked. |
| **Ex** | **Ex (express)** | The two end stops plus the stops you tick yourself. |

The end stops are the stops with the lowest and the highest chainage. The active pattern is the one the
simulation, the map and the statistics use. A pattern needs at least two stops.

1. Click **Stops…** or the step **Stops**. The **Stops** window opens.
2. Click **Import from CSV…** to load a stops file, or click **Add row** for each stop and fill in **Stop name**,
   **Chainage [km]** and **Dwell time [s]**. **Remove row** deletes the selected row.
3. Optional: fill in **Municipality** and **Population**; the Sp pattern follows the population.
4. Check the ticks in the **Os**, **Sp** and **Ex** columns. A tick you change by hand in **Sp** or **Ex** is a
   manual override: it is shown in italics (tooltip *Changed by hand*) and the automatic rule leaves it alone.
5. Choose the **Active stopping pattern**. **Stops per pattern** shows the counts, for example
   *Os 6 · Sp 2 · Ex 2*.
6. Click **Apply stops**.

![Window Stops with six stops](../img/06-stops-settings.png)

Further controls:

- **Default dwell time [s]** (30 s by default) is the dwell time of new rows and of imported rows without one.
- **Population for Sp from** and **Automatic** – untick **Automatic** to edit the Sp column only by hand.
- **Discard manual changes** clears every manual Sp and Ex tick and applies the automatic rules again.
- **Export to CSV…** writes the table in the stops CSV format (see [File formats](10-file-formats.md#stops-csv)).

A chainage or a dwell time that is not a number is marked in red, a message under the table names the row, and the
window stays open until it is corrected.

If a pattern has fewer than two stops, COYPU asks *These patterns have fewer than 2 stops: … Do you want to save them
anyway?*. **Apply stops** without any change does nothing. When the stops or the active pattern change and a run is
already calculated, the run is calculated again.

The active pattern can also be switched with the **Stopping pattern** list on the **Simulation** tab, which shows the number of stops of each pattern (for example *Os, 6 stops*).

Every stop gets a stable identifier (`s001`, `s002`, …) that does not change when you edit the row. When a CSV
is imported, rows that match an existing stop by name and by chainage within 1 m keep their identifier.

## Timetable margins

COYPU reports two travel times: the raw run time of the simulation and a scheduled time with recovery margins.
The margins are set per stopping pattern.

1. Click **Margins…** on the **Simulation** tab. The **Timetable margins** window opens.
2. For each pattern (**Os (local)**, **Sp (semi-fast)**, **Ex (express)**), set **Margin [%]** (default 5.00),
   **Margin [min/100 km]** and **Fixed margin [min]** (default 0.00).
3. Set the **Rounding step [min]** (default 0.50) and **Rounding** (**To the nearest step**, **Up** or
   **Down**).
4. Click **Apply margins**.

![Window Timetable margins with the default values](../img/06-timetable-margins.png)

As the window says, the percentage applies to the running time, the other margins to the whole journey; the
result is rounded once and split over the legs. For a journey with the running time R [s] (without dwells),
the length L [km] and the intermediate dwell time D [s]:

S = R · (1 + p/100) + 60 · (m · L/100 + F) + D

where p is **Margin [%]**, m is **Margin [min/100 km]** and F is **Fixed margin [min]**. S is rounded once to the
rounding step. Every leg between two stops is then given a whole number of steps and is never scheduled shorter
than its raw running time. If the rounded legs do not fit into the rounded journey time, the journey time is
raised to their sum. Scheduled times are calculated from the stored raw times, so changing a margin needs no new
simulation.

---

[Contents](index.md) · Previous: [Alignment optimisation](05-optimisation.md) · Next: [Calculation of the run, charts and running times](07-simulation.md)

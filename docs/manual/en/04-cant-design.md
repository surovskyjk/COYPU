# 4 Cant design and speed profiles

[Contents](index.md) · Previous: [Main window, loading data and the map](03-loading-and-map.md) · Next: [Alignment optimisation](05-optimisation.md)

Once an alignment is loaded, COYPU designs the cant D of every element and derives the cant deficiency I and
the permissible speed. All commands of this chapter are on the **Geometry** tab of the ribbon.

![Geometry tab of the ribbon](../img/04-ribbon-geometry.png)

| Button | What it does |
|---|---|
| **Design cant** | Designs the cant and calculates the speeds (<kbd>Ctrl</kbd>+<kbd>G</kbd>). |
| **Assess as-built** | Keeps the cant of the file and calculates the speeds (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>). |
| **Limits…** | Limits of the standard, see [Track geometry limits](#track-geometry-limits). |
| **Approach…** | Which values of the standard the design uses, see [Design approach](#design-approach). |
| **Manual speeds…** | Permitted speeds typed by hand, see [Manual speeds](#manual-speeds). |
| **Optimise…**, **Original axis**, **Slews…** | See [Alignment optimisation](05-optimisation.md). |
| **Report** | Shows the report of the geometry. |
| **Export** | **Export geometry report…** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>E</kbd>); **Add the shifts to the report** is on by default. |
| **Clear** | **Clear calculated cant** or **Clear calculated speeds**. |

## How the calculation works

COYPU works with the relation between the cant D [mm], the cant deficiency I [mm], the speed v [km/h] and the
curvature 1/R [1/m]:

D + I = 11.8 · v² / R

For each element the solver starts at the **Initial trial speed** v_init and lowers the trial speed in steps of the
**Speed reduction step** until the speed that the limits allow matches the trial speed. Along the way it keeps
the cant gradient on transition curves (n), the rate of change of the cant deficiency (nI) and the abrupt
change of cant deficiency (ΔI) within the limits of the **Track geometry limits**. Because the descent
starts at v_init, **no designed speed is ever higher than v_init** (120 km/h by default). Raise v_init if you
want to study higher speeds.

The calculation produces four speed profiles. They differ in the largest cant deficiency they allow:

| Speed profile | Cant deficiency limit | Typical use |
|---|---|---|
| **V100 [km/h]** | 100 mm | conventional rolling stock with a low permitted I |
| **V130 [km/h]** | 130 mm | |
| **V150 [km/h]** | 150 mm | default profile |
| **VK (tilting train) [km/h]** | 240 mm | tilting trains |

Within each profile the limit from the norm table also applies, so the effective limit is the smaller of the
two. A fifth profile, **Line speed from TTP**, is simply the line speed read from an XML TTP file (see
[Loading line speeds from XML TTP](03-loading-and-map.md#loading-line-speeds-from-xml-ttp)).

The profile chosen in any **Speed profile** list (on the **Simulation** tab or in the line statistics) is the one active profile of the application: the sheet, the run, the statistics and the colours of the map all follow it.

## Design and as-built calculation

1. Load an alignment (see [Loading an alignment from LandXML](03-loading-and-map.md#loading-an-alignment-from-landxml)).
2. Check the settings described below (**Limits…**, **Approach…**). The defaults work for a first run.
3. On the **Geometry** tab, click **Design cant** (<kbd>Ctrl</kbd>+<kbd>G</kbd>) to design a new cant, or **As built**
   (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>) to keep the cant from the LandXML file.
4. Wait until the status bar shows *Cant and speeds calculated*. The step **Cant design** on the left gets a tick.

| Mode | What it does |
|---|---|
| **Design cant** | Designs a new cant D for the V150 profile (I = 150 mm), then derives I and the speed of all four profiles with that cant. |
| **As built** | Keeps the cant D read from the cant stations of the LandXML file (zero where the file has none) and derives I and the speed of all four profiles. Not available after an alignment optimisation, because the installed cant belongs to the imported geometry. |

A negative cant deficiency means cant excess: the cant is higher than the equilibrium cant at the permissible
speed. It is shown and reported with its sign and does not count as a speed reserve.

If the solver does not reach a stable speed within its time and the number of steps, the step says *Provisional* and
the panel **Element** shows *The design for … is only provisional.* with the names of the profiles. Raise the **Speed
reduction step** or lower the **Initial trial speed** and run the calculation again.

**Clear calculated cant** and **Clear calculated speeds** under **Clear** delete the calculated cant and cant deficiency, or the
calculated speed profiles and simulation results. The loaded alignment stays.

## Track geometry limits

Click **Limits…**. The list on the left of the **Track geometry limits** window has the part **Calculation** with four
values and, under **Limits by speed**, four tables. The window shows one of them at a time.

![Window Track geometry limits with the table of the cant deficiency](../img/04-track-geometry-settings.png)

| Field | Default | Meaning |
|---|---|---|
| **Maximum cant D max [mm]** | 150 | Largest cant the design may use. |
| **Initial trial speed [km/h]** | 120 | Trial speed the solver starts from; also the highest possible result. |
| **Speed reduction step [km/h]** | 5.0 | How much the speed is lowered in each step; the speeds are rounded down to this step. Must be greater than zero. |
| **Maximum number of calculation steps** | 50 | The smallest number of steps; COYPU raises it when the distance from v_init needs more steps. |

The tables are speed bands (**V from [km/h]**, **V to [km/h]**) with one column for each design approach:

- **Cant deficiency I** – **I std**, **I lim**, **I max** [mm],
- **Abrupt change of cant deficiency ΔI** – **ΔI std**, **ΔI lim**, **ΔI max** [mm],
- **Cant gradient factor n** – for each approach a coefficient multiplied by the speed (**n std / V**, **n lim / V**,
  **n min / V**) and an absolute lower bound (**n std**, **n lim**, **n min**); the larger of the two applies,
- **Cant deficiency change factor nI** – **nI std / V**, **nI lim / V**, **nI min / V**.

Edit a value by double-clicking the cell. **Export to CSV…** saves all four tables to one CSV file and
**Import from CSV…** loads them back (the file format is in
[File formats](10-file-formats.md#limits-csv)). Click **Apply limits** to keep the changes. They are stored
in the project. A value that is not a number is marked in red and the window stays open until it is corrected.

## Design approach

Click **Approach…**. In the **Design approach** window, choose for each of the
four quantities (I, ΔI, n, nI) which column of the limits is used: **Standard**, **Limit** or **Minimum or maximum**.

![Window Design approach](../img/04-design-approach.png)

Two options extend the design:

- **Do not apply the limit D ≤ (R − 50)/1.5** – by default the cant in a curve of radius R [m] is
  also limited to (R − 50) / 1.5 mm. Tick the box to switch that limit off.
- **Balance the cant at inflection points (L1 : L2 = D1 : D2)** – where the transition curves of two opposite curves
  meet, COYPU lowers the cant on the steeper of the two ramps so that D1/D2 = L1/L2 and both ramps get the
  same cant gradient.

Click **Apply values**. The choice applies to the next calculation.

## Manual speeds

**Manual speeds…** opens a table of chainages (**Chainage [km]**) and speeds (**Permitted speed V [km/h]**). Use **Add
row**, **Remove row**, **Import from CSV…** and **Export to CSV…** to edit it, and click **Apply speeds**. These speeds
are not a design result: they are used only by a vehicle whose **Permitted speeds for the run** are set to **Manual
speeds** (see [Vehicles](06-vehicles-and-stops.md#vehicles)).

## Reading the results

The track sheet shows the results over the chainage:

- **Horizontal alignment**: the curvature with the radii of the curves in metres, curves to the right above the line
  and curves to the left under it,
- **Cant**: the designed cant D as a filled area, the cant deficiency I of the active speed profile as a dashed line
  and their limits,
- **Vertical alignment**: the elevation and, in the heading, the gradient under the cursor,
- **Speed**: the permitted speed V of the active speed profile and, after a calculation of the run, the speed v of
  every vehicle.

![Track sheet after the design: horizontal alignment, cant with cant deficiency, vertical alignment and permitted speed](../img/04-track-sheet.png)

The button **…** beside a row in the left column opens the menu of its data series. With **Main series only** the row
follows the active speed profile. Switch single series on to compare the cant deficiency or the permitted speed of
several profiles, or to see the cant from the file.

![Menu of the row Cant with its data series](../img/04-row-menu.png)

An orange triangle on the sheet marks a place to check, for example a permitted speed that falls sharply over a few
metres. The panel **Element** says why. With **By permitted speed** chosen in the map controls, the map colours the
alignment by the speed of the active profile.

## Geometry report

1. Click **Report** on the **Geometry** tab. The **Report** page opens in the middle of the window.
2. Read the report: for every element it lists the type, the chainage range, the length, the radius and, for
   each profile, the speed, D, I, the cant gradient n, nI, ΔI, the rates of change dD/dt and dI/dt and the
   utilisation of the D and I limits (**Util D**, **Util I**). Transitions with an abrupt change of cant
   deficiency have their own lines. The report ends with statistics of the limiting factors and the extremes
   of the geometric parameters for each profile.
3. To save it, click **Export** › **Export geometry report…** and choose the file type: Text (`.txt`), PDF, Markdown (`.md`), LaTeX
   (`.tex`) or CSV.

A report of a design that is out of date cannot be exported. Calculate the design again first.

When an alignment optimisation is active and **Add the shifts to the report** is switched on, the report ends with the
overview of the lateral shifts.

![Geometry report on the Report page](../img/04-geometry-report.png)

To return to the sheet, click **Track sheet** on the **View** tab.

---

[Contents](index.md) · Previous: [Main window, loading data and the map](03-loading-and-map.md) · Next: [Alignment optimisation](05-optimisation.md)

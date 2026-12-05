# 4 Cant design and speed profiles

[Contents](index.md) · Previous: [Main window, loading data and the map](03-loading-and-map.md) · Next: [Alignment optimisation](05-optimisation.md)

Once an alignment is loaded, COYPU designs the cant D of every element and derives the cant deficiency I and
the permissible speed. All commands of this chapter are on the **Geometry** tab of the ribbon.

![Geometry tab of the ribbon](../img/04-ribbon-geometry.png)

| Group | Button | Full name (tooltip) |
|---|---|---|
| **Calculate** | **Design** | *Calculate D, I and respective speeds* (<kbd>Ctrl</kbd>+<kbd>G</kbd>) |
| | **As built** | *Calculate I and respective speeds, D stays the same* (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>) |
| **Clean** | **Cants** / **Speeds** | *Clean calculated cants* / *Clean calculated speeds* |
| **Configuration** | **Norm limits** | *Track Geometry Settings* |
| | **Approach** | *Design Approach* |
| | **Speeds** | *Speed Limits Settings* |
| **Optimization** | **Optimize**, **Clear opt.**, **Slew rep.**, **Slew plot** | see [Alignment optimisation](05-optimisation.md) |
| **Report** | **Report** / **Export** | *Report - Geometry* / *Export Geometry Report* |
| | **Slew sec.** | *Append Slew Summary* (on by default) |

## How the calculation works

COYPU works with the relation between the cant D [mm], the cant deficiency I [mm], the speed v [km/h] and the
curvature 1/R [1/m]:

D + I = 11.8 · v² / R

For each element the solver starts at the **initial speed v_init** and lowers the trial speed in steps of the
**iteration step** until the speed that the norm limits allow matches the trial speed. Along the way it keeps
the cant gradient on transition curves (n), the rate of change of the cant deficiency (nI) and the abrupt
change of cant deficiency (deltaI) within the limits of the **Track Geometry Settings**. Because the descent
starts at v_init, **no designed speed is ever higher than v_init** (120 km/h by default). Raise v_init if you
want to study higher speeds.

The calculation produces four speed profiles. They differ in the largest cant deficiency they allow:

| Speed profile | Cant deficiency limit | Typical use |
|---|---|---|
| **V100 [km/h]** | 100 mm | conventional rolling stock with a low certified I |
| **V130 [km/h]** | 130 mm | |
| **V150 [km/h]** | 150 mm | default profile |
| **VK (Tilting train) [km/h]** | 240 mm | tilting trains |

Within each profile the limit from the norm table also applies, so the effective limit is the smaller of the
two. A fifth profile, **TTP Speed Limits**, is simply the line speed read from an XML TTP file (see
[Loading line speeds from XML TTP](03-loading-and-map.md#loading-line-speeds-from-xml-ttp)).

The profile chosen in any **Speed profile** list (on the **Simulation** tab, above the geometry plot, in Track
Statistics) is the one active profile of the application: the plots, the simulation, the statistics and the
map colouring all follow it.

## Design and as-built calculation

1. Load an alignment (see [Loading an alignment from LandXML](03-loading-and-map.md#loading-an-alignment-from-landxml)).
2. Check the settings described below (**Norm limits**, **Approach**). The defaults work for a first run.
3. On the **Geometry** tab, click **Design** (<kbd>Ctrl</kbd>+<kbd>G</kbd>) to design a new cant, or **As built**
   (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd>) to keep the cant from the LandXML file.
4. Wait until the status bar shows *Engine: Geometry calculated*. Step **6. Design cant (GPK)** of the
   **Workflow** panel turns green.

| Mode | What it does |
|---|---|
| **Design** | Designs a new cant D for the V150 profile (I = 150 mm), then derives I and the speed of all four profiles with that cant. |
| **As built** | Keeps the cant D read from the cant stations of the LandXML file (zero where the file has none) and derives I and the speed of all four profiles. Not available after an alignment optimisation, because the installed cant belongs to the imported geometry. |

A negative cant deficiency means cant excess: the cant is higher than the equilibrium cant at the permissible
speed. It is shown and reported with its sign and does not count as a speed reserve.

If the solver does not reach a stable speed within its time and iteration budget, a message says *The cant
design did not converge for …* and names the profiles. The values shown for those profiles are provisional.
Raise the iteration step or lower the initial speed and run the calculation again.

**Cants** and **Speeds** in the **Clean** group delete the calculated cant and cant deficiency, or the
calculated speed profiles and simulation results. The loaded alignment stays.

## Track geometry settings (norm limits)

Click **Norm limits** in the **Configuration** group (the same dialog opens from **Settings** tab ›
**Configuration**). The **Track Geometry Settings** dialog has four fields and four tables:

![Track Geometry Settings dialog with the default values](../img/04-track-geometry-settings.png)

| Field | Default | Meaning |
|---|---|---|
| **Maximum cant D_max [mm]:** | 150 | Largest cant the design may use. |
| **Initial Speed v_init [km/h]:** | 120 | Trial speed the solver starts from; also the highest possible result. |
| **Iteration speed reduction step [km/h]:** | 5.0 | Speed decrement per iteration; the speeds are rounded down to this step. Must be greater than zero. |
| **Maximum number of iterations [-]:** | 50 | Minimum budget; COYPU raises it when the distance from v_init needs more steps. |

The tables are speed bands (**V_from [km/h]**, **V_to [km/h]**) with one column for each design approach:

- **cant deficiency I [mm]** – **I_std**, **I_lim**, **I_max**,
- **abrupt change of cant deficiency deltaI [mm]** – **dI_std**, **dI_lim**, **dI_max**,
- **cant ramp gradient n [-]** – for each approach a coefficient multiplied by the speed (**n_n / V**,
  **n_lim / V**, **n_min / V**) and an absolute lower bound (**n_n**, **n_lim**, **n_min**); the larger of the
  two applies,
- **Coefficient of cant deficiency change nI [-]** – **nI_n / V**, **nI_lim / V**, **nI_min / V**.

Edit a value by double-clicking the cell. **Export to CSV** saves all four tables to one CSV file and
**Import from CSV** loads them back (the file format is in [File formats](10-file-formats.md#norm-limit-tables-csv)).
Click **OK** to keep the changes. They are stored in the project.

## Design approach

Click **Approach** in the **Configuration** group. In the **Design Approach** dialog, choose for each of the
four quantities (I, deltaI, n, nI) which column of the norm tables is used: **Standard**, **Limit** or
**Min/Max**.

![Design Approach dialog](../img/04-design-approach.png)

Two options extend the design:

- **Disable empirical cant radius limit D <= (R-50)/1.5** – by default the cant in a curve of radius R [m] is
  also limited to (R − 50) / 1.5 mm. Tick the box to switch that limit off.
- **Balance cant at inflection points (L1/L2 = D1/D2)** – where the transition curves of two opposite curves
  meet, COYPU lowers the cant on the steeper of the two ramps so that D1/D2 = L1/L2 and both ramps get the
  same cant gradient.

Click **OK**. The choice applies to the next calculation.

## Manual speed limits

**Speeds** in the **Configuration** group opens **Speed Limits Settings**, a table of chainages
(**stationing [km]**) and speeds (**speed limit [km/h]**). Use **Add Row**, **Remove Row**, **Import from CSV**
and **Export to CSV** to edit it. These manual speed limits are not a design result: they are used only by a
vehicle whose **Speed profile** is set to **Manual Speed Limits** in the vehicle settings (see
[Vehicles](06-vehicles-and-stops.md#vehicle-settings)).

## Reading the results

The **Track geometry and speed profile** panel shows two plots over the chainage:

- top: the cant from the file (**cant [mm]**), the designed cant (**possible cant [mm]**), the cant deficiency of
  each profile (**I100 [mm]** … **IK (tilting train) [mm]**), the sums **D + I100 [mm]** …, and the curvature
  on the right-hand axis,
- bottom: the speed limits of the four profiles, the TTP line speed when loaded, and after a simulation the
  speed of each vehicle.

![Cant, cant deficiency and curvature (top) and the speed limits of the four profiles (bottom)](../img/04-graphs-dock.png)

Turn single curves on and off on the **Data series** tab (**D**, **D possible**, **I100** … **D+IK**,
**1/R**, **V100** … **VK** and others). With **By Speed Limit** chosen in the map controls, the map colours the
alignment by the speed of the active profile.

## Geometry report

1. Click **Report** in the **Report** group. The central view switches to the **Report** page.
2. Read the report: for every element it lists the type, the chainage range, the length, the radius and, for
   each profile, the speed, D, I, the cant gradient n, nI, deltaI, the rates of change dD/dt and dI/dt and the
   utilisation of the D and I limits (**Util D**, **Util I**). Transitions with an abrupt change of cant
   deficiency have their own lines. The report ends with statistics of the limiting factors and the extremes
   of the geometric parameters for each profile.
3. To save it, click **Export** and choose the file type: Text (`.txt`), PDF, Markdown (`.md`), LaTeX
   (`.tex`) or CSV.

When an alignment optimisation is active and **Slew sec.** is switched on, the report ends with the slew
summary of the optimisation.

![Geometry report on the Report page](../img/04-geometry-report.png)

To return to the map, click **Map** on the **View** tab, **Central view** group.

---

[Contents](index.md) · Previous: [Main window, loading data and the map](03-loading-and-map.md) · Next: [Alignment optimisation](05-optimisation.md)

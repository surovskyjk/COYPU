# 7 Calculation of the run, charts and running times

[Contents](index.md) · Previous: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md) · Next: [Batch calculation and comparison of variants](08-batch.md)

With the cant designed (or the TTP line speeds loaded), the vehicles set and the stops entered, COYPU
simulates the run of every vehicle and reports the running and travel times. The commands are on the
**Simulation** tab.

![Simulation tab of the ribbon](../img/07-ribbon-simulation.png)

| Control | Meaning |
|---|---|
| **Calculate run** (<kbd>Ctrl</kbd>+<kbd>R</kbd>) | Calculates every vehicle on every available speed profile, in both directions. |
| **Stopping pattern** | Active stopping pattern, with the number of stops of each pattern. |
| **Speed profile** | The active speed profile of the whole application. |
| **Reverse** | Shows the run against the chainage. Both directions are always calculated; this only switches the view. |
| **Vehicles…**, **Catalogue…**, **Stops…**, **Margins…** | See [Vehicles, stops and timetable margins](06-vehicles-and-stops.md). |
| **Scenarios…** | Running times for combinations of speed profile, vehicle and stopping pattern. |
| **Report** / **Export** | Report of the run of one vehicle; choose the vehicle from the menu. |

## How the run is simulated

The train motion is integrated at 1 m intervals along the alignment:

- a forward pass accelerates the train with its tractive effort, minus the running resistance of the vehicle,
  the gradient resistance and the curve resistance, never exceeding the speed limit,
- a backward pass brakes in front of every speed reduction and every stop with the constant braking
  deceleration of the vehicle,
- the result is the lower of the two speeds at every point,
- the speed limit at every point is the lowest limit within one train length, so the whole train must have
  left a restriction before it accelerates,
- the train stops at every stop of the active pattern for its dwell time.

The speed limit of a vehicle is the active speed profile, unless its **Permitted speeds for the run** is set to **Manual speeds** or **Unlimited** in the **Vehicles** window. The maximum speed of the vehicle always applies.

## Running the simulation

1. Make sure a speed profile exists: design the cant (**Geometry** › **Design cant**) or load an XML TTP file.
2. Set the vehicles and the stops (see [chapter 6](06-vehicles-and-stops.md)).
3. On the **Simulation** tab, choose the **Stopping pattern** and the **Speed profile**.
4. Click **Calculate run** (<kbd>Ctrl</kbd>+<kbd>R</kbd>) or the step **Run** on the left. The status bar shows the
   progress (*Calculating run 3 of 8*). **Stop** ends the calculation.
5. When it finishes, the status bar shows *Run calculated* with the speed profiles, for example *(100, 130, 150)*.

![Status bar during the calculation, with the progress and the button Stop](../img/07-running.png)

COYPU simulates every speed profile that has data and for which at least one vehicle is approved, each in
both directions, and keeps all results. Switching the **Speed profile** or **Reverse** afterwards
shows the stored results immediately, without a new run. After you reopen a project, the first switch to a
direction that is not stored runs the calculation once.

When the stops or the stopping pattern change, the run is calculated again by itself. After other changes the old run
stays on the sheet in grey and the panel **Run** offers **Calculate again**.

![Result of the calculation: speed of three vehicles and the permitted speed V130 on the track sheet](../img/02-quick-start-result.png)

### Speed profiles and approval of vehicles

A vehicle may run on a speed profile only if its **Maximum cant deficiency I [mm]** is at least the cant deficiency
of that profile (V100: 100 mm, V130: 130 mm, V150: 150 mm, VK: 240 mm). **Line speed from TTP** is open to every
vehicle, and so is a vehicle with manual or unlimited speed limits.

- In every **Speed profile** list, a profile that has no data yet, or for which no vehicle is approved, is greyed out.
  Its tooltip gives the reason, for example *V150 cannot be used: the vehicle is approved up to I = 130 mm*.
- If one vehicle is not approved for the active profile, the panel **Run** says *The vehicle is not approved for the
  selected speeds*. The other vehicles are shown normally. Choose a lower profile to see that vehicle's run.
- If no profile can be used at all, the message *There are no permitted speeds for the run* lists the reason for each
  profile.

Other messages after a run: *The permitted speed is 0 km/h on part of the line, so the run cannot
be calculated. Check the cant on those elements.* and *The train is longer than the whole section.* See [Troubleshooting](11-troubleshooting.md).

## Run charts

### Speed on the track sheet

The row **Speed** of the sheet shows the permitted speed and the speed of every vehicle (v<sub>1</sub>, v<sub>2</sub>,
…) over the chainage. Its heading gives the speeds and the time since the start at the cursor. The stops are marked by
vertical lines across all rows. The row **Tractive force** shows the tractive force, the braking force and the
resistance; switch it on in the list on the left.

### Panel Run charts

**View** › **Panels** › **Run charts** opens a panel with four charts, each with the results of every vehicle:

1. **Speed by distance** – with the permitted speed,
2. **Speed by time** – with the permitted speed,
3. **Distance by time** – with the stops as horizontal lines,
4. **Forces by distance** – tractive force, braking force and resistance.

![Panel Run charts with the four charts of three vehicles](../img/07-kinematics.png)

### Working with charts

- Move the mouse over a chart: the cursor shows the chainage in all charts and on the map, and the status bar shows
  **Chainage**.
- Switch data series on and off with the button **…** beside the row on the left.
- Right-click a chart for its menu: **Open in a large window**, **Chart control** (**Zoom to a rectangle**, **Drag with
  the mouse**, **Lock the axes**), **Vertical zoom**, **Show the whole chart**, **Show grid**, **Show stops**,
  **Highlight series**, and the export of the chart (image or CSV data).
- The large window has its own toolbar with **Zoom in**, **Zoom out**, **Drag with the mouse**, **Show the whole
  chart** and **Export image…**.

![Menu of the data series of a row](../img/04-row-menu.png)

## Line statistics

The **Line statistics** panel summarises the run of one vehicle on the active speed profile.

1. Click **Detailed statistics** in the panel **Run** (or **View** › **Panels** › **Line statistics**).
2. Choose the **Speed profile** and the **Vehicle**.
3. Read the cards:
   - **Line length**,
   - **Maximum permitted speed** of the speed profile and where it occurs,
   - **Maximum run speed** of the vehicle and where it occurs,
   - **Running time, whole line** over the whole alignment,
   - **Running time, first to last stop** – the time without margins from the first to the last stop of the active pattern, dwell
     times at the intermediate stops included,
   - **Running time by the timetable** – the same journey with the timetable margins and the rounding of the active pattern.
4. Expand **Permitted speeds by section**, **Run speeds by section** and **Running times between stops** for the tables by segment.

![Panel Line statistics](../img/07-track-statistics.png)

## Scenario matrix

The scenario matrix calculates the running times without margins for many combinations at once: speed profiles ×
vehicles × stopping patterns × both directions. It keeps the running times only, not the whole run.

1. On the **Simulation** tab, click **Scenarios…**. The **Scenario matrix** window opens.
2. Tick the **Permitted speeds**, **Vehicles** and **Stopping patterns** to include. A profile without data, or
   without any approved vehicle, cannot be ticked. The window shows the number of runs, for example *Runs to calculate:
   18 (both directions)*.
3. Click **Calculate scenarios**. The progress is shown in the status bar; **Stop** ends the calculation after the
   current run.

![Window Scenario matrix](../img/07-scenario-matrix-dialog.png)

The results appear in the **Scenario matrix** panel (also **View** › **Panels** › **Scenario matrix**): one row for each vehicle
and pattern, one column for each speed profile.

- **Running times** switches between **Without margins** and **By the timetable** times (with the timetable margins).
  **Margins…** opens the **Timetable margins** window; the times by the timetable change without a new calculation.
- **Direction** chooses the direction, labelled with the vehicle's direction labels.
- Click a cell to see its legs below: **Section**, **Length [km]**, **Without margins**, **By the timetable**,
  **Dwell [s]**, **Dwell by the timetable [s]** and **Maximum speed [km/h]**, with a **Total** row.
- A cell that could not be calculated shows the reason: *vehicle not approved*, *permitted speed 0 km/h*, *no line data*,
  *fewer than 2 stops* or *train longer than the line*.
- **Export CSV…** writes every scenario with its sections and scheduled values to one CSV file
  (see [File formats](10-file-formats.md#scenario-matrix-csv)).

![Panel Scenario matrix with the sections of the selected cell](../img/07-scenario-matrix.png)

The matrix is saved in the project. When the stops, vehicles, speed profiles or the alignment change, the panel
says *Out of date: the stops, vehicles, permitted speeds or the alignment changed after the calculation.* and offers
**Calculate again…**, which opens the window with the last selection. Until then the old numbers stay visible in grey
and cannot be exported. A note under the table of the sections explains when the scheduled journey had to
be made longer than the rounded time so that no leg is shorter than its raw running time.

The scenarios cannot be started while another calculation is running (*Wait until the running calculation finishes*).

## Run report

1. Click **Report** on the **Simulation** tab and choose a vehicle from the menu. The **Report** page opens in the
   middle of the window.
2. Read the run summary (total travel time, average speed, maximum speed), the energy summary (**Traction
   [kWh]**, **Braking [kWh]**), the arrival, departure and dwell times at every stop, and the table of the run in
   10 m steps: chainage, time, speed, acceleration, tractive force, braking force and resistance.
3. To save it, click **Export**, choose the vehicle and the file type: Text, PDF, Markdown,
   LaTeX or CSV. The CSV contains only the table of the run, with every computed point instead of every tenth.

![Run report of a vehicle on the Report page](../img/07-vehicle-report.png)

---

[Contents](index.md) · Previous: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md) · Next: [Batch calculation and comparison of variants](08-batch.md)

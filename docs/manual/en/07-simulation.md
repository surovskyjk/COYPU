# 7 Run simulation, plots and travel times

[Contents](index.md) · Previous: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md) · Next: [Batch processing and variant comparison](08-batch.md)

With the cant designed (or the TTP line speeds loaded), the vehicles set and the stops entered, COYPU
simulates the run of every vehicle and reports the running and travel times. The commands are on the
**Simulation** tab.

![Simulation tab of the ribbon](../img/07-ribbon-simulation.png)

| Control | Meaning |
|---|---|
| **Run simulation** (<kbd>Ctrl</kbd>+<kbd>R</kbd>) | Simulates every vehicle on every available speed profile, in both directions. |
| **Show reverse direction** | Shows the run from the highest chainage towards the lowest. Both directions are always simulated; this only switches the view. |
| **Stopping pattern** | Active stopping pattern, with the number of stops of each pattern. |
| **Scenario matrix** | Travel times for combinations of speed profile, vehicle and stopping pattern. |
| **Speed profile** | The active speed profile of the whole application. |
| **Vehicles**, **Catalog**, **Stops**, **Timetable margins**, units | See [Vehicles, stops and timetable margins](06-vehicles-and-stops.md). |
| **Vehicle Report** / **Export Vehicle Report** | Report of one vehicle's run; choose the vehicle from the drop-down menu. |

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

The speed limit of a vehicle is the active speed profile, unless its **Speed Profile** is set to **Manual Speed
Limits** or **Unlimited Speed** in **Vehicle Settings**. The maximum speed of the vehicle always applies.

## Running the simulation

1. Make sure a speed profile exists: design the cant (**Geometry** › **Design**) or load an XML TTP file.
2. Set the vehicles and the stops (see [chapter 6](06-vehicles-and-stops.md)).
3. On the **Simulation** tab, choose the **Stopping pattern** and the **Speed profile**.
4. Click **Run simulation** (<kbd>Ctrl</kbd>+<kbd>R</kbd>, or step **7. Run simulation** in the **Workflow**
   panel). A progress bar appears in the status bar (*Simulating pass 3 of 8*).
5. When it finishes, the status bar shows *Simulation finished* with the evaluated profiles, for example
   *(100, 130, 150)*. The button may now show its full name, *Calculate train speed*; it is the same command.

COYPU simulates every speed profile that has data and for which at least one vehicle is certified, each in
both directions, and keeps all results. Switching the **Speed profile** or **Show reverse direction** afterwards
shows the stored results immediately, without a new run. After you reopen a project, the first switch to a
direction that is not stored runs the simulation once.

![Simulation result: speed profile of three vehicles, Track Statistics and the map coloured by the speed limit](../img/02-quick-start-result.png)

### Speed profiles and vehicle certification

A vehicle may run on a speed profile only if its **Max cant deficiency I [mm]:** is at least the cant deficiency
of that profile (V100: 100 mm, V130: 130 mm, V150: 150 mm, VK: 240 mm). **TTP Speed Limits** is open to every
vehicle, and so is a vehicle with manual or unlimited speed limits.

- In every **Speed profile** list, a profile that has no data yet, or for which no vehicle is certified, is
  greyed out. Its tooltip gives the reason, for example *Profile V150 unavailable: active vehicle certified up
  to I = 130 mm*.
- If one vehicle is not certified for the active profile, a message lists it: *Vehicle 1: Vehicle is not
  certified for the active speed profile*. The other vehicles are shown normally. Choose a lower profile to see
  that vehicle's run.
- If no profile can be simulated at all, the message *No speed profile is available to simulate* lists the
  reason for each profile.

Other messages after a run: *The selected design profile permits no speed on part of the line, so no run could
be simulated. Check the cant design for elements limited to 0 km/h.* and *Train length is greater than the total
section length!*. See [Troubleshooting](11-troubleshooting.md).

## Plots

### Track geometry and speed profile

The lower plot of the **Track geometry and speed profile** panel shows the speed limits and, after the run,
the speed of each vehicle (**Speed V1**, **Speed V2**, …) over the chainage. The stops are marked by vertical
lines with their names.

![Track geometry and speed profile panel after the simulation](../img/07-speed-profile.png)

### Plots - Kinematics

The **Plots - Kinematics** panel has four plots, each with the speed limit and the result of every vehicle:

1. **Speed Limit - Velocity-Distance Profile** – speed over distance,
2. **Speed Limit - Velocity-Time Profile** – speed over time,
3. **Distance - Time Profile** – distance over time, with the stops as horizontal lines,
4. **Forces Profile** – tractive force, braking force and resistance over distance.

![Plots - Kinematics panel with the four plots of three vehicles](../img/07-kinematics.png)

### Working with plots

- Move the mouse over a plot: a cursor shows the chainage in all plots and on the map, and the status bar shows
  **Chainage:**.
- Turn curves on and off on the **Data series** tab: groups **Cant**, **Speeds** and **Plots - Kinematics**
  (**v-s**, **v-t**, **s-t**, **Forces**).
- Right-click a plot for its context menu: **Expand to large window**, **Interaction mode**
  (**Rectangular box zoom**, **Mouse drag pan**, **Axis lock**), **Vertical zoom**, **Reset view / Fit Y**,
  **Toggle grid lines**, **Toggle station markers**, **Highlight series**, and the export of the plot (image or
  CSV data).
- The detached window has its own toolbar with **Zoom in**, **Zoom out**, **Mouse drag pan**, **Reset view** and **High
  resolution export**.

![Data series tab of the ribbon](../img/07-ribbon-data-series.png)

## Track Statistics

The **Track Statistics** panel summarises the run of one vehicle on the active speed profile.

1. Click the **Track Statistics** tab in the right-hand panel area (or **View** › **Panels** › **Track
   Stats**).
2. Choose the **Speed profile** and the **Vehicle**.
3. Read the cards:
   - **Total length** of the alignment,
   - **Max design speed** of the speed profile and where it occurs,
   - **Max achieved speed** of the vehicle and where it occurs,
   - **Total travel time** over the whole alignment,
   - **Origin → Destination** – the raw time from the first to the last stop of the active pattern, dwell
     times at the intermediate stops included,
   - **Scheduled O→D** – the same journey with the timetable margins and the rounding of the active pattern.
4. Expand **Design segments**, **Achieved segments** and **Inter-station times** for the tables by segment.

![Track Statistics panel](../img/07-track-statistics.png)

## Scenario matrix

The scenario matrix computes the raw theoretical travel times of many combinations at once: speed profiles ×
vehicles × stopping patterns × both directions. It keeps the travel times only, not the full run.

1. On the **Simulation** tab, click **Scenario matrix**. The **Scenario matrix** dialog opens.
2. Tick the **Speed profiles (GPK tiers)**, **Vehicles** and **Stopping patterns** to include. A profile without
   data, or without any certified vehicle, cannot be ticked. The dialog shows the number of engine passes, for
   example *18 engine passes, both directions included*.
3. Click **OK**. The progress is shown in the status bar; **Cancel matrix** stops the run after the current pass.

![Scenario matrix dialog](../img/07-scenario-matrix-dialog.png)

The results appear in the **Scenario matrix** panel (tabbed with **Track Statistics**): one row for each vehicle
and pattern, one column for each speed profile.

- **Values:** switches between **Raw (theoretical)** and **Scheduled** times (with the timetable margins).
  **Margins...** opens the **Timetable margins** dialog; the scheduled values update without a new run.
- **Direction:** chooses the direction, labelled with the vehicle's direction labels.
- Click a cell to see its legs below: **Segment**, **Length [km]**, **Raw [mm:ss]**, **Scheduled [mm:ss]**,
  **Dwell [s]**, **Scheduled dwell [s]** and **Max speed [km/h]**, with a **Total** row.
- A cell that could not be computed shows the reason: *not certified*, *no permitted speed*, *no track data*,
  *fewer than 2 stops* or *train longer than the line*.
- **Export scenario matrix to CSV** writes every scenario with its legs and scheduled values to one CSV file
  (see [File formats](10-file-formats.md#scenario-matrix-csv)).

![Scenario matrix panel with the legs of the selected cell](../img/07-scenario-matrix.png)

The matrix is saved in the project. When the stops, vehicles, speed profiles or the alignment change, the panel
says *These results are out of date…* and offers **Re-run**, which opens the dialog with the last selection.
The old numbers stay visible until then. A note under the legs table explains when the scheduled journey had to
be made longer than the rounded time so that no leg is shorter than its raw running time.

A matrix cannot be started while a simulation or a batch is running (*Wait for the running calculation to
finish*).

## Vehicle report

1. Click **Vehicle Report** on the **Simulation** tab and choose a vehicle from the menu. The central view
   shows the **Report** page.
2. Read the run summary (total travel time, average speed, maximum speed), the energy summary (**Traction
   [kWh]**, **Braking [kWh]**), the arrival, departure and dwell times at every stop, and the table of the run in
   10 m steps: chainage, time, speed, acceleration, tractive force, braking force and resistance.
3. To save it, click **Export Vehicle Report**, choose the vehicle and the file type: Text, PDF, Markdown,
   LaTeX or CSV. The CSV contains only the table of the run, with every computed point instead of every tenth.

![Vehicle report on the Report page](../img/07-vehicle-report.png)

---

[Contents](index.md) · Previous: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md) · Next: [Batch processing and variant comparison](08-batch.md)

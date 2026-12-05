# 5 Alignment optimisation

[Contents](index.md) · Previous: [Cant design and speed profiles](04-cant-design.md) · Next: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md)

The alignment optimisation is an optional step between loading the alignment and designing the cant. It
enlarges curve radii and lengthens transition curves, but only as far as the new track axis stays inside a
lateral slew envelope around the imported axis. An existing line can then carry a higher speed without a
new route.

The optimisation changes the horizontal geometry only. Cant and speeds are not recalculated by it: after
every optimisation run the cant design again (**Geometry** tab › **Design**).

## Where it fits in the workflow

1. Load the alignment (and, if you have it, the XML TTP line speeds).
2. Optimise the alignment (optional) – this chapter.
3. Design the cant on the alignment that is now active, then run the simulation.

Only one alignment is active at a time. The imported alignment is kept: every optimisation starts again from
the imported alignment, so running it twice never stacks two results, and you can always go back to it.

## Running an optimisation

1. On the **Geometry** tab, click **Optimize** in the **Optimization** group (<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd>,
   or step **5. Optimize alignment (optional)** in the **Workflow** panel). The **Alignment Optimization**
   dialog opens.

   ![Alignment Optimization dialog with the default values](../img/05-optimization-dialog.png)

2. Set the envelope and the length limits:

   | Field | Default | Allowed values | Meaning |
   |---|---|---|---|
   | **Maximum lateral shift d_max [m]:** | 0.5 | 0.05 to 1.50 | No point of the new axis may be further than this from the imported one. |
   | **Minimum element length L_min [m]:** | 25.0 | greater than 0 | Shortest circular arc and shortest remaining straight. |
   | **Maximum transition length L_k,max [m]:** | 250.0 | not below L_min | Upper bound of an optimised transition curve. A transition already longer on import is not shortened. |
   | **Limit the maximum curve radius** | off, 10000 m | 100 to 99000 m | Optional ceiling for the enlarged radius. |

3. Under **Pattern optimization modes**, choose a mode for each element pattern:
   - **Line-Curve-Line** (a circular curve without transitions): **Do not optimize** or
     **3 - Enlarge radius only (C)**.
   - **Line-Spiral-Curve-Spiral-Line** (a curve with clothoid transitions): **Do not optimize** or one of the
     five modes in the table below.
4. If you chose mode 5, set the **Slew allocation ratio** with the slider or with **Radius allocation C [%]:**
   and **Transition allocation S [%]:** (default 50 : 50).
5. Click **Optimize**. The status bar shows the progress (*Optimizing alignment... 3/16 curve groups*).
6. A message box reports the result, for example *Optimization applied: 8 elements modified | Max slew:
   500.0 mm at km 10.180 | Average slew: 143.8 mm*. Click **OK**.

   ![Result message of an optimisation run](../img/05-optimization-outcome.png)

7. On the **Geometry** tab, click **Design** to design the cant for the new alignment.

If a value is out of range, a message lists the problem (for example *d_max must be between 0.05 and 1.50 m*
or *Select a mode for at least one pattern*) and the dialog stays open.

### Optimisation modes

| Mode | Radius | Transition curves | Use |
|---|---|---|---|
| **1 - Shift arc and extend transitions (C+S)** | grows | grow in proportion to the radius | keeps the cant gradient of the imported design |
| **2 - Extend transitions only (S)** | unchanged | grow | raises the speed through a gentler change of cant deficiency |
| **3 - Enlarge radius only (C)** | grows | unchanged | the only mode for Line-Curve-Line |
| **4 - Inverted shift (C+S)** | shrinks | grow | where the cant gradient, not the radius, limits the speed |
| **5 - Configured slew allocation ratio (C / S)** | grows by its share | grow by their share | splits the envelope between radius and transitions; 100 : 0 behaves like mode 3 |

Every mode keeps the ratio between the entry and the exit transition length of the imported curve.

### Which curves are optimised

COYPU looks at groups of curved elements between two straights. Only **Line-Curve-Line** and
**Line-Spiral-Curve-Spiral-Line** groups are reshaped. Every other group is left exactly as imported, and the
reason is reported, for example:

- *Reverse (S) curve is not optimized* – two opposite curves without a straight between them,
- *Compound geometry not supported*, *Transition is not a clothoid*,
- *Missing bounding straight*, *Straight shorter than L_min*,
- *No feasible improvement within d_max*, *Pattern disabled*.

If no group could be changed, the message box says *No element was modified. Restricting constraints:* and
lists how many groups were stopped by each reason.

A straight between two curves is shared by both: a curve can use it only as far as at least L_min of it
remains (or what it had, if it was already shorter). Because enlarged curves cut the corners, the optimised
line is slightly shorter than the imported one; all chainages downstream are recalculated from the start of
the alignment. Stops, the measured cant, the vertical profile and the TTP speed signs are moved along with
the chainage, so they keep their physical position.

## Results

After an optimisation:

- the map shows the imported alignment as a dashed grey line under the optimised one, and a coloured heat line
  (**Lateral slew [mm]**) over every stretch where the slew exceeds 5 mm; hover over the line to see the element,
  the old and new radius, the chainage and the local slew,
- the curvature plot keeps the imported curvature as a muted dashed curve (**Baseline curvature 1/R**),
- **Slew plot** in the **Optimization** group adds a third plot, **Lateral slew [mm]**, with the ±d_max
  envelope. *Inward slew (towards curve centre, R grows)* is positive, *Outward slew (towards PI, R shrinks)*
  is negative,
- the previously calculated cant, speeds and simulation results are deleted, because they belong to the old
  geometry. **As built** is unavailable while the optimisation is active.

![Track geometry panel after an optimisation: cant and curvature, speed limits and the lateral slew plot with the d_max envelope](../img/05-slew-plot.png)

### Slew report

Click **Slew rep.** in the **Optimization** group. The **Lateral Alignment Slew Summary** window lists the
totals (evaluated length, shifted length, largest slew, envelope) and one row per curve group: chainage,
pattern, **R_orig [m]** and **R_new [m]**, the transition lengths before and after, the largest local slew and
where it occurs, the slew on the entry transition, the arc and the exit transition, and the status. Once the
cant has been designed, the columns **v_orig [km/h]**, **v_new [km/h]** and **dv [km/h]** show the speed
change of each curve.

![Lateral Alignment Slew Summary window](../img/05-slew-report.png)

The slew values are local peaks, not a parallel offset: with the intersection points fixed, an enlarged curve
moves most at its apex and not at all at the tangent points.

Click **Export CSV** or **Export TXT** to save the table, **Close** to close the window. The window can stay
open while you work.

## Returning to the imported alignment

Click **Clear opt.** in the **Optimization** group, or **Revert to Baseline** in the **Alignment
Optimization** dialog. The imported alignment becomes active again and all optimisation results are removed.
Run the cant design again afterwards.

---

[Contents](index.md) · Previous: [Cant design and speed profiles](04-cant-design.md) · Next: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md)

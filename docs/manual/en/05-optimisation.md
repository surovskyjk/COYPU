# 5 Alignment optimisation

[Contents](index.md) · Previous: [Cant design and speed profiles](04-cant-design.md) · Next: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md)

The alignment optimisation is an optional step between loading the alignment and designing the cant. It
enlarges curve radii and lengthens transition curves, but only as far as the new track axis stays inside a
lateral slew envelope around the imported axis. An existing line can then carry a higher speed without a
new route.

The optimisation changes the horizontal geometry only. Cant and speeds are not recalculated by it: after every optimisation run the cant design again (**Geometry** tab › **Design cant**).

## Where it fits in the workflow

1. Load the alignment (and, if you have it, the XML TTP line speeds).
2. Optimise the alignment (optional) – this chapter.
3. Design the cant on the alignment that is now active, then run the simulation.

Only one alignment is active at a time. The imported alignment is kept: every optimisation starts again from
the imported alignment, so running it twice never stacks two results, and you can always go back to it.

## Running an optimisation

1. On the **Geometry** tab, click **Optimise…** (<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>O</kbd>, or the step **Cant
   design** › **Alignment optimisation**). The **Alignment optimisation** window opens.

   ![Window Alignment optimisation with the default values](../img/05-optimization-dialog.png)

2. Set the envelope and the length limits:

   | Field | Default | Allowed values | Meaning |
   |---|---|---|---|
   | **Maximum lateral shift d max [m]** | 0.5 | 0.05 to 1.50 | No point of the new axis may be further than this from the imported one. |
   | **Minimum element length L min [m]** | 25.0 | greater than 0 | Shortest circular arc and shortest remaining straight. |
   | **Maximum transition curve length Lk max [m]** | 250.0 | not below L_min | Upper bound of an optimised transition curve. A transition already longer on import is not shortened. |
   | **Limit the curve radius** | off, 10000 m | 100 to 99000 m | Optional ceiling for the enlarged radius. |

3. Under **What to change in the element groups**, choose what may change in each group:
   - **Straight – curve – straight** (a circular curve without transitions): **Do not change** or
     **3 – Enlarge the radius only**.
   - **Straight – transition – curve – transition – straight** (a curve with clothoid transitions): **Do not change** or one of the
     five modes in the table below.
4. If you chose mode 5, set the **Split of the shift** with the slider or with **For the curve radius [%]**
   and **For the transition curves [%]** (default 50 : 50).
5. Click **Optimise**. The status bar shows the progress (*Optimising the alignment… 3 of 16 curves*). **Stop** ends
   the calculation after the current curve and leaves the line as it was loaded.
6. The status bar reports the result, for example *Alignment optimised. Changed elements: 11. Maximum shift: 500.0 mm
   at km 16.853. Average shift: 108.7 mm.*
7. On the **Geometry** tab, click **Design cant** to design the cant for the new alignment.

If a value is out of range, the window marks it, says what is allowed (for example *d max must be 0.05 to 1.50 m* or
*Choose a change for at least one group*) and stays open.

### Optimisation modes

| Mode | Radius | Transition curves | Use |
|---|---|---|---|
| **1 – Shift the curve and extend the transition curves** | grows | grow in proportion to the radius | keeps the cant gradient of the imported design |
| **2 – Extend the transition curves only** | unchanged | grow | raises the speed through a gentler change of cant deficiency |
| **3 – Enlarge the radius only** | grows | unchanged | the only mode for Line-Curve-Line |
| **4 – Inverted shift** | shrinks | grow | where the cant gradient, not the radius, limits the speed |
| **5 – Split the shift in a given ratio** | grows by its share | grow by their share | splits the envelope between radius and transitions; 100 : 0 behaves like mode 3 |

Every mode keeps the ratio between the entry and the exit transition length of the imported curve.

### Which curves are optimised

COYPU looks at groups of curved elements between two straights. Only **Straight – curve – straight** and
**Straight – transition – curve – transition – straight** groups are reshaped. Every other group is left exactly as imported, and the
reason is reported, for example:

- *Reverse curves are not optimised* – two opposite curves without a straight between them,
- *A compound curve cannot be optimised*, *Transition is not a clothoid*,
- *Missing bounding straight*, *The straight is shorter than L min*,
- *No improvement is possible within d max*, *The group was not selected*.

If no group could be changed, a message says *No element was changed. Reasons:* and lists how many groups were stopped by each reason.

A straight between two curves is shared by both: a curve can use it only as far as at least L_min of it
remains (or what it had, if it was already shorter). Because enlarged curves cut the corners, the optimised
line is slightly shorter than the imported one; all chainages downstream are recalculated from the start of
the alignment. Stops, the measured cant, the vertical profile and the TTP speed signs are moved along with
the chainage, so they keep their physical position.

## Results

After an optimisation:

- the map shows the original alignment as a dashed line under the optimised one, and a coloured line (**Lateral shift
  [mm]**) over every stretch where the shift exceeds 5 mm; hover over the line to see the element, the old and new
  radius, the chainage and the local shift,
- the row **Horizontal alignment** keeps the original curvature as a dashed line (**Original curvature 1/R**),
- the sheet gets the row **Slews** with the lateral shift and its limits ±d max; switch it on in the list on the left.
  A shift to the inside of the curve (the radius grows) is positive, a shift to the outside (the radius shrinks) is
  negative,
- the previously calculated cant, speeds and runs are deleted, because they belong to the old geometry. **Assess
  as-built** is unavailable while the optimisation is active.

![Track sheet after an optimisation and a new design, with the row Slews at the bottom](../img/05-slew-plot.png)

### Overview of the shifts

Click **Slews…** on the **Geometry** tab. The window lists the totals (line length, length of the shifted sections,
largest shift, given limits) and one row per curve: chainage, element group, **R original [m]** and **R new [m]**, the
lengths of the transition curves before and after, the largest shift and its place, the shift on the first transition,
in the curve and on the second transition, and the result. Once the cant has been designed, the columns **V original
[km/h]**, **V new [km/h]** and **ΔV [km/h]** show the speed change of each curve.

![Window Overview of the lateral shifts](../img/05-slew-report.png)

The shifts are local peaks, not a parallel offset: with the intersection points fixed, an enlarged curve
moves most at its apex and not at all at the tangent points.

Click **Export CSV…** or **Export TXT…** to save the table, **Close** to close the window. The window can stay
open while you work.

## Returning to the imported alignment

Click **Original axis** on the **Geometry** tab, or **Return to the original alignment** in the **Alignment optimisation** window. The imported alignment becomes active again and all optimisation results are removed.
Run the cant design again afterwards.

---

[Contents](index.md) · Previous: [Cant design and speed profiles](04-cant-design.md) · Next: [Vehicles, stops and timetable margins](06-vehicles-and-stops.md)

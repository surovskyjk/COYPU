# 8 Batch processing and variant comparison

[Contents](index.md) · Previous: [Run simulation, plots and travel times](07-simulation.md) · Next: [Projects, exports and settings](09-projects-and-exports.md)

A batch runs many variants of one line unattended and compares them: several stopping patterns, several design
approaches, an optional sweep of one parameter and optional alignment optimisation scenarios. Every variant is
calculated on its own copy of the data in the background, so the open project is not changed and a failed
variant does not stop the others.

The commands are on the **Batch** tab:

![Batch tab of the ribbon](../img/08-ribbon-batch.png)

| Button | Full name | Shortcut |
|---|---|---|
| **Batch** | *Batch Processing* | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| **Compare** | *Variant comparison* (the dashboard) | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| **Export ZIP** | *Export batch reports to ZIP...* | – |

## Setting up a batch

1. Optional: open the project whose vehicles, stops and settings the batch should use. The batch takes the
   project's settings (norm limits, vehicles, …) as its base.
2. On the **Batch** tab, click **Batch**. The **Batch Processing** dialog opens.
3. Type a **Configuration name**. It is used in the name of the ZIP export.
4. Fill in the six tabs as described below.
5. Check the line at the bottom left: it says how many variants will run (for example *9 variants will be
   executed*), or what is still missing (for example *Add at least one LandXML file*).
6. Click **Run**.

![Batch Processing dialog, Track sources tab](../img/08-batch-track-sources.png)

### Track sources

- **Add files...** adds one or more LandXML files. **Remove**, **Move up** and **Move down** edit the list.
  Several files are joined end to end in the order of the list.
- **Coordinate system** – the EPSG code of the files (default `EPSG:5514`).
- **Chainage mode** – **Sequential (rebased)**: the first file starts at 0 km and each further file continues
  at the chainage where the previous one ends; **As imported**: the chainages of the files are kept.

From every file the first alignment is used.

If two joined files are more than 100 m apart, a warning names the junction (*Large gap detected at a junction
between merged files*).

### Stopping patterns

![Stopping patterns tab with the three patterns of the project](../img/08-batch-stopping-patterns.png)

- **Add stopping pattern...** reads one or more stops CSV files. A file with a named header (the format COYPU
  exports) adds up to three patterns, *file · Os*, *file · Sp* and *file · Ex*; each needs at least two stops. A
  file in the older format (chainage, dwell time, name) adds one pattern.
- **Add project patterns (Os/Sp/Ex)** adds the patterns of the open project that have at least two stops.
  Clicking it again replaces them instead of adding them twice.
- **Remove** removes the selected pattern.

### Design approaches

![Design approaches tab with the three default rows](../img/08-batch-dialog.png)

Each row is one design approach: a **Label** and the column of the norm tables used for I, deltaI, n and nI
(**Standard**, **Limit** or **Min/Max**, as in the **Design Approach** dialog of
[chapter 4](04-cant-design.md#design-approach)). The dialog starts with three rows: *CSN standard*,
*CSN limit* and *Marginal I*. Use **Add Row** and **Remove Row** to change them.

### Sensitivity

![Sensitivity tab](../img/08-batch-sensitivity.png)

Tick **Enable sensitivity sweep** to repeat every variant for a range of one **Parameter** from **Min** to
**Max** in steps of **Step**. Available parameters: **Maximum cant D_max [mm]**, **Initial trial speed [km/h]**,
**Iteration step [km/h]**, **Braking deceleration [m/s²]**, **Vehicle maximum speed [km/h]** (both applied to
every vehicle), **Cant deficiency limit I [mm]**, **Cant ramp gradient n [-]** and **Cant deficiency change
rate nI [-]** (the three last ones replace the value in the norm table column of the variant's design approach).

### Optimization

![Optimization tab](../img/08-batch-optimization.png)

Each row added with **Add scenario** is one alignment optimisation scenario: **Label**, the mode for
Line-Curve-Line and for Line-Spiral-Curve-Spiral-Line, **d_max [m]**, **L_min [m]**, **L_k,max [m]**, **R_max
on**, **R_max [m]** and **Ratio C [%]** (see [Alignment optimisation](05-optimisation.md)). **Include baseline
scenario (no optimization)** also runs every variant on the imported alignment. **Remove** deletes the selected
scenario.

### Output

![Output tab](../img/08-batch-output.png)

- **Calculation mode** – **Design** or **As built** (see [chapter 4](04-cant-design.md#design-and-as-built-calculation)).
- **Design profile** – the profile the cant is designed for: `I100`, `I130`, `I150` (default) or `K`. The
  dashboard plots and the summary figures refer to this profile.
- **Run vehicle simulation for every variant** – on by default; without it only the cant design runs.
- **Export formats** – the file types used later by **Export ZIP**: **Text (.txt)**, **CSV (.csv)**,
  **Markdown (.md)**, **PDF (.pdf)**, **LaTeX (.tex)**, **PNG image (.png)** and **SVG vector (.svg)**.

### Number of variants

The number of variants is: stopping patterns × design approaches × sweep values × optimisation scenarios (the
baseline scenario counts as one). Three patterns and three approaches without a sweep give 9 variants.

### Presets

**Save preset...** writes the whole configuration (files, patterns, approaches, sweep, scenarios, output) to a
JSON file; **Load preset...** fills the dialog from such a file. A preset contains the paths of the LandXML
files, so it works on another computer only if the files are in the same place.

## Running a batch

After **Run**, the **Batch processing** window shows the progress and one line per finished variant, for example
*[4/9] Project · Sp | CSN standard*. The rest of the application stays usable, but the calculation commands are
disabled until the batch ends.

- **Cancel** stops the batch after the variant that is running (*Finishing current variant...*). The finished
  variants are kept.
- At the end the window says *Batch completed* (or *Batch cancelled*); click **Close**. If some variants failed,
  a message says how many.

![Batch progress window after nine variants](../img/08-batch-progress.png)

## Variant comparison dashboard

When the batch ends, the central view switches to the **Variant comparison** dashboard (also **Batch** ›
**Compare**, or **View** › **Central view**).

![Variant comparison dashboard with nine variants, design profile I130](../img/08-variant-dashboard.png)

- The list on the left shows every variant in its own colour. Untick a variant to hide it. Failed or cancelled
  variants are greyed out with their status.
- **Speed profile v(s)** overlays the permissible speed of the design profile of every variant;
  **Cant deficiency I(s)** overlays its cant deficiency. Both plots share the chainage axis and the cursor.
- **Summary** lists for each variant **Max design speed**, **Max achieved speed**, **Total travel time**,
  **Max I [mm]**, **Max D [mm]** and **Max slew [m]** (the last one only for optimisation scenarios).
- **Inter-station travel times** compares the running time of every segment between stops. A segment that is
  not part of a variant's stopping pattern shows `--:--` for that variant.

The achieved speed and the travel times are those of **vehicle 1** of the project. If vehicle 1 is not
certified for the chosen **Design profile** (its **Max cant deficiency I [mm]:** is lower than the profile's),
its run is discarded and these columns show `-` and `--:--`. Choose a lower design profile, or make a certified
vehicle vehicle 1, in that case. The figure above uses the design profile `I130` because vehicle 1, the
**DMU BR 650 (CD 840)**, is certified up to 130 mm.

To look at one variant in detail, open the **View** tab, choose it in the **Batch variant** list and click
**Load variant into viewport**. The variant's alignment, cant and results are loaded into the normal plots,
map and statistics.

## Exporting the batch to a ZIP archive

1. On the **Batch** tab, click **Export ZIP**.
2. Choose a folder and a file name. The suggested name is `COYPU_batch_<configuration name>_<date>-<time>.zip`.
3. Click **Save** and wait until the archive is written.

The archive contains:

| Path in the ZIP | Content |
|---|---|
| `README.txt`, `batchConfig.json`, `manifest.json` | Overview, the batch configuration and the list of variants with their folders. |
| `comparison/variantMatrix.csv`, `comparison/travelTimeMatrix.csv` | Key figures and inter-station travel times of all variants. |
| `comparison/speedProfileMatrix.csv`, `comparison/cantDeficiencyMatrix.csv` | Speed and cant deficiency of all variants on a common chainage grid. |
| `comparison/comparisonReport.txt` / `.pdf` / `.tex` | Comparison report, in the chosen report formats. |
| `comparison/plots/` | The dashboard plots as PNG and/or SVG, if chosen. |
| `track/mergedAlignment.csv`, `track/junctions.csv`, `track/sourceFiles.txt` | The joined alignment, its junctions and the source files. |
| `variants/<id>_<label>/` | Per variant: `variantSpec.json`, the calculation protocol (`calculationProtocol.txt` / `.pdf` / `.tex`) and the data `data/speedProfile.csv`, `data/cantProfile.csv`, `data/kinematics_V1.csv` …; a failed variant has `error.txt` instead. |

The CSV data files are always written, whether **CSV (.csv)** is ticked or not. **Markdown (.md)** is offered
in the dialog, but the archive contains no Markdown files. The batch results are kept only while COYPU is open: they are not
saved in the `.coypu` project, so export the ZIP before you close the application.

---

[Contents](index.md) · Previous: [Run simulation, plots and travel times](07-simulation.md) · Next: [Projects, exports and settings](09-projects-and-exports.md)

# 8 Batch calculation and comparison of variants

[Contents](index.md) · Previous: [Calculation of the run, charts and running times](07-simulation.md) · Next: [Projects, exports and settings](09-projects-and-exports.md)

A batch runs many variants of one line unattended and compares them: several stopping patterns, several design
approaches, optionally a range of values of one quantity and optionally alignment optimisations. Every variant is
calculated on its own copy of the data in the background, so the open project is not changed and a failed
variant does not stop the others.

The commands are on the **Batch** tab:

![Batch tab of the ribbon](../img/08-ribbon-batch.png)

| Button | What it does | Shortcut |
|---|---|---|
| **Run batch…** | Opens the window **Calculate variants**. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> |
| **Compare variants** | Shows the comparison of the calculated variants. | <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> |
| **Shown variant**, **Load variant** | Loads one variant into the sheet, the map and the statistics. | – |
| **Export ZIP…** | Saves the results of all variants to one archive. | – |

## Setting up a batch

1. Optional: open the project whose vehicles, stops and settings the batch should use. The batch takes the
   project's settings (limits, vehicles, …) as its base.
2. On the **Batch** tab, click **Run batch…**. The **Calculate variants** window opens.
3. Type a **Name of the variant set**. It is used in the name of the ZIP export.
4. Go through the six parts in the list on the left, as described below. Under the name of each part is its content.
5. Check the table **Number of variants** at the bottom. It shows how many variants each part gives and how many will
   be calculated. If something is missing, the window says what (for example *Add at least one LandXML file*).
6. Click **Calculate variants**.

### Line

![Window Calculate variants, part Line](../img/08-batch-line.png)

- **Add files…** adds one or more LandXML files. **Remove**, **Move up** and **Move down** edit the list.
  Several files are joined end to end in the order of the list.
- **Coordinate system** – the EPSG code of the files (default `EPSG:5514`).
- **Chainage** – **Join the files one after another**: the first file starts at 0 km and each further file continues
  at the chainage where the previous one ends; **Keep as in the files**: the chainages of the files are kept.

From every file the first alignment is used.

If two joined files are more than 100 m apart, a warning names the junction (*There is a large gap between the joined files*).

### Stopping patterns

![Part Stopping patterns with the three patterns of the project](../img/08-batch-stopping-patterns.png)

- **Add stopping pattern…** reads one or more stops CSV files. A file with a named header (the format COYPU
  exports) adds up to three patterns, *file · Os*, *file · Sp* and *file · Ex*; each needs at least two stops. A
  file in the older format (chainage, dwell time, name) adds one pattern.
- **Add project patterns (Os/Sp/Ex)** adds the patterns of the open project that have at least two stops.
  Clicking it again replaces them instead of adding them twice.
- **Remove** removes the selected pattern.

### Design approaches

![Part Design approaches with the three default rows](../img/08-batch-design-approaches.png)

Each row is one design approach: a **Name** and the column of the limits used for I, ΔI, n and nI (**Standard**,
**Limit** or **Minimum or maximum**, as in the **Design approach** window of
[chapter 4](04-cant-design.md#design-approach)). The window starts with three rows: *Standard values*, *Limit values*
and *Maximum I*. Use **Add row** and **Remove row** to change them.

### Sensitivity analysis

![Part Sensitivity analysis](../img/08-batch-sensitivity.png)

Tick **Vary one parameter** to repeat every variant for a range of one **Quantity** from **From** to
**To** in steps of **Step**. Available quantities: **Maximum cant D max [mm]**, **Initial trial speed [km/h]**,
**Speed reduction step [km/h]**, **Braking deceleration [m/s²]**, **Maximum vehicle speed [km/h]** (both applied to
every vehicle), **Limit cant deficiency I [mm]**, **Cant gradient factor n [–]** and **Cant deficiency change factor nI [–]** (the last three replace the value in the column of the limits used by the design approach of the variant).

### Optimisation

![Part Optimisation](../img/08-batch-optimization.png)

Each row added with **Add optimisation** is one alignment optimisation: its **Name**, what may change in curves without and with transitions, **d max [m]**, **L min [m]**, **Lk max [m]**, **Limit R**, **R max [m]** and **Radius share [%]** (see [Alignment optimisation](05-optimisation.md)). **Also add the variant without optimisation** also runs every variant on the imported alignment. **Remove** deletes the selected row.

### Output

![Part Output](../img/08-batch-output.png)

- **Cant** – the designed cant or the as-built one (see [chapter 4](04-cant-design.md#design-and-as-built-calculation)).
- **Permitted speeds** – the speed profile the cant is designed for: V100, V130, V150 (default) or VK. The charts and
  the summary of the comparison refer to this profile.
- **Calculate the run for every variant** – on by default; without it only the cant design runs.
- **Export formats** – the file types used later by **Export ZIP…**: **Text (.txt)**, **CSV (.csv)**,
  **Markdown (.md)**, **PDF (.pdf)**, **LaTeX (.tex)**, **PNG image (.png)** and **SVG vector image (.svg)**.

### Number of variants

The number of variants is: stopping patterns × design approaches × values of the sensitivity analysis × optimisations
(the variant without optimisation counts as one). Three patterns and three approaches alone give 9 variants.

### Presets

**Save preset…** writes the whole configuration (files, patterns, approaches, sensitivity, optimisations, output) to a
JSON file; **Load preset…** fills the window from such a file. A preset contains the paths of the LandXML
files, so it works on another computer only if the files are in the same place.

## Running a batch

The status bar shows the progress, for example *Calculating variant 2 of 9, Project · Os | Limit values*. The rest of
the application stays usable, but no other calculation can be started until the batch ends.

- **Stop** ends the batch after the variant that is being calculated (*Finishing the current variant…*). The finished
  variants are kept.
- At the end the status bar says *Variants calculated*, or *Variant calculation cancelled*. If some variants failed, a
  message says how many.

![Main window while nine variants are being calculated, with the progress in the status bar](../img/08-running.png)

## Comparison of variants

When the batch ends, the window shows the page **Compare variants** (also **Batch** › **Compare variants** or **View** ›
**Compare variants**).

![Comparison of nine variants for the permitted speeds V130](../img/08-variant-dashboard.png)

- The list on the left shows every variant in its own colour. Untick a variant to hide it. Failed or cancelled
  variants are greyed out with their status.
- **Speed v [km/h]** shows the permitted speed of every variant and
  **Cant deficiency I [mm]** its cant deficiency. Both charts share the chainage axis and the cursor.
- **Summary** lists for each variant **Maximum permitted speed**, **Maximum run speed**, **Running time, whole line**,
  **Maximum I [mm]**, **Maximum D [mm]** and **Maximum shift [m]** (the last one only for optimisations).
- **Running times between stops** compares the running time of every segment between stops. A segment that is
  not part of a variant's stopping pattern shows `--:--` for that variant.

The run speed and the running times are those of **vehicle 1** of the project. If vehicle 1 is not approved for the chosen
**Permitted speeds** (its **Maximum cant deficiency I [mm]** is lower than the one of the profile), these columns show
`-` and `--:--`. In that case choose a lower profile, or put an approved vehicle in the first place. The figure above
uses V130, because vehicle 1, the **DMU BR 650 (CD 840)**, is approved up to 130 mm.

To look at one variant in detail, choose it in the **Shown variant** list on the **Batch** tab and click **Load
variant**. The alignment, cant and results of the variant are loaded into the sheet, the map and the statistics.

## Exporting the batch to a ZIP archive

1. On the **Batch** tab, click **Export ZIP…**.
2. Choose a folder and a file name. The suggested name is `COYPU_batch_<configuration name>_<date>-<time>.zip`.
3. Save it and wait until the archive is written.

The archive contains:

| Path in the ZIP | Content |
|---|---|
| `README.txt`, `batchConfig.json`, `manifest.json` | Overview, the batch configuration and the list of variants with their folders. |
| `comparison/variantMatrix.csv`, `comparison/travelTimeMatrix.csv` | Key figures and inter-station travel times of all variants. |
| `comparison/speedProfileMatrix.csv`, `comparison/cantDeficiencyMatrix.csv` | Speed and cant deficiency of all variants on a common chainage grid. |
| `comparison/comparisonReport.txt` / `.pdf` / `.tex` | Comparison report, in the chosen report formats. |
| `comparison/plots/` | The charts of the comparison as PNG and/or SVG, if chosen. |
| `track/mergedAlignment.csv`, `track/junctions.csv`, `track/sourceFiles.txt` | The joined alignment, its junctions and the source files. |
| `variants/<id>_<label>/` | Per variant: `variantSpec.json`, the calculation protocol (`calculationProtocol.txt` / `.pdf` / `.tex`) and the data `data/speedProfile.csv`, `data/cantProfile.csv`, `data/kinematics_V1.csv` …; a failed variant has `error.txt` instead. |

The CSV data files are always written, whether **CSV (.csv)** is ticked or not. **Markdown (.md)** is offered in the window, but the archive contains no Markdown files. The batch results are kept only while COYPU is open: they are not
saved in the `.coypu` project, so export the ZIP before you close the application.

---

[Contents](index.md) · Previous: [Calculation of the run, charts and running times](07-simulation.md) · Next: [Projects, exports and settings](09-projects-and-exports.md)

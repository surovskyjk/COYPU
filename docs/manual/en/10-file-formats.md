# 10 File formats

[Contents](index.md) · Previous: [Projects, exports and settings](09-projects-and-exports.md) · Next: [Troubleshooting and FAQ](11-troubleshooting.md)

This chapter lists the files COYPU reads and writes. All text files are UTF-8.

| Extension | Content | Read | Written |
|---|---|---|---|
| `.xml` | LandXML alignment | **Project** › **Open** / **Append** › **LandXML**, batch track sources | **Project** › **Export** › **LandXML** |
| `.xml` | XML TTP line speeds | **Project** › **Open** / **Append** › **XML TTP** | – |
| `.coypu` | COYPU project | **Open**, **Recent Projects** | **Save**, **Save As** |
| `.coypu.bak` | recovery snapshot | at start, after a confirmation | every five minutes while there are unsaved changes |
| `.csv` | norm limits, manual speed limits, vehicles, stops | the **Import** buttons of the dialogs | the **Export** buttons of the dialogs |
| `.csv` | reports, scenario matrix, slew summary, plot data | – | the export commands |
| `.txt`, `.pdf`, `.md`, `.tex` | reports | – | the report exports |
| `.png`, `.svg` | plots | – | the context menu of a plot, the batch ZIP |
| `.json` | presets, batch presets | **Import** (**Presets**), **Load preset...** | **Export** (**Presets**), **Save preset...** |
| `.zip` | batch results | – | **Batch** › **Export ZIP** |

## LandXML

COYPU reads LandXML files (version 1.2 is the version it writes) and recognises them by the root element
`LandXML`. From the alignment you choose it reads:

- the horizontal geometry: `Line`, `Spiral` and `Curve` elements of `CoordGeom` with their `staStart`, length,
  radii and the `Start`, `End`, `PI` and `Center` points,
- the cant: every `CantStation` with `station` and `appliedCant` (mm); without cant stations the cant is zero,
- the vertical profile: the station and elevation of every `PVI` and `CircCurve`; without a profile the track
  is level.

Stations are in metres in the file and are shown in kilometres in COYPU. The coordinate system is not taken
from the file: set it in **Map Settings** before loading (see [The map](03-loading-and-map.md#the-map)).

The LandXML export is described in
[Exporting the alignment to LandXML](09-projects-and-exports.md#exporting-the-alignment-to-landxml).

## XML TTP

XML TTP files are recognised by the root element `ArrayOfTab6b`. COYPU reads every speed sign: its position
from the element `umisteni` (km, a decimal comma is allowed) and its speed from `rychlostnikN` (km/h). Entries
that are not numbers are skipped.

## Norm limit tables CSV

**Track Geometry Settings** › **Export to CSV** writes all four tables into one comma-separated file. The first
row is the header `Section,Col1,Col2,Col3,Col4,Col5,Col6,Col7,Col8`. Every further row starts with the table
name and continues with the columns of that table in the order of the dialog:

| First column | Further columns |
|---|---|
| `I` | V_from, V_to [km/h], I_std, I_lim, I_max [mm] |
| `DI` | V_from, V_to [km/h], dI_std, dI_lim, dI_max [mm] |
| `nLin` | V_from, V_to [km/h], n_n / V, n_n, n_lim / V, n_lim, n_min / V, n_min [-] |
| `nILin` | V_from, V_to [km/h], nI_n / V, nI_lim / V, nI_min / V [-] |

Example (the first rows of the default values):

```csv
Section,Col1,Col2,Col3,Col4,Col5,Col6,Col7,Col8
I,0,79,80,100,130
DI,0,100,50,85,100
nLin,0,80,10,500,6,500,6,400
nILin,0,160,10,4,4
```

**Import from CSV** reads the same layout. Rows of an unknown table or with too few columns are skipped; a
table that has no rows in the file keeps its current values.

## Manual speed limits CSV

**Speed Limits Settings** › **Export to CSV** writes the header `Station,Speed` and one row per limit:
stationing [km] and speed limit [km/h]. **Import from CSV** skips the first row and reads the first two
columns of every other row.

## Vehicle CSV

Every vehicle of the catalog is one comma-separated file in the `vehicles` folder; **Export vehicle to CSV** and
**Import vehicle from CSV** in **Vehicle Settings** use the same format. The first row is the header
`Section,Col1,Col2,Col3,Col4,Col5,Col6`. Further rows:

| First column | Further columns | Meaning |
|---|---|---|
| `Meta` | key, value | `vehicleName`, `maxSpeedKmh` [km/h], `massTonnes` [t], `lengthM` [m], `brakeDecelMs2` [m/s²], `maxTractiveForceKN` [kN], `rotMassFactor` [-], `maxCantDeficiencyMm` [mm] |
| `Param` | name, rotating mass coefficient, mass [t], length [m] | vehicle parameters |
| `Res` | name, A, B, C | running resistance o = A + B·v + C·v² [N/kN], v in km/h |
| `Trac` | name, V_from, V_to [km/h], b0, b1, b2 | one speed band of the tractive effort F = b0 + b1·v + b2·v² [kN] |

Example (shortened from a bundled vehicle):

```csv
Section,Col1,Col2,Col3,Col4,Col5,Col6
Meta,vehicleName,DMU BR 650 (CD 840)
Meta,maxSpeedKmh,120
Meta,massTonnes,48.5
Meta,lengthM,25.5
Meta,brakeDecelMs2,0.45
Meta,maxTractiveForceKN,68.0
Meta,maxCantDeficiencyMm,130
Param,DMU BR 650 (CD 840),1.04,48.5,25.5
Res,DMU BR 650 (CD 840),1.631,0,0.000601
Trac,DMU BR 650 (CD 840),0,21.3,68,0,0
Trac,DMU BR 650 (CD 840),21.3,37.8,111.8909091,-2.060606061,0
```

The `Meta` rows are optional; where they are missing, the name, mass and length come from the `Param` row,
the braking deceleration is 0.45 m/s², the maximum cant deficiency 150 mm, the rotating mass coefficient 1.08,
and the maximum speed is the upper end of the last `Trac` band. Where a `Meta` row and the `Param` row disagree,
the `Meta` row wins.

## Stops CSV

**Stops Settings** › **Export to CSV** writes this header and one row per stop:

```csv
stopName,stationingKm,dwellTimeS,municipalityName,population,stopInOs,stopInSp,stopInEx
Neratovice,0.376,30,,,1,1,1
Chlumín,5.038,30,,,1,0,0
Netřeba,7.611,30,,,1,0,0
```

| Column | Content |
|---|---|
| `stopName` | name of the stop |
| `stationingKm` | chainage [km] |
| `dwellTimeS` | dwell time [s] |
| `municipalityName`, `population` | optional; the population drives the automatic Sp rule |
| `stopInOs`, `stopInSp`, `stopInEx` | `1` = the stop is in the pattern, `0` = it is not |

**Import from CSV** (and **Add stopping pattern...** in the batch) is tolerant:

- the separator is detected: semicolon, tab or comma; a decimal comma is accepted,
- the column order does not matter, and other spellings of the header are accepted, for example `name`,
  `chainage`, `km`, `dwell`, `municipality`, `obec`, `inhabitants`, `obyvatel`, `Os`, `Sp`, `Ex` (upper or
  lower case, spaces and underscores ignored),
- pattern flags may be `1`/`0`, `true`/`false`, `yes`/`no`, `ano`/`ne`, `x`; an empty flag means that the
  automatic rule decides (see [Stops and stopping patterns](06-vehicles-and-stops.md#stops-and-stopping-patterns));
  a flag that contradicts the rule is kept as a manual override,
- a missing dwell time is replaced by the **Default Dwell Time [s]**,
- a file without a recognisable header is read in the older format: chainage [km], dwell time [s], name, for
  example:

  ```csv
  Station,Dwell Time,Name
  0.376,30,Neratovice
  5.038,30,Chlumín
  ```

## Scenario matrix CSV

**Export scenario matrix to CSV** (default name `scenario_matrix.csv`) writes one row per leg of every scenario
(and one row for a scenario without legs). The first 13 columns describe the scenario and repeat on each of its
rows, the last 8 describe the leg:

| Column | Content |
|---|---|
| `scenarioId` | `<profile>\|v<vehicle index>\|<pattern>\|<direction>`, for example `150\|v0\|Os\|forward` |
| `profileKey` | `TTP`, `100`, `130`, `150` or `K` |
| `vehicleIndex`, `vehicleName` | vehicle slot (0 = vehicle 1) and its name |
| `patternKey` | `Os`, `Sp` or `Ex` |
| `direction`, `directionLabel` | `forward` (rising chainage) or `reverse`, and its label |
| `status` | `ok`, `notCertified`, `zeroSpeedSection`, `noTrackData`, `tooFewStops` or `trainTooLong` |
| `rawTotalRunS`, `rawOriginDestS`, `rawRunningS`, `dwellTotalS`, `scheduledOriginDestS` | times of the whole run [s] |
| `fromStopId`, `toStopId` | stop identifiers (`s001`, …) of the leg |
| `fromStationingKm`, `toStationingKm`, `lengthKm` | position and length of the leg [km] |
| `rawRunS`, `scheduledRunS`, `dwellAtToS` | raw and scheduled running time of the leg and the dwell time at its end [s] |

## COYPU project file

A `.coypu` file is a ZIP archive:

| Entry | Content |
|---|---|
| `project.json` | the whole project state (format version 2): project properties, alignment, stops, settings and vehicles, calculated results, window and map state |
| `assets/<number>_<file name>` | the text of every imported LandXML and XML TTP file |
| `karto/dataset.json` | the dataset for COYPU Karto (schema version 1), if it could be built |

`karto/dataset.json` is a compact JSON object with the units (chainage in km, lengths in m, times in s, speeds in
km/h) and the blocks `line`, `crs`, `centerline` (every 10 m, with latitude/longitude and source coordinates),
`chainageMap`, `keyPoints`, `stops`, `stopPatterns`, `speedProfiles`, `vehicles` and `travelTimes` (the scenario
matrix; `status` is `missing` when no matrix has been run, `stale` when it is out of date). COYPU itself never
reads this entry.

A recovery snapshot (`.coypu.bak`) has the same format.

## Presets and batch presets

- **Presets** (**Settings** tab) are JSON files with the window layout, the theme, the units, the command list
  with aliases and shortcuts, the floating command box setting and the catalog names of the vehicles.
- **Batch presets** (**Save preset...** in **Batch Processing**) are JSON files with the whole batch
  configuration, including the paths of the LandXML files and the stops of every stopping pattern.

## Reports

The geometry report and the vehicle report can be saved as Text (`.txt`), PDF, Markdown (`.md`), LaTeX
(`.tex`) or CSV. In the CSV of the geometry report every line of the report is one row of a single column; the
CSV of the vehicle report contains the table of the run with every computed point. The structure of the
batch ZIP is described in [chapter 8](08-batch.md#exporting-the-batch-to-a-zip-archive).

---

[Contents](index.md) · Previous: [Projects, exports and settings](09-projects-and-exports.md) · Next: [Troubleshooting and FAQ](11-troubleshooting.md)

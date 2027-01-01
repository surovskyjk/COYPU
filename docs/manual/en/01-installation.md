# 1 Installation

[Contents](index.md) · Next: [Quick start](02-quick-start.md)

## System requirements

- **Windows.** The released build is a single executable, `COYPU.exe`. No installer and no administrator
  rights are needed.
- **An internet connection while you use the map.** The map is a web page shown inside the application: it
  loads its map library from public servers and the basemap tiles from OpenStreetMap, ČÚZK or CARTO. All
  calculations work offline; only the map stays empty without a connection.
- **A folder you can write to** for `COYPU.exe` (for example a folder inside *Documents*). COYPU saves some
  of its configuration next to the executable (see [Where settings and data live](#where-settings-and-data-live)).

To run COYPU from the source code instead (on any system where PySide6 with Qt WebEngine is available), you
need Python and Git; Python 3.14 was used during development. Install the pinned dependencies and start
`main.py`:

```
pip install -r requirements.txt
python main.py
```

## Download

1. Open the COYPU repository on GitHub and click **Releases** in the right-hand column.
2. In the latest release, download the asset `COYPU.exe`.
3. Move `COYPU.exe` to the folder where you want to keep it.

COYPU can also be installed and updated from COYPU Launcher once that tool is released.

## First start

1. Double-click `COYPU.exe`.
2. The build is not code-signed, so Windows SmartScreen may show a warning first. Click **More info** and then
   **Run anyway**.
3. The main window opens with an empty project. The ribbon is at the top, the **Workflow** panel and the XML
   source panels on the left, the map in the middle, the **Plots - Profile**, **Plots - Kinematics**, **Track
   Statistics** and **Scenario matrix** panels on the right and the **Track geometry and speed profile**
   panel at the bottom. The status bar shows the engine state, the chainage under the cursor, the active
   theme and a **Command...** field.

![COYPU main window after the first start, with an empty project and the OpenStreetMap basemap](../img/01-first-start.png)

4. The interface starts in English. To switch the language, open the **Settings** tab and click
   **Čeština**, **English** or **Deutsch** in the **Language** group. The choice is remembered.
5. If COYPU was not closed properly last time, it asks **Recover Project** – *An unsaved recovery snapshot
   was found. Restore it?* Click **Yes** to reopen the work from the last snapshot (it opens as an unsaved
   project), or **No** to delete the snapshot.

The window layout, the language, the theme and the speed units are restored at the next start. To return to
the original arrangement of the panels, use **View** tab › **Layout** group › **Reset**.

## Where settings and data live

| What | Where |
|---|---|
| Language, window layout, theme, speed units, list of recent projects | Windows registry, `HKEY_CURRENT_USER\Software\COYPU\COYPU` (Qt settings of the application) |
| Your keyboard shortcuts and command aliases | `config\shortcuts.json` in the folder of `COYPU.exe`, written the first time you click **OK** in the **Shortcuts** dialog |
| Your own vehicle files | `vehicles\` in the folder of `COYPU.exe`; every `.csv` placed there appears in the vehicle catalog at the next start |
| Presets export (suggested location) | `config\presets.json` in the folder of `COYPU.exe` |
| Recovery snapshot of a saved project | `<project name>.coypu.bak` next to the project file |
| Recovery snapshot of a project that was never saved | `config\untitled.coypu.bak` in the folder of `COYPU.exe` |
| CARTO basemap API key | Windows Credential Manager, entry of the service `COYPU` (never in project files) |
| Your projects, reports and exports | wherever you save them |

A recovery snapshot is written every five minutes while the project has unsaved changes. It is deleted when
you close COYPU normally.

## Version

The version number is shown in the file properties of `COYPU.exe` (right-click › **Properties** › **Details**).
COYPU also writes it into every saved `.coypu` project and into the header of exported LandXML files.

## Update

1. Close COYPU.
2. Download the new `COYPU.exe` from the latest release.
3. Replace the old `COYPU.exe` with the new one in the same folder.

Your settings in the registry and the `config\` and `vehicles\` folders next to the executable stay as they
are. A project written in a newer project format than your COYPU knows is refused, so keep the older
version around only for projects it saved itself.

## Uninstall

1. Delete `COYPU.exe` and, if present, the `config\` and `vehicles\` folders next to it.
2. Optional: delete the registry key `HKEY_CURRENT_USER\Software\COYPU\COYPU`.
3. Optional: if you stored a CARTO key, remove the `COYPU` entry in Windows Credential Manager, or clear the
   **CARTO API key** field in **Map Settings** before you delete the program.

---

[Contents](index.md) · Next: [Quick start](02-quick-start.md)

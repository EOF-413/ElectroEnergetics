# Voltworks

Voltworks is a standalone Python desktop application with two interfaces:
`classic` and `modern`. Both use the same project model and save format.

## Requirements

- Python 3.11
- Arcade 3.3.3
- Tk support in the Python installation for native project file dialogs

## Architecture

- `model/components/` contains one electrical definition module per board component; `registry.py` is the shared lookup.
- `model/electrical_simulation/` separates power sources, results, board connectivity, topology, and simulation.
- `model/electrical.py` remains the stable import facade for the electrical API.
- `controller/operations/` groups editor actions by responsibility. `EditorController` composes these operations behind one API.
- `view/modern/` and `view/classic/` own their layouts, while shared rendering and interaction helpers live in `view/`.
- The Model has no Arcade dependency; both interfaces use the same project model and save format.

## Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py modern
```

Use `classic` instead of `modern` to start the Classic interface. Ensure the
Python installer includes Tcl/Tk.

## Linux and macOS

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py modern
```

Use `classic` instead of `modern` to start the Classic interface. On Linux,
install the distribution's Tk package if `tkinter` is not included with Python.
On macOS, use a Python distribution that includes Tcl/Tk.

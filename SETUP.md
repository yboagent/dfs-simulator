# Setup Instructions

## Install Python

Download Python 3.10+ from: https://www.python.org/downloads/

**During installation:**
- ✅ Check "Add Python to PATH"
- ✅ Check "pip"

## Install Dependencies

```bash
pip install numpy
```

Or use requirements:

```bash
pip install -r requirements.txt
```

## Run Simulation

```bash
python main.py
```

## Verify Setup

```bash
python -c "import numpy; print(numpy.__version__)"
```

Should print NumPy version (e.g., `1.24.0`).

---

Once Python is installed, the simulator will run 10,000 simulations in ~1-3 seconds.

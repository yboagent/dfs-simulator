# DFS Fantasy Football Simulator - MVP

A lightweight Monte Carlo simulation engine for DFS fantasy football projections.

## Features

- ✅ Game-level simulation (team aggregates, not play-by-play)
- ✅ Probabilistic player usage models
- ✅ Basic QB-WR stacking correlation
- ✅ 10,000 simulations in seconds
- ✅ Structured JSON output
- ✅ Clean, extensible architecture

## Quick Start

```bash
cd dfs_simulator
python main.py
```

Results saved to `simulation_results.json`.

## Architecture

```
config.py      → GameConfig, TeamConfig, PlayerConfig
simulator.py   → DFSSimulator (core Monte Carlo engine)
main.py        → Entry point with sample game
```

## Configuration

Edit `main.py` to customize:

- Vegas implied totals
- Player usage distributions
- Team play volume
- Pass/rush rates
- Efficiency parameters

## Output Format

```json
{
  "n_simulations": 10000,
  "players": {
    "Patrick Mahomes": {
      "mean": 24.5,
      "median": 23.8,
      "std": 8.2,
      "p75": 29.1,
      "p90": 35.4,
      "p95": 39.8
    }
  },
  "team_scores": {
    "home": {...},
    "away": {...}
  },
  "correlations": {
    "Patrick Mahomes__Tyreek Hill": 0.42
  }
}
```

## Future Extensions

Ready to add:

- Drive-based simulation
- Game script modeling (lead/trail effects)
- Ownership simulation
- Lineup optimizer integration
- Multi-game slate support

## License

MIT

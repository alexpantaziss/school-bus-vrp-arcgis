# School bus routing with ArcGIS Pro (VRP)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25182150.svg)](https://doi.org/10.5281/zenodo.25182150)

Code, input templates and model diagram for the paper:

> Pantazis, A.; Doganis, A. *GIS-Based School Bus Route Optimization with Staggered Departure Windows: Fleet, Fuel and CO₂ Trade-Offs for a Large Private School in Attica, Greece.* Applied Sciences (submitted).

The workflow solves the morning school bus run as a Vehicle Routing Problem with Time Windows (VRPTW) and a heterogeneous fleet, using the ArcGIS Pro Network Analyst VRP solver. It reads spreadsheets that school staff can fill in, so the routes can be re-solved for any day without programming knowledge.

![ModelBuilder model](docs/modelbuilder_model.png)

## Contents

| Path | What it is | In the paper |
| --- | --- | --- |
| `scripts/vrp_school_bus.py` | Python version of the ModelBuilder tool: Excel → points → VRP layer → solve | Code S1 |
| `scripts/fuel_co2.py` | Fuel, cost and CO₂ of a solved run from route distances and per-bus consumption | Code S2 (Eq. 2) |
| `data/template_inputs.xlsx` | Input template with sheets `Orders`, `Depots`, `Routes` (fictional example values) | Table S1 |
| `data/fuel_consumption_template.csv` | Per-bus fuel consumption template (L/100 km) | |
| `docs/modelbuilder_model.svg` / `.png` | Diagram of the ModelBuilder model | Figure 2 |

The student pick-up records and bus start locations used in the paper are not included, for privacy reasons. All values in `data/` are fictional.

## Requirements

- ArcGIS Pro 3.x with the Network Analyst extension
- A network data source: ArcGIS Online (uses service credits per solve) or a local network dataset, for example one built from OpenStreetMap
- `fuel_co2.py` needs only standard Python 3

## Model

The solver minimizes the total operating cost of the fleet (paper, Eq. 1):

```
Z = Σ_r ( F_r + c^t_r · T_r + c^d_r · D_r )
```

| Symbol | ArcGIS field (Routes) | Value in the paper |
| --- | --- | --- |
| F_r, fixed cost if bus r is used | `FixedCost` | 0 |
| c^t_r, cost per minute of route duration | `CostPerUnitTime` | 1 (solver default) |
| T_r, route duration: driving, service and waiting (min) | output `TotalTime` | |
| c^d_r, cost per km | `CostPerUnitDistance` | bus fuel consumption in L/km (L/100 km ÷ 100) |
| D_r, route length (km) | output `TotalDistance` | |

Constraints: each pick-up served once; students on a bus ≤ `Capacities`; departure between `EarliestStartTime` and `LatestStartTime`; arrival at the school within its time window (07:55 to the 08:30 bell). The solver is heuristic and does not guarantee optimal solutions.

## Inputs

**Orders** (one row per pick-up point): `Name`, `Longitude`, `Latitude`, `ServiceTime` (minutes: 1 min plus 0.5 min per extra student), `PickupQuantities` (number of students).

**Depots**: the school, with its arrival window in `TimeWindowStart` and `TimeWindowEnd`, and one start point per bus.

**Routes** (one row per bus): `Name`, `StartDepotName`, `EndDepotName` (the school), `EarliestStartTime`, `LatestStartTime`, `Capacities` (seats), `CostPerUnitTime`, `CostPerUnitDistance`, `FixedCost`.

Field names follow the ArcGIS Pro VRP solver, so `Add Locations` maps them automatically. The date in the time fields must match the `--date` argument, which also sets the traffic profile day (for example a Monday).

## Usage

Run from the ArcGIS Pro Python environment:

```bat
"C:\Program Files\ArcGIS\Pro\bin\Python\scripts\propy.bat" scripts\vrp_school_bus.py ^
    --excel data\template_inputs.xlsx --gdb C:\work\vrp.gdb ^
    --date 2025-01-27 --out C:\work\solved_vrp.lyrx
```

Then export the `Routes` sublayer of the solved layer to CSV (Export Table) and run:

```bat
python scripts\fuel_co2.py routes.csv data\fuel_consumption_template.csv --price 1.494
```

CO₂ uses the IPCC 2006 default factor for diesel (2.68 kg CO₂/L). Buses without a consumption value get the fleet average.

## Scenarios in the paper

| Case | Departure window (`EarliestStartTime` to `LatestStartTime`) |
| --- | --- |
| Existing routes | Recorded stop order, start window of 2 min per bus |
| Scenario 1, re-sequencing | Current start time ±1 min |
| Scenario 2, staggered departures | 06:55 to 07:30 |

## Citation

If you use this code, please cite the paper and this repository (see `CITATION.cff`).

## License

MIT, see `LICENSE`.

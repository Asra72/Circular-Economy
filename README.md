# Vienna Circular Electrification – Illustrative Model

This repository contains a small, scenario-based Python model developed to explore
electrification pathways, renewable energy expansion, and circular battery material
flows for the city of Vienna.

The model simulates annual electricity demand growth driven by electrification and
estimates the required expansion of renewable generation and battery storage.
A simple circular economy representation is included by accounting for battery
lifetimes, recycling rates, and primary material requirements.

The focus of this work is on comparing long-term scenarios and understanding
trade-offs between investment needs and CO₂ emissions, rather than producing
precise forecasts.

## Data and assumptions
- Electricity demand starts at 7.8 TWh, the final electricity consumption of Vienna
  (7,797 GWh) in the [Energiebericht der Stadt Wien](https://www.wien.gv.at/spezial/energiebericht/energie-in-der-stadt-wien-verstehen/die-wichtigsten-entwicklungen-im-uberblick/).
- All other values (growth rates, renewable shares, costs, capacity factors, emission
  factors, material intensities) are illustrative assumptions.
- Battery storage is sized as a share of the average daily load.
- Batteries last 12 years. The 2025 stock is assumed to be evenly aged. Purchases cover
  growth and the replacement of retired batteries.
- Recycled material replaces primary material and carries 35% of its CO₂.

## Limitations
- New renewable energy is split equally between PV and wind. Hydropower, imports and
  grid limits are not modelled.
- 2025 is the starting year, so investment is counted from 2026.
- Annual energy balance only: no hourly dispatch and no optimisation.

## Scenarios
- Vienna_Base: moderate electrification and renewable expansion
- Vienna_FastElectrification: faster demand growth with higher renewable targets
- Vienna_CircularPush: stronger emphasis on battery recycling and circularity

## Requirements
- Python 3
- numpy
- pandas

## How to run
```bash
pip install -r requirements.txt
python vienna_circular_electrification.py
```

The script prints selected years and cumulative totals, and saves all years to
`vienna_circular_electrification_results.csv`.

## What the results show
In this setup, recycling lowers the CO₂ from battery materials (in Vienna_CircularPush from
66 to 47 kt over 2025-2050). This is small compared with the CO₂ from electricity supply
(about 10.5 Mt in each scenario), which depends mainly on the renewable share.

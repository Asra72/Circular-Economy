"""Illustrative electrification and battery circularity scenarios for Vienna, 2025-2050."""

import numpy as np
import pandas as pd

years = np.arange(2025, 2051)

scenarios = {
    "Vienna_Base": {
        "electrification_growth": 0.015,
        "renewables_start_2025": 0.45,
        "renewables_target_2050": 0.75,
        "battery_share_of_daily_load": 0.08,
        "recycling_start_2025": 0.15,
        "recycling_rate_2050": 0.60,
    },
    "Vienna_FastElectrification": {
        "electrification_growth": 0.025,
        "renewables_start_2025": 0.45,
        "renewables_target_2050": 0.85,
        "battery_share_of_daily_load": 0.12,
        "recycling_start_2025": 0.15,
        "recycling_rate_2050": 0.75,
    },
    "Vienna_CircularPush": {
        "electrification_growth": 0.020,
        "renewables_start_2025": 0.45,
        "renewables_target_2050": 0.80,
        "battery_share_of_daily_load": 0.10,
        "recycling_start_2025": 0.20,
        "recycling_rate_2050": 0.85,
    },
}

# Final electricity consumption in Vienna: 7,797 GWh (Energiebericht der Stadt Wien).
# Used as the 2025 starting point.
base_demand_twh_2025 = 7.8

# Emission factor of the non-renewable part of supply (illustrative)
residual_emissions_t_per_mwh_2025 = 0.18
residual_emissions_t_per_mwh_2050 = 0.03

pv_cf = 0.14
wind_cf = 0.27

pv_capex_eur_per_kw = 650
wind_capex_eur_per_kw = 1200
battery_capex_eur_per_kwh = 180

battery_lifetime_years = 12

kwh_per_twh = 1e9
hours_per_year = 8760
days_per_year = 365

materials_kg_per_kwh = {
    "Li": 0.10,
    "Ni": 0.60,
    "Co": 0.12,
}

primary_material_co2_kg_per_kg = {
    "Li": 8.0,
    "Ni": 12.0,
    "Co": 18.0,
}

# CO2 of recycled material relative to primary material
recycled_material_co2_factor = 0.35


def linear_path(start, target):
    """Linear path from the 2025 value to the 2050 value."""
    return np.interp(years, [years[0], years[-1]], [start, target])


def capacity_needed_gw(energy_twh, cf):
    mwh = energy_twh * 1e6
    return mwh / (hours_per_year * cf) / 1e3


def battery_flows(stock_kwh):
    """Annual battery purchases and retirements that keep the required stock.

    The 2025 stock is assumed to be evenly aged, so 1/lifetime of it retires
    each year. Batteries bought in the model retire after one lifetime.
    Purchases cover both stock growth and the replacement of retired batteries.
    """
    inflow = np.zeros(len(years))
    outflow = np.zeros(len(years))
    for i in range(1, len(years)):
        if i <= battery_lifetime_years:
            outflow[i] = stock_kwh[0] / battery_lifetime_years
        else:
            outflow[i] = inflow[i - battery_lifetime_years]
        inflow[i] = stock_kwh[i] - stock_kwh[i - 1] + outflow[i]
    return inflow, outflow


def material_co2_t(inflow_kwh, recycled_kwh):
    """CO2 of battery materials. Recycled material replaces primary material."""
    used_recycled_kwh = np.minimum(recycled_kwh, inflow_kwh)
    primary_kwh = inflow_kwh - used_recycled_kwh
    total_kg = np.zeros(len(years))
    for m, kg_per_kwh in materials_kg_per_kwh.items():
        co2 = primary_material_co2_kg_per_kg[m]
        total_kg += kg_per_kwh * co2 * (
            primary_kwh + used_recycled_kwh * recycled_material_co2_factor
        )
    return total_kg / 1000.0


def run_scenario(name, p):
    demand = base_demand_twh_2025 * (1 + p["electrification_growth"]) ** (years - years[0])
    re_share = linear_path(p["renewables_start_2025"], p["renewables_target_2050"])
    rec_rate = linear_path(p["recycling_start_2025"], p["recycling_rate_2050"])
    residual_em = linear_path(
        residual_emissions_t_per_mwh_2025, residual_emissions_t_per_mwh_2050
    )

    re_energy = demand * re_share
    nonre_energy = demand - re_energy

    # new renewable energy is split equally between PV and wind
    pv_gw = capacity_needed_gw(0.5 * re_energy, pv_cf)
    wind_gw = capacity_needed_gw(0.5 * re_energy, wind_cf)
    pv_new_gw = np.diff(pv_gw, prepend=pv_gw[0])
    wind_new_gw = np.diff(wind_gw, prepend=wind_gw[0])

    # storage is sized as a share of the average DAILY load
    battery_kwh = demand / days_per_year * p["battery_share_of_daily_load"] * kwh_per_twh
    batt_inflow_kwh, batt_outflow_kwh = battery_flows(battery_kwh)

    recycled_kwh = batt_outflow_kwh * rec_rate
    not_recycled_kwh = batt_outflow_kwh - recycled_kwh

    co2_supply_t = nonre_energy * 1e6 * residual_em
    co2_materials_t = material_co2_t(batt_inflow_kwh, recycled_kwh)

    pv_cost = pv_new_gw * 1e6 * pv_capex_eur_per_kw
    wind_cost = wind_new_gw * 1e6 * wind_capex_eur_per_kw
    batt_cost = batt_inflow_kwh * battery_capex_eur_per_kwh

    return pd.DataFrame({
        "year": years,
        "scenario": name,
        "demand_twh": demand,
        "renewables_share": re_share,
        "battery_stock_gwh": battery_kwh / 1e6,
        "battery_purchases_gwh": batt_inflow_kwh / 1e6,
        "battery_recycled_gwh": recycled_kwh / 1e6,
        "battery_not_recycled_gwh": not_recycled_kwh / 1e6,
        "co2_supply_t": co2_supply_t,
        "co2_materials_t": co2_materials_t,
        "co2_total_t": co2_supply_t + co2_materials_t,
        "capex_total_eur": pv_cost + wind_cost + batt_cost,
    })


def main():
    df = pd.concat(
        [run_scenario(name, p) for name, p in scenarios.items()], ignore_index=True
    )
    print(df[df["year"].isin([2025, 2030, 2040, 2050])].round(3).to_string(index=False))

    totals = df.groupby("scenario", sort=False)[
        ["co2_supply_t", "co2_materials_t", "co2_total_t", "capex_total_eur"]
    ].sum()
    print("\nCumulative 2025-2050")
    print(totals.round(0).to_string())

    df.to_csv("vienna_circular_electrification_results.csv", index=False)
    print("\nSaved: vienna_circular_electrification_results.csv")


if __name__ == "__main__":
    main()

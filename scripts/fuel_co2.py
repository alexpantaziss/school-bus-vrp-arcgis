# -*- coding: utf-8 -*-
"""
Fuel, cost and CO2 of a solved school bus run.

Inputs
  routes CSV       : exported Routes sublayer of the solved VRP layer, with at
                     least the columns Name and TotalDistance (metres, as set in
                     vrp_school_bus.py) and OrderCount. Routes with OrderCount 0
                     (unused buses) are skipped.
  consumption CSV  : Name,LitresPer100km  (one row per bus, same Name as the route)

Method (as in the paper)
  fuel_i = d_i * c_i / 100           d in km, c in L/100 km
  CO2    = 2.68 kg/L * sum(fuel_i)   IPCC 2006 default factor for diesel
  cost   = price * sum(fuel_i)
Buses without a consumption value get the fleet average.

Example
  python fuel_co2.py routes.csv ../data/fuel_consumption_template.csv --price 1.494
"""
import argparse
import csv

DIESEL_KG_CO2_PER_L = 2.68


def read_consumption(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {r["Name"]: float(r["LitresPer100km"]) for r in csv.DictReader(f)
                if r.get("LitresPer100km")}


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("routes_csv")
    p.add_argument("consumption_csv")
    p.add_argument("--price", type=float, default=1.494, help="Diesel price, EUR/L")
    a = p.parse_args()

    cons = read_consumption(a.consumption_csv)
    fleet_avg = sum(cons.values()) / len(cons)

    buses = km = litres = 0.0
    with open(a.routes_csv, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if int(float(r.get("OrderCount", 1) or 0)) == 0:
                continue
            d_km = float(r["TotalDistance"]) / 1000.0
            c = cons.get(r["Name"], fleet_avg)
            buses += 1
            km += d_km
            litres += d_km * c / 100.0

    print(f"Buses used      : {int(buses)}")
    print(f"Distance (km)   : {km:,.2f}")
    print(f"Fuel (L)        : {litres:,.2f}")
    print(f"Fuel cost (EUR) : {litres * a.price:,.2f}")
    print(f"CO2 (kg)        : {litres * DIESEL_KG_CO2_PER_L:,.2f}")


if __name__ == "__main__":
    main()

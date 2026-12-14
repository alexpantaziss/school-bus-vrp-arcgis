# -*- coding: utf-8 -*-
"""
School bus routing with the ArcGIS Pro Vehicle Routing Problem (VRP) solver.

Clean, parameterised version of the ModelBuilder tool used in:
Pantazis, A.; Doganis, A. GIS-Based School Bus Route Optimization with
Staggered Departure Windows (MDPI Applied Sciences, submitted).

Steps (same as the ModelBuilder model):
  1. Make a VRP analysis layer on the chosen network data source.
  2. Convert the Orders sheet (student pick-ups) to points and add them.
  3. Convert the Depots sheet (route starts and the school) to points and add them.
  4. Read the Routes sheet (one row per bus) and add it.
  5. Solve and save the solved layer.

Requires ArcGIS Pro with the Network Analyst extension. When the network data
source is ArcGIS Online, each solve consumes service credits.

Example:
  "C:\\Program Files\\ArcGIS\\Pro\\bin\\Python\\scripts\\propy.bat" vrp_school_bus.py ^
      --excel ..\\data\\template_inputs.xlsx --gdb C:\\work\\vrp.gdb ^
      --date 2025-01-27 --out C:\\work\\solved_vrp.lyrx
"""
import argparse
import os

import arcpy

WGS84 = arcpy.SpatialReference(4326)


def sheet(excel, name):
    """Path of an Excel sheet as a geoprocessing table."""
    return os.path.join(excel, name + "$")


def run(excel, gdb, network, date, x_field, y_field, out_layer):
    arcpy.CheckOutExtension("Network")
    arcpy.env.overwriteOutput = True
    arcpy.env.workspace = gdb

    # 1. VRP analysis layer. The date sets which day's traffic profile is used
    #    (e.g. a Monday for a Monday morning run).
    vrp = arcpy.na.MakeVehicleRoutingProblemAnalysisLayer(
        network_data_source=network,
        layer_name="SchoolBus_VRP",
        distance_units="Meters",
        time_units="Minutes",
        default_date=date,
    )[0]

    # 2. Orders: one row per pick-up point.
    orders_fc = os.path.join(gdb, "Orders_points")
    arcpy.management.XYTableToPoint(sheet(excel, "Orders"), orders_fc,
                                    x_field, y_field, coordinate_system=WGS84)
    arcpy.na.AddLocations(vrp, "Orders", orders_fc)

    # 3. Depots: route start points and the school.
    depots_fc = os.path.join(gdb, "Depots_points")
    arcpy.management.XYTableToPoint(sheet(excel, "Depots"), depots_fc,
                                    x_field, y_field, coordinate_system=WGS84)
    arcpy.na.AddLocations(vrp, "Depots", depots_fc)

    # 4. Routes: one row per bus (capacity, start window, start/end depot).
    routes_tbl = os.path.join(gdb, "Routes_table")
    arcpy.conversion.ExcelToTable(excel, routes_tbl, Sheet="Routes")
    arcpy.na.AddLocations(vrp, "Routes", routes_tbl)

    # 5. Solve.
    result = arcpy.na.Solve(vrp, ignore_invalids="SKIP",
                            simplification_tolerance="5 Meters")
    print(result.getMessages())

    if out_layer:
        vrp.saveACopy(out_layer)
        print("Saved solved layer to", out_layer)
    return vrp


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--excel", required=True,
                   help="Excel workbook with sheets Orders, Depots and Routes")
    p.add_argument("--gdb", required=True,
                   help="Existing file geodatabase for intermediate outputs")
    p.add_argument("--network", default="https://www.arcgis.com/",
                   help="Network data source: ArcGIS Online/portal URL or a local network dataset")
    p.add_argument("--date", default="2025-01-27",
                   help="Default date for the traffic profile (YYYY-MM-DD)")
    p.add_argument("--x-field", default="Longitude")
    p.add_argument("--y-field", default="Latitude")
    p.add_argument("--out", default=None, help="Optional .lyrx file for the solved layer")
    a = p.parse_args()
    run(a.excel, a.gdb, a.network, a.date, a.x_field, a.y_field, a.out)


if __name__ == "__main__":
    main()

"""Footing Design: Marvin Hernandez"""

import math
import numpy as np
from common import (q_allow, fcp, fy, rebar_area, rebar_dia, cover, rebar_cost_per_foot, concr_cost_per_yd3, dead_load_floor, dead_load_roof, live_load_floor, live_load_roof)
MAX_ITERATIONS = 100

def calc_column_loads(num_storys, column_spacing):
    """Dead and live load on an interior column. Uses num_storys floors plus a roof, the same count as column design.
Parameters:
        num_storys: number of stories (floors below the roof)
        column_spacing: column spacing in ft (tributary area = spacing squared)
    Returns:
        [dead_load, live_load] in kips
    """
    tributary_area = column_spacing ** 2  # ft^2
    dead = (num_storys * dead_load_floor + dead_load_roof) * tributary_area / 1000
    live = (num_storys * live_load_floor + live_load_roof) * tributary_area / 1000
    return [dead, live]

def calc_footing_width(service_load):
    """Square footing width needed for the allowable soil bearing.
    Parameters:
        service_load: dead + live load in kips
    Returns:
        footing width in inches, rounded UP to the next 3 in
    """
    required_area = service_load / (q_allow / 1000)  # ft^2
    return 3 * math.ceil(12 * math.sqrt(required_area) / 3)

def passes_shear(factored_load, footing_width, column_width, thicknesses):
    """Check two-way and one-way shear for every candidate thickness.
    Parameters:
        factored_load: 1.2D + 1.6L in kips
        footing_width: footing width in inches
        column_width: column width in inches
        thicknesses: array of candidate thicknesses in inches
    Returns:
        boolean array, True where the thickness passes both shear checks
    """
    soil_pressure = factored_load / footing_width ** 2  # ksi
    eff_depth = thicknesses - cover - rebar_dia

    # Two-way (punching) shear at d/2 from the column face
    shear_fail_len = 4 * (column_width + eff_depth)
    two_way_demand = factored_load - soil_pressure * (column_width + eff_depth) ** 2
    two_way_capacity = 0.75 * 4 * math.sqrt(fcp) * shear_fail_len * eff_depth / 1000

    # One-way shear at d from the column face
    one_way_demand = soil_pressure * footing_width * ((footing_width - column_width) / 2 - eff_depth)
    one_way_capacity = 0.75 * 2 * math.sqrt(fcp) * footing_width * eff_depth / 1000
    return (two_way_capacity >= two_way_demand) & (one_way_capacity >= one_way_demand)

def design_area_steel(thicknesses, eff_depths, soil_pressure, footing_width, column_width):
    """Steel area for bending, for every candidate thickness.
    Iterates on the stress block depth until the number of rebar stops
    changing, then checks against the minimum steel area.
    Parameters:
        thicknesses: array of thicknesses in inches
        eff_depths: array of effective depths in inches
        soil_pressure: net factored soil pressure in ksi
        footing_width: footing width in inches
        column_width: column width in inches
    Returns:
        array of steel areas in in^2 (one per thickness, per direction)
    Raises:
        RuntimeError if the iteration does not converge in MAX_ITERATIONS passes
    """
    overhang = (footing_width - column_width) / 2
    moment = soil_pressure * footing_width * overhang ** 2 / 2  # kip-in
    fy_ksi = fy / 1000
    fcp_ksi = fcp / 1000

    stress_block_depth = 0.1 * eff_depths
    num_rebar = np.zeros(len(thicknesses))
    converged = False
    for count in range(MAX_ITERATIONS):
        steel_area = moment / (0.9 * fy_ksi * (eff_depths - stress_block_depth / 2))
        stress_block_depth = steel_area * fy_ksi / (0.85 * fcp_ksi * footing_width)
        new_num_rebar = np.ceil(steel_area / rebar_area)
        if np.array_equal(new_num_rebar, num_rebar):
            converged = True
            break
        num_rebar = new_num_rebar

    if not converged:
        raise RuntimeError("Flexure design did not converge in " + str(MAX_ITERATIONS) + " iterations")

    min_steel_area = 0.0018 * footing_width * thicknesses
    return np.maximum(steel_area, min_steel_area)


def design_thickness_area_steel(factored_load, footing_width, column_width):
    """Candidate thicknesses that pass shear, with their steel areas.

    Parameters:
        factored_load: 1.2D + 1.6L in kips
        footing_width: footing width in inches
        column_width: column width in inches
    Returns:
        [thicknesses, steel_areas] as arrays (thicknesses in inches, areas in in^2)
    """
    thicknesses = np.arange(12, 37, 2)
    keep = passes_shear(factored_load, footing_width, column_width, thicknesses)
    thicknesses = thicknesses[keep]
    eff_depths = thicknesses - cover - rebar_dia
    soil_pressure = factored_load / footing_width ** 2  # ksi
    steel_areas = design_area_steel(thicknesses, eff_depths, soil_pressure, footing_width, column_width)
    return [thicknesses, steel_areas]

def design_footing(service_load, factored_load, column_width):
    """Find the lowest-cost footing (concrete plus reinforcement).
    Parameters:
        service_load: dead + live load in kips
        factored_load: 1.2D + 1.6L in kips
        column_width: column width in inches
    Returns:
        None if no thickness passes shear, otherwise the list
        [footing_width (in), thickness (in), steel_area (in^2 per direction),
         num_rebar (per direction), rebar_length (in), total_cost ($)]
    """
    footing_width = calc_footing_width(service_load)
    results = design_thickness_area_steel(factored_load, footing_width, column_width)
    thicknesses = results[0]
    steel_areas = results[1]

    if len(thicknesses) == 0:
        return None
    num_rebar = np.ceil(steel_areas / rebar_area)
    rebar_length = footing_width - 2 * cover  # in
    total_rebar_ft = 2 * num_rebar * rebar_length / 12  # both directions
    concrete_yd3 = footing_width ** 2 * thicknesses / 46656  # 46656 in^3 per yd^3
    total_cost = total_rebar_ft * rebar_cost_per_foot + concrete_yd3 * concr_cost_per_yd3

    best = np.argmin(total_cost)
    return [footing_width, int(thicknesses[best]), float(steel_areas[best]),
            int(num_rebar[best]), rebar_length, float(total_cost[best])]

def main():
    num_storys = 5        # test building
    column_spacing = 18   # in ft
    Column_width = 14     # in inches

    loads = calc_column_loads(num_storys, column_spacing)
    Dead_load = loads[0]  # in kips
    Live_load = loads[1]  # in kips

    service_load = Dead_load + Live_load
    factored_load = (1.2 * Dead_load) + (1.6 * Live_load)

    design = design_footing(service_load, factored_load, Column_width)
    if design is None:
        print("No footing thickness passes the shear checks.")
        return
    print(f"Footing width: {design[0]} in")
    print(f"Footing thickness: {design[1]} in")
    print(f"Steel area (each direction): {design[2]:.2f} in^2")
    print(f"Number of rebar (each direction): {design[3]}")
    print(f"Length of each rebar: {design[4]} in")
    print(f"Total cost: ${design[5]:.2f}")

if __name__ == "__main__":
    main()
import math
from common import q_allow, fcp, fy, rebar_area, rebar_dia, cover

def calc_effective_depth(thickness):
    return thickness - cover - rebar_dia

def passes_two_way_shear(factored_load, soil_pressure, column_width, eff_depth):
    shear_fail_len = 4 * (column_width + eff_depth)
    shear_demand = factored_load - soil_pressure * (column_width + eff_depth) ** 2
    shear_capacity = 0.75 * 4 * math.sqrt(fcp) * shear_fail_len * eff_depth / 1000
    return shear_capacity >= shear_demand

 
def design_area_steel(thickness, eff_depth, soil_pressure, footing_width, column_width):
    """Required steel area (in^2) for bending, checked against minimum steel."""
    overhang = (footing_width - column_width) / 2
    moment = soil_pressure * footing_width * overhang ** 2 / 2  # kip-in
    fy_ksi = fy / 1000
    fcp_ksi = fcp / 1000
    stress_block_depth = 0.1 * eff_depth
    num_rebar = None
    while True:
        steel_area = moment / (0.9 * fy_ksi * (eff_depth - stress_block_depth / 2))
        stress_block_depth = steel_area * fy_ksi / (0.85 * fcp_ksi * footing_width)
        new_num_rebar = math.ceil(steel_area / rebar_area)
        if new_num_rebar == num_rebar:
            break
        num_rebar = new_num_rebar
    min_steel_area = 0.0018 * footing_width * thickness
    return max(steel_area, min_steel_area)

def design_thickness_area_steel(factored_load, footing_width, column_width):
    thicknesses = []
    steel_areas = []
    soil_pressure = factored_load / footing_width ** 2  # ksi
    for thickness in range(12, 29):
        eff_depth = calc_effective_depth(thickness)
        shear_ok = passes_two_way_shear(factored_load, soil_pressure, column_width, eff_depth)
        if not shear_ok:
            continue
        steel_area = design_area_steel(thickness, eff_depth, soil_pressure, footing_width, column_width)
        thicknesses.append(thickness)
        steel_areas.append(steel_area)
    return [thicknesses, steel_areas]

def main():
    Dead_load = 120     # in kips
    Live_load = 100     # in kips
    Column_width = 14   # in inches
    service_load = Dead_load + Live_load
    factored_load = (1.2*Dead_load) + (1.6*Live_load)
    required_footing_width = 3 * round(12 * math.sqrt(service_load / (q_allow / 1000)) / 3)
    results = design_thickness_area_steel(
        factored_load, required_footing_width, Column_width)
    thicknesses = results[0]
    steel_areas = results[1]
    rebar_length = required_footing_width - 2 * cover
    best_thickness = None
    best_num_rebar = None
    best_total_length = None
    for i in range(len(thicknesses)):
        num_rebar = math.ceil(steel_areas[i] / rebar_area)
        total_length = 2 * num_rebar * rebar_length
        if best_total_length is None or total_length < best_total_length:
            best_thickness = thicknesses[i]
            best_num_rebar = num_rebar
            best_total_length = total_length
 
    print(f"Footing width: {required_footing_width} in")
    print(f"Footing thickness: {best_thickness} in")
    print(f"Number of rebar (each direction): {best_num_rebar}")
    print(f"Length of each rebar: {rebar_length} in")
    print(f"Total rebar length: {best_total_length} in")
 
 
if __name__ == "__main__":
    main()
 
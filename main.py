"""Building Design (B Milestone): main program"""
import numpy as np
import matplotlib.pyplot as plt

import cut_fill
import column_design
import footing_design
import wind_resist
from common import q_allow, rebar_area, cover, rebar_cost_per_foot, concr_cost_per_yd3

# design wind speed (mph) for Durham, NC, Risk Category I, from the ASCE Hazard Tool
WIND_SPEED = 105
# vertical distance from the building base down to the footing reference level (ft)
FOOTING_DEPTH = 4


def main(workbook, footprint_area, num_stories, story_height):
    """Design the site grading, columns, and footings, then check wind.

    Runs cut and fill once. Then it tries the largest column spacing first,
    designs the footing for it, and checks wind. If the footing or a wind
    check fails, it tries the next smaller spacing until everything passes
    or there are no spacings left.

    Parameters:
        workbook (str): name of the elevation workbook (.xls)
        footprint_area (float): square building footprint area (ft^2)
        num_stories (int): number of stories
        story_height (float): height of each story (ft)

    Returns:
        dict: the passing column, footing, and wind results, or None if no design passes
    """
    #    * make sure the inputs are the right type: whole number of stories, decimal area and height
    num_stories = int(num_stories)
    footprint_area = float(footprint_area)
    story_height = float(story_height)
    #    * find the building width from the square footprint (side = square root of the area)
    building_width = footprint_area ** 0.5

    #    * Step 1: run the cut and fill design, report the earthwork summary, and draw the contour plot
    print("===== CUT AND FILL =====")
    shift, grid, volumes, cut, fill, cost = cut_fill.design_cut_fill(workbook)
    cut_fill.report_cut_fill(shift, grid, cut, fill, cost)
    cut_fill.plot_volumes(volumes, 10)

    #    * start with no limit on spacing other than the 40 ft maximum
    max_spacing = 40.0
    #    * repeat the following steps until every check passes or no column design is left
    keep_going = True
    while keep_going:
        #       * Step 2: run column design to get the largest feasible spacing under the current limit
        #         (pass the spacing limit by position so it works even if the parameter name changes)
        column = column_design.propose_column_design(
    num_stories, footprint_area, max_spacing_ft=max_spacing)
        #       * if column design finds nothing, there are no spacings left to try, so stop
        if column is None:
            print("\nNo candidate design passes all checks. Search stopped.")
            keep_going = False
        else:
            print(f"\n===== TRYING COLUMN SPACING {column.spacing_ft:.2f} ft =====")
            report_column(column)
            #       * Step 3: design the footing using this spacing, the column width, and the column loads
            footing = run_footing_design(column.width_in, column.dead_load_kips,
                                         column.live_load_kips)
            #       * if no footing thickness works, this spacing fails
            if footing is None:
                print("No footing thickness passes shear at this spacing.")
                passed = False
            else:
                report_footing(footing)
                #       * Step 4: check wind using this spacing and the designed footing area
                #         wind_resist works in lb and ft, so convert kips to lb and inches to ft
                wind = wind_resist.check_wind(
                    num_stories, story_height, FOOTING_DEPTH, column.spacing_ft,
                    building_width, column.dead_load_kips * 1000,
                    column.live_load_kips * 1000, footing["width_in"] / 12, WIND_SPEED)
                report_wind(wind)
                passed = wind["passes"]
            #       * Step 5: if everything passed, save the design and stop
            if passed:
                print("\nAll checks pass. Final design selected.")
                design = {"column": column, "footing": footing, "wind": wind}
                keep_going = False
            #       * otherwise lower the spacing limit just below this spacing, which forces
            #         column design to use one more bay per side on the next pass
            else:
                print("Checks failed. Trying the next smaller column spacing.")
                max_spacing = column.spacing_ft - 0.01

    #    * show the contour plot at the end so the window doesn't pause the rest of the program
    plt.show()
    #    * report the final design (or None) so other code can use it
    return design


# * Run Footing Design Algorithm (helper)
def run_footing_design(column_width, dead_load, live_load):
    """Pick the cheapest passing footing for one column.

    Parameters:
        column_width (float): square column width (in)
        dead_load (float): dead load per column (kips)
        live_load (float): live load per column (kips)

    Returns:
        dict: footing width, thickness, steel area, bar count, and cost, or None if nothing passes
    """
    #    * find the service load and the factored load (1.2D + 1.6L)
    service_load = dead_load + live_load
    factored_load = 1.2 * dead_load + 1.6 * live_load
    #    * size the footing width from the service load and allowable soil pressure
    width = footing_design.calc_footing_width(service_load)
    #    * get the thicknesses that pass shear and the steel area each one needs
    thicknesses, steel_areas = footing_design.design_thickness_area_steel(
        factored_load, width, column_width)
    #    * if no thickness passes, report that there is no footing
    if len(thicknesses) == 0:
        return None
    #    * round the bars up to whole bars, then find the bar length (ft) in both directions and concrete volume (yd^3)
    num_bars = np.ceil(steel_areas / rebar_area)
    bar_length = width - 2 * cover
    total_bar_ft = 2 * num_bars * bar_length / 12
    concrete_yd3 = width ** 2 * thicknesses / 46656  # 46656 in^3 per yd^3
    #    * find the total cost of each thickness and keep the cheapest one
    costs = total_bar_ft * rebar_cost_per_foot + concrete_yd3 * concr_cost_per_yd3
    best = np.argmin(costs)
    return {"width_in": width,
            "thickness_in": int(thicknesses[best]),
            "steel_area_in2": float(steel_areas[best]),
            "bars_per_direction": int(num_bars[best]),
            "cost": float(costs[best])}


# * Report Column Algorithm (helper)
def report_column(column):
    """Print the column design results."""
    print(f"Actual column spacing: {column.spacing_ft:.2f} ft")
    print(f"Column width: {column.width_in} in")
    print(f"Reinforcement ratio: {column.reinforcement_ratio:.2%}")
    print(f"Dead load per column: {column.dead_load_kips * 1000:.0f} lb")
    print(f"Live load per column: {column.live_load_kips * 1000:.0f} lb")


# * Report Footing Algorithm (helper)
def report_footing(footing):
    """Print the footing design results."""
    print(f"Footing width: {footing['width_in']} in")
    print(f"Footing thickness: {footing['thickness_in']} in")
    print(f"Steel area per direction: {footing['steel_area_in2']:.2f} in^2")
    print(f"Bars per direction: {footing['bars_per_direction']}")
    print(f"Footing cost: ${footing['cost']:.2f}")


# * Report Wind Algorithm (helper)
def report_wind(wind):
    """Print the wind forces, overturning, and the uplift and bearing checks."""
    print("Half-story application heights (ft):", wind["half_story_heights"])
    print("Half-story wind forces (lb):", np.round(wind["half_story_forces"], 2))
    print("Floor heights (ft):", wind["floor_heights"])
    print("Wind force at each floor (lb):", np.round(wind["floor_forces"], 1))
    print(f"Overturning moment about footing level: {wind['moment'] / 1000:.2f} kip-ft")
    print(f"Tension/compression couple: {wind['couple'] / 1000:.2f} kips")
    #    * uplift passes if the windward column still has compression with 0.9 times the dead load
    print(f"Uplift (windward column stays in compression): "
          f"{'PASS' if wind['uplift_pass'] else 'FAIL'} "
          f"({wind['windward_load'] / 1000:.2f} kips)")
    #    * bearing passes if the leeward footing pressure is at or under the allowable soil pressure
    print(f"Soil bearing (leeward footing <= {q_allow} psf): "
          f"{'PASS' if wind['bearing_pass'] else 'FAIL'} "
          f"({wind['soil_pressure']:.0f} psf)")


if __name__ == "__main__":
    # test building: 100 ft x 100 ft footprint, five 13 ft stories
    main("cut_fill_data.xls", 10000, 5, 13)
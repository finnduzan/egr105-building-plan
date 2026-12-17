
import math
from typing import NamedTuple

import numpy as np

from common import (
    dead_load_floor,
    dead_load_roof,
    fcp,
    fy,
    live_load_floor,
    live_load_roof,
    rebar_area,
)

# strengths are in ksi, so multiplying by square inches gives kips.
concrete_strength = fcp / 1000
steel_strength = fy / 1000
phi = 0.65
bar_count = 4


class ColumnDesign(NamedTuple):
    """store the selected column dimensions and loads."""

    spacing_ft: float
    width_in: int
    reinforcement_ratio: float
    dead_load_kips: float
    live_load_kips: float
    ultimate_load_kips: float
    capacity_kips: float
    bays_per_side: int
    steel_area_in2: float


def propose_column_design(
    story_count, footprint_area_sqft, max_spacing_ft: float = 40.0, max_width_in=None
):
    """find the widest passing bay spacing and the lowest steel ratio.

    story_count is the number of stories, with one loaded floor per story.
    the roof load is added once. give the square footprint area in square
    feet, the spacing limit in feet, and the optional width limit in inches.

    return a columndesign with the actual bay spacing, width, steel ratio,
    and loads in kips. if no design passes, return no result.
    """
    if not isinstance(story_count, (int, np.integer)) or story_count < 0:
        raise ValueError("the story count must be a nonnegative whole number")
    if not math.isfinite(footprint_area_sqft) or footprint_area_sqft <= 0:
        raise ValueError("the footprint area must be positive and finite")
    if not math.isfinite(max_spacing_ft) or max_spacing_ft <= 0:
        raise ValueError("the spacing limit must be positive and finite")
    if max_width_in is not None and (
        not math.isfinite(max_width_in) or max_width_in <= 0
    ):
        raise ValueError("the width limit must be positive and finite")

    # divide each side into whole, equal bays. two bays leave an interior column.
    side_length = math.sqrt(footprint_area_sqft)
    spacing_limit = min(40, max_spacing_ft)
    if spacing_limit < 10:
        return None
    fewest_bays = max(2, math.ceil(side_length / spacing_limit))
    most_bays = math.floor(side_length / 10)
    bay_counts = np.arange(fewest_bays, most_bays + 1)
    spacings = side_length / bay_counts

    # use the actual spacing in both directions to find the tributary area.
    tributary_areas = spacings**2
    dead_psf = dead_load_floor * story_count + dead_load_roof
    live_psf = live_load_floor * story_count + live_load_roof
    dead_loads = tributary_areas * dead_psf / 1000
    live_loads = tributary_areas * live_psf / 1000
    ultimate_loads = 1.2 * dead_loads + 1.6 * live_loads

    # four bars fix the steel area. changing the width changes the actual ratio.
    steel_area = bar_count * rebar_area
    smallest_width = 2 * math.ceil(math.sqrt(steel_area / 0.04) / 2)
    largest_width = 2 * math.floor(math.sqrt(steel_area / 0.01) / 2)
    if max_width_in is not None:
        largest_width = min(largest_width, 2 * math.floor(max_width_in / 2))

    # start with the largest width because it has the lowest steel ratio.
    widths = np.arange(largest_width, smallest_width - 1, -2)
    gross_areas = widths**2
    ratios = steel_area / gross_areas
    concrete_areas = gross_areas - steel_area
    capacities = phi * (
        0.85 * concrete_strength * concrete_areas + steel_strength * steel_area
    )

    # each row is a spacing and each column is a width with its own ratio.
    passes = ultimate_loads[:, None] <= capacities
    spacing_rows, width_columns = np.where(passes)
    if spacing_rows.size == 0:
        return None

    spacing_row = spacing_rows[0]
    width_column = width_columns[0]
    return ColumnDesign(
        spacing_ft=float(spacings[spacing_row]),
        width_in=int(widths[width_column]),
        reinforcement_ratio=float(ratios[width_column]),
        dead_load_kips=float(dead_loads[spacing_row]),
        live_load_kips=float(live_loads[spacing_row]),
        ultimate_load_kips=float(ultimate_loads[spacing_row]),
        capacity_kips=float(capacities[width_column]),
        bays_per_side=int(bay_counts[spacing_row]),
        steel_area_in2=steel_area,
    )


def main():
    """ask for the footprint and story count and print the design.

    the user can enter a width limit in inches. print a message if no
    combination of equal bays and column widths passes the load check.
    """
    try:
        footprint_area = float(input("Square building footprint area in square feet: "))
        story_count = int(input("Number of stories: "))
        width_limit = input("Maximum square column width in inches (optional): ").strip()
        max_width_in = float(width_limit) if width_limit else None
        result = propose_column_design(
            story_count, footprint_area, max_width_in=max_width_in
        )
    except ValueError as error:
        print(f"Invalid input ({error}).")
        return

    if result is None:
        print("No candidate passes the axial load check with the given limits.")
        return

    print(f"Equal bays per side: {result.bays_per_side}")
    print(f"Actual column spacing: {result.spacing_ft:.2f} ft")
    print(f"Square column width: {result.width_in} in")
    print(f"Reinforcement ratio: {result.reinforcement_ratio:.2%}")
    print(f"Ultimate design load: {result.ultimate_load_kips:.2f} kips")
    print(f"Factored column capacity: {result.capacity_kips:.2f} kips")
    print(f"Dead load per column: {result.dead_load_kips:.2f} kips")
    print(f"Live load per column: {result.live_load_kips:.2f} kips")


if __name__ == "__main__":
    main()

"""Cut and Fill: Finn Duzan"""
# * Main function
#    * import the elevations list and the cell area from `cut_fill_1`
from cut_fill_1 import elevations, area


def main():
    #    * set the cost rates: $5 per yd³ on-site, $15 per yd³ haul-off, and $25 per yd³ import
    on_site_rate = 5
    haul_off_rate = 15
    import_rate = 25
    #    * figure out how many rows and columns the elevation grid has so the proposed grid can be built the same size
    num_rows = len(elevations)
    num_cols = len(elevations[0])
    #    * set the proposed elevation to 95 ft to start
    proposed = 95
    #    * set up variables to remember the best-balanced elevation found so far, along with its total cut, total fill, and imbalance. start the imbalance at a very large number so the first pass always replaces it.
    best_elevation = proposed
    best_cut = 0
    best_fill = 0
    best_imbalance = 1000000000
    best_balance_cost = 0
    #    * set up variables to remember the cheapest elevation found so far and its cost. start the cost at a very large number too.
    cheapest_elevation = proposed
    cheapest_cut = 0
    cheapest_fill = 0
    cheapest_cost = 1000000000
    #    * repeat the following steps until the stopping condition is met:
    keep_going = True
    while keep_going:
        #       * build a proposed elevation grid that is the same size as the existing grid, with every cell set to the current proposed elevation (helper function)
        proposed_grid = make_level_grid(proposed, num_rows, num_cols)
        #       * call the compute differences function with the existing elevations and the proposed grid to get the difference grid
        differences = compute_differences(elevations, proposed_grid)
        #       * call the compute volumes function with the difference grid and the cell area to get the volume grid in cubic yards
        volumes = compute_volumes(differences, area)
        #       * call the calc total cut function and the calc total fill function on the volume grid
        total_cut = calc_total_cut(volumes)
        total_fill = calc_total_fill(volumes)
        #       * find the imbalance between total cut and total fill (take the absolute value)
        imbalance = abs(total_cut - total_fill)
        #       * call the calc earthwork cost function with the total cut, total fill, and the three cost rates
        cost = calc_earthwork_cost(total_cut, total_fill, on_site_rate,
                                   haul_off_rate, import_rate)
        print(f"Elevation: {proposed:.2f} ft, Cut: {total_cut:.2f} yd^3, "
              f"Fill: {total_fill:.2f} yd^3")
        #       * if this imbalance is smaller than the best imbalance saved so far, save this elevation, its total cut, its total fill, and its imbalance as the new best balance
        if imbalance < best_imbalance:
            best_elevation = proposed
            best_cut = total_cut
            best_fill = total_fill
            best_imbalance = imbalance
            best_balance_cost = cost
        #       * if this cost is smaller than the cheapest cost saved so far, save this elevation and its cost as the new cheapest
        if cost < cheapest_cost:
            cheapest_elevation = proposed
            cheapest_cut = total_cut
            cheapest_fill = total_fill
            cheapest_cost = cost
        #       * if the total fill is now bigger than the total cut, stop. raising the site any higher would only add more fill and take away cut, so neither the balance nor the cost can get any better.
        if total_fill > total_cut:
            keep_going = False
        #       * otherwise add 3 inches (0.25 ft) to the proposed elevation and go back to the top of the loop
        else:
            proposed = proposed + 0.25
    #    * report the best-balanced elevation with its total cut, total fill, and cost
    print(f"Best balanced elevation: {best_elevation:.2f} ft")
    print(f"Total cut: {best_cut:.2f} yd^3, Total fill: {best_fill:.2f} yd^3, "
          f"Cost: ${best_balance_cost:.2f}")
    #    * report the cheapest elevation with its total cut, total fill, and cost
    print(f"Cheapest elevation: {cheapest_elevation:.2f} ft")
    print(f"Total cut: {cheapest_cut:.2f} yd^3, Total fill: {cheapest_fill:.2f} yd^3, "
          f"Cost: ${cheapest_cost:.2f}")


# * Compute Differences Algorithm
def compute_differences(existing, proposed_grid):
    #    * create an empty list for the difference grid
    difference_grid = []
    #    * for each row in the existing elevations, do the following:
    for row in range(len(existing)):
        #       * create an empty list for this row of differences
        row_differences = []
        #       * for each cell in the row, subtract the proposed elevation from the existing elevation and add the result to the row list. a positive number means cut and a negative number means fill.
        for col in range(len(existing[row])):
            difference = existing[row][col] - proposed_grid[row][col]
            row_differences.append(difference)
        #       * add the finished row list to the difference grid
        difference_grid.append(row_differences)
    #    * report the difference grid
    return difference_grid


# * Compute Volumes Algorithm
def compute_volumes(differences, cell_area):
    #    * create an empty list for the volume grid
    volume_grid = []
    #    * for each row in the difference grid, do the following:
    for row in differences:
        #       * create an empty list for this row of volumes
        row_volumes = []
        #       * for each difference in the row:
        for difference in row:
            #          * multiply the difference by the cell area to get the volume in cubic feet
            volume_ft3 = difference * cell_area
            #          * convert the volume to cubic yards by dividing the cubic feet by 27 (helper function)
            volume_yd3 = cubic_feet_to_cubic_yards(volume_ft3)
            #          * add the cubic yard volume to the row list. the sign stays the same, so positive volumes are cut and negative volumes are fill.
            row_volumes.append(volume_yd3)
        #       * add the finished row list to the volume grid
        volume_grid.append(row_volumes)
    #    * report the volume grid (in cubic yards)
    return volume_grid


# * Calc Total Cut Algorithm
def calc_total_cut(volumes):
    #    * set a running total to zero
    total = 0
    #    * for each volume in each row of the volume grid, if the volume is greater than zero, add it to the running total
    for row in volumes:
        for volume in row:
            if volume > 0:
                total = total + volume
    #    * report the running total as the total cut
    return total


# * Calc Total Fill Algorithm
def calc_total_fill(volumes):
    #    * set a running total to zero
    total = 0
    #    * for each volume in each row of the volume grid, if the volume is less than zero, add its absolute value to the running total
    for row in volumes:
        for volume in row:
            if volume < 0:
                total = total + abs(volume)
    #    * report the running total as the total fill (as a positive number)
    return total


# * Calc Earthwork Cost Algorithm (helper)
#    * take in the total cut, total fill, on-site rate, haul-off rate, and import rate
def calc_earthwork_cost(total_cut, total_fill, on_site_rate, haul_off_rate,
                        import_rate):
    #    * find the on-site volume, which is the smaller of total cut and total fill. this is the soil that gets dug up and reused on the site.
    if total_cut < total_fill:
        on_site_volume = total_cut
    else:
        on_site_volume = total_fill
    #    * find the haul-off volume, which is total cut minus total fill if cut is bigger, otherwise zero
    if total_cut > total_fill:
        haul_off_volume = total_cut - total_fill
    else:
        haul_off_volume = 0
    #    * find the import volume, which is total fill minus total cut if fill is bigger, otherwise zero
    if total_fill > total_cut:
        import_volume = total_fill - total_cut
    else:
        import_volume = 0
    #    * multiply each volume by its rate and add the three together
    cost = (on_site_volume * on_site_rate + haul_off_volume * haul_off_rate
            + import_volume * import_rate)
    #    * report the total earthwork cost in dollars
    return cost


# * Make Level Grid Algorithm (helper)
#    * take in the proposed elevation, the number of rows, and the number of columns
def make_level_grid(proposed_elevation, num_rows, num_cols):
    #    * build a list of lists with that many rows and columns where every cell holds the proposed elevation
    grid = []
    for row in range(num_rows):
        grid_row = []
        for col in range(num_cols):
            grid_row.append(proposed_elevation)
        grid.append(grid_row)
    #    * report the grid, so it can be passed to compute differences alongside the existing elevations
    return grid


# * Cubic Feet to Cubic Yards Algorithm (helper)
#    * take in a volume in cubic feet
def cubic_feet_to_cubic_yards(volume_ft3):
    #    * divide it by 27, since one cubic yard is 3 ft × 3 ft × 3 ft = 27 ft³
    #    * report the volume in cubic yards
    return volume_ft3 / 27


if __name__ == "__main__":
    main()
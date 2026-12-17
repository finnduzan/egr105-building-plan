"""Cut and Fill (B Milestone): Finn Duzan"""
# * Main function
#    * import NumPy for the grid math, pandas to read the Excel workbook, and matplotlib for the contour plot
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def main():
    """Run the cut and fill design on the provided workbook."""
    #    * set the workbook name
    filename = "cut_fill_data.xls"
    #    * call the design cut fill function with the workbook name to find the cheapest proposed elevations
    shift, grid, volumes, cut, fill, cost = design_cut_fill(filename)
    #    * report the cheapest proposed elevations with their total cut, total fill, and cost (helper function)
    report_cut_fill(shift, grid, cut, fill, cost)
    #    * draw the contour plot of the cheapest cut/fill volumes and show it (helper function)
    plot_volumes(volumes, 10)
    plt.show()


# * Design Cut Fill Algorithm
def design_cut_fill(filename):
    """Find the uniform shift of the proposed grid with the lowest cost.

    Starts with the proposed grid shifted down 5 ft and raises it 2 in at a
    time, printing each pass, until the fill is bigger than the cut.

    Parameters:
        filename (str): name of the elevation workbook (.xls)

    Returns:
        best_shift (float): cheapest shift (ft)
        best_grid (np.ndarray): proposed elevations at that shift (ft)
        best_volumes (np.ndarray): cut/fill volume of each cell (yd^3)
        best_cut (float): total cut (yd^3, positive)
        best_fill (float): total fill (yd^3, negative)
        best_cost (float): total earthwork cost ($)
    """
    #    * read the original and proposed elevations from the workbook into NumPy arrays (helper function)
    original = read_elevations(filename, "Original elevations")
    proposed = read_elevations(filename, "Proposed Elevations")
    #    * set the cell area: the grid spacing is 10 ft each way, so each cell is 10 ft × 10 ft = 100 ft²
    area = 10 * 10
    #    * set the shift to -5 ft to start, so the whole proposed grid begins 5 ft lower than the workbook values
    shift = -5
    #    * set up variables to remember the cheapest shift found so far, along with its grid, volumes, total cut, total fill, and cost. start the cost at a very large number so the first pass always replaces it.
    best_shift = shift
    best_grid = proposed
    best_volumes = proposed
    best_cut = 0
    best_fill = 0
    best_cost = 1000000000
    #    * repeat the following steps until the stopping condition is met:
    keep_going = True
    while keep_going:
        #       * add the shift to every cell of the proposed grid so the whole grid moves up or down together
        proposed_grid = proposed + shift
        #       * call the compute differences function with the original elevations and the proposed grid to get the difference grid
        differences = compute_differences(original, proposed_grid)
        #       * call the compute volumes function with the difference grid and the cell area to get the volume grid in cubic yards
        volumes = compute_volumes(differences, area)
        #       * call the calc total cut function and the calc total fill function on the volume grid
        total_cut = calc_total_cut(volumes)
        total_fill = calc_total_fill(volumes)
        #       * call the calc earthwork cost function with the total cut and total fill
        cost = calc_earthwork_cost(total_cut, total_fill)
        #       * print the shift, total cut, total fill, and cost for this pass
        print(f"Shift: {shift:.2f} ft, Cut: {total_cut:.2f} yd^3, "
              f"Fill: {total_fill:.2f} yd^3, Cost: ${cost:.2f}")
        #       * if this cost is smaller than the cheapest cost saved so far, save this shift, its grid, its volumes, its total cut, its total fill, and its cost as the new cheapest
        if cost < best_cost:
            best_shift = shift
            best_grid = proposed_grid
            best_volumes = volumes
            best_cut = total_cut
            best_fill = total_fill
            best_cost = cost
        #       * if the size of the total fill is now bigger than the total cut, stop. raising the grid any higher would only add more fill and take away cut, so the cost can't get any better.
        if abs(total_fill) > total_cut:
            keep_going = False
        #       * otherwise add 2 inches (2/12 ft) to the shift and go back to the top of the loop
        else:
            shift = shift + 2 / 12
    #    * report the cheapest shift with its grid, volumes, total cut, total fill, and cost so main.py can use them
    return best_shift, best_grid, best_volumes, best_cut, best_fill, best_cost


# * Read Elevations Algorithm (helper)
#    * take in the workbook name and the sheet name
def read_elevations(filename, sheet_name):
    """Read one elevation sheet from the workbook into a NumPy array."""
    #    * read the whole sheet into a NumPy array, with no header row
    sheet = pd.read_excel(filename, sheet_name, header=None).to_numpy()
    #    * keep only the elevation grid: rows 9 to 28 and columns B to U of the sheet (index 8 up to but not including 28, and index 1 up to but not including 21)
    elevations = sheet[8:28, 1:21]
    #    * report the elevation grid as decimal numbers
    return elevations.astype(float)


# * Compute Differences Algorithm
def compute_differences(existing, proposed_grid):
    """Find the elevation differences, adjusting fill for compaction.

    Parameters:
        existing (np.ndarray): original elevations (ft)
        proposed_grid (np.ndarray): proposed elevations (ft)

    Returns:
        np.ndarray: difference grid (ft), positive = cut, negative = fill
    """
    #    * subtract the proposed grid from the existing grid. a positive number means cut and a negative number means fill.
    difference_grid = existing - proposed_grid
    #    * divide every negative difference (fill) by 0.85 to account for the 15% compaction. cut stays the same.
    difference_grid[difference_grid < 0] = difference_grid[difference_grid < 0] / 0.85
    #    * report the difference grid
    return difference_grid


# * Compute Volumes Algorithm
def compute_volumes(differences, cell_area):
    """Find the earth volume of each cell in cubic yards.

    Parameters:
        differences (np.ndarray): difference grid (ft)
        cell_area (float): area of one cell (ft^2)

    Returns:
        np.ndarray: volume grid (yd^3), positive = cut, negative = fill
    """
    #    * multiply every difference by the cell area to get the volume of each cell in cubic feet
    volume_ft3 = differences * cell_area
    #    * convert the volumes to cubic yards by dividing the cubic feet by 27 (helper function). the sign stays the same, so positive volumes are cut and negative volumes are fill.
    volume_grid = cubic_feet_to_cubic_yards(volume_ft3)
    #    * report the volume grid (in cubic yards)
    return volume_grid


# * Calc Total Cut Algorithm
def calc_total_cut(volumes):
    """Add up the cut volumes.

    Parameters:
        volumes (np.ndarray): volume grid (yd^3)

    Returns:
        float: total cut (yd^3, positive)
    """
    #    * add up only the volumes in the volume grid that are greater than zero
    total = np.sum(volumes[volumes > 0])
    #    * report the total as the total cut (positive)
    return total


# * Calc Total Fill Algorithm
def calc_total_fill(volumes):
    """Add up the fill volumes.

    Parameters:
        volumes (np.ndarray): volume grid (yd^3)

    Returns:
        float: total fill (yd^3, negative)
    """
    #    * add up only the volumes in the volume grid that are less than zero
    total = np.sum(volumes[volumes < 0])
    #    * report the total as the total fill (negative)
    return total


# * Calc Earthwork Cost Algorithm (helper)
#    * take in the total cut (positive) and total fill (negative)
def calc_earthwork_cost(total_cut, total_fill):
    """Find the total on-site plus off-site earthwork cost.

    Parameters:
        total_cut (float): total cut (yd^3, positive)
        total_fill (float): total fill (yd^3, negative)

    Returns:
        float: total earthwork cost ($)
    """
    #    * set the cost rates: $5 per yd³ on-site, $15 per yd³ haul-off, and $25 per yd³ import
    on_site_rate = 5
    haul_off_rate = 15
    import_rate = 25
    #    * find the on-site cost, which is $5 times the total cut plus the size of the total fill. this is all the soil that gets dug up or placed on the site.
    on_site_cost = on_site_rate * (total_cut + abs(total_fill))
    #    * find the net imbalance by adding total cut and total fill. fill is negative, so a positive net means extra cut and a negative net means not enough cut.
    net = total_cut + total_fill
    #    * if the net is positive, the off-site cost is the extra cut hauled away times $15
    if net > 0:
        off_site_cost = net * haul_off_rate
    #    * otherwise, the off-site cost is the extra fill imported times $25
    else:
        off_site_cost = abs(net) * import_rate
    #    * add the on-site and off-site costs together
    cost = on_site_cost + off_site_cost
    #    * report the total earthwork cost in dollars
    return cost


# * Cubic Feet to Cubic Yards Algorithm (helper)
#    * take in a volume (or grid of volumes) in cubic feet
def cubic_feet_to_cubic_yards(volume_ft3):
    """Convert a volume from cubic feet to cubic yards."""
    #    * divide it by 27, since one cubic yard is 3 ft × 3 ft × 3 ft = 27 ft³
    #    * report the volume in cubic yards
    return volume_ft3 / 27


# * Report Cut Fill Algorithm (helper)
#    * take in the cheapest shift, grid, total cut, total fill, and cost
def report_cut_fill(shift, grid, total_cut, total_fill, cost):
    """Print the cheapest shift, its elevations, cut, fill, and cost."""
    #    * report the cheapest shift and the proposed elevations it gives
    print(f"Cheapest shift: {shift:.2f} ft")
    print("Selected proposed elevations (ft):")
    print(grid)
    #    * report its total cut, total fill, and cost
    print(f"Total cut: {total_cut:.2f} yd^3, Total fill: {total_fill:.2f} yd^3, "
          f"Cost: ${cost:.2f}")


# * Plot Volumes Algorithm (helper)
#    * take in the volume grid and the grid spacing
def plot_volumes(volumes, spacing):
    """Draw a contour plot of the cut/fill volume in each cell."""
    #    * make the site distances in feet for each column (x) and row (y) by multiplying the cell numbers by the spacing
    x = np.arange(len(volumes[0])) * spacing
    y = np.arange(len(volumes)) * spacing
    #    * draw a filled contour plot of the volume grid
    plt.figure()
    plt.contourf(x, y, volumes)
    #    * add a color bar labeled with the volume units in cubic yards
    plt.colorbar(label="Volume (yd^3): cut (+), fill (-)")
    #    * label the axes with site distance in feet and add a title
    plt.xlabel("Site distance, east-west (ft)")
    plt.ylabel("Site distance, north-south (ft)")
    plt.title("Cut/Fill Volume per Cell at Cheapest Elevation")


if __name__ == "__main__":
    main()
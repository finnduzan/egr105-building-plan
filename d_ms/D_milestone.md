# Our Super Awesome Project

## Team Resources

- [Discussion guidelines](https://docs.google.com/document/d/1zTY8lapoVjJ_F60w6epDu7mBj7TG5H9GEtdHJUVPBRg/edit?usp=sharing)
- [Team Charter](https://docs.google.com/document/d/1RA_ImI8JjWA9r30PCEZ-TXWICiGnNuGKHjbz3jhPANo/edit?usp=sharing)
- [Planning Document](https://docs.google.com/spreadsheets/d/1AeVS-nb4nS1vO70UuHup9FxBLcVb1TE4em-ZxGt9bQk/edit?usp=sharing)

## Background

We are designing a small multi-story commercial building and its site in Durham, NC. The sloped lot must first be graded to one flat elevation (*cut and fill*), then the gravity system (*columns* and *footings*) and lateral system (*wind resistance*) must be sized so the structure and the soil under it safely carry the loads. Our program splits this into four connected design problems, one per team member, sharing the assumptions in `common.py`: 100 psf floor *dead load*, 100 psf floor *live load*, 50/20 psf roof dead/live load, 4000 psi concrete, 60,000 psi rebar (#7 bars), 4500 psf *allowable soil bearing*, and a table of wind pressures by height.

### Units

- *psf* (pounds per square foot): a pressure or area load. Floor loads, wind pressure, and soil bearing are in psf.
- *psi* (pounds per square inch): a stress or material strength. Concrete strength f'_c = 4000 psi and steel yield stress f_y = 60,000 psi are in psi (1 psi = 144 psf).
- *kip*: a force, 1 kip = 1000 lb. Column loads are in kips; 1 ksi = 1000 psi.

### Cut and fill

In site work, *cut and fill* is the process of moving earth to turn an uneven lot into a level surface for building. Wherever the existing ground sits higher than the target elevation, soil is *cut*, meaning it is excavated and removed; wherever the ground sits lower, soil is *filled*, meaning it is brought in, placed, and compacted. The goal is to choose the finished elevation that costs the least to build, and the cheapest case is usually a *balanced* site where the soil cut from the high side is reused as fill on the low side so very little has to be trucked in or hauled away.

Elevation data is stored as a *grid*. The site is surveyed at regular spacing, so the elevations become a two-dimensional array, which in Python is a list of lists. Each entry is the ground elevation in feet at one location on the grid, and every cell covers the same plan area. Our data is a 5 × 5 list of lists called `elevations` with a cell area of 625 ft², so each cell is 25 ft by 25 ft; the rows run north–south and the columns run east–west. In the course procedure the elevations are given at the grid corners and the four corners of a cell are averaged, but in our C-milestone data each value is treated directly as the elevation of one cell.

The volume of earth in one cell comes from the *elevation change*, which is the existing elevation minus the proposed elevation: Δ = existing − proposed. A positive Δ means cut and a negative Δ means fill. The *volume unit* for a cell is that change multiplied by the cell area, V = Δ × A_cell, which gives cubic feet, and dividing by 27 converts to cubic yards, the unit earthwork is priced in. The *total cut* is the sum of all the positive cell volumes and the *total fill* is the sum of the absolute values of all the negative cell volumes. For example, a cell that is cut 2.25 ft gives 2.25 × 625 / 27, or about 52 yd³.

The *cost of earthwork* is computed per cubic yard, and moving soil around within the site is much cheaper than trucking it on or off the property. The soil that is cut and reused as fill on site is charged an *on-site* rate (about $5 per yd³ in the reference example), while any imbalance is charged *off-site* rates: excess cut has to be hauled away (about $15 per yd³) and any shortage of fill has to be imported (about $25 per yd³). So the on-site volume is the smaller of total cut and total fill, the haul-off volume is any cut left over beyond the fill, the import volume is any fill needed beyond the cut, and the total cost is each of these volumes times its unit rate. 

*Soil compaction* has to be accounted for because excavated soil is loose, and when it is placed as fill and compacted it takes up less volume than it did in the ground. That means one cubic yard of cut does not produce one cubic yard of finished fill. To correct for this, the fill volume is scaled up by a *shrinkage* (or *percent compaction*) factor so that enough bank-measure soil is cut to make the compacted fill: required fill = compacted fill / (1 − shrinkage). In the course's worked example this is done by dividing the negative (fill) elevation changes by (1 − % compaction) before the volumes are summed. Compaction pushes the balanced elevation slightly lower, because every yard of fill now needs more than a yard of cut to make it.

The sketch below shows an *elevation grid* and its corresponding *volume grid*: the existing elevations, the difference grid at a proposed level, and the resulting cut (+) and fill (−) volumes in each cell..

![Elevation grid and corresponding volume grid](IMG_6675.jpeg)

References: [Cut-and-fill procedure (U. Memphis CIVL 1112)](https://www.ce.memphis.edu/1112/notes/project_3/ponds/cut-and-fill_1.pdf); [Worked cut-and-fill example](https://www.ce.memphis.edu/1112/homework/Spring_2026/assignment_13_part2.html).

### Structural engineering: Load and Resistance Factor Design

*Load and Resistance Factor Design (LRFD)* is basically a structural design method that accounts for uncertainty in both the loads applied to a structure and strength of the structure.

*Service load* is the actual unfactored load weight or force expected to act on a structure during its normal day to day use. *Factored load* is the service load multiplied by safety factors to account for uncertainties and extremes.

A *strength reduction factor* is a multiplier used to reduce the calculated theoretical strength of a building member ensuring the design remains safe. For bending it is .9, for axial tension .9, for axial compression of spiral columns is .75, for axial compression of tied columns .65, for shear it is .75. The code equations for axial compression, shear, and bending are

```
Axial compression:  Pn = .85 * fc * Ac + fy * As
                    Pu = phi * alpha * Pn
Shear:              Vu = phi * (Vc + Vs)
Bending:            Mn = rho * fy * b * d**2 * (1 - (.59 * rho * fy) / fc)
                    Mu = phi * Mn
```

Loads are calculated with *tributary area* by multiplying the assigned surface area or width that a structural member supports by the intensity of the applied loads. The sketch below shows the tributary area for axial column load (top-down) and for wind load (lateral).

![Tributary area for axial column load (plan) and for wind load (elevation)](Column.png)
![crossectional view of column design](crosssection.png)

*Reinforced concrete* is concrete mixed containing steel reinforcement bars or *rebar*. The net *area of concrete* is found by subtracting the steel area from the gross cross-sectional dimensions. The *area of steel* is just the total cross-sectional area of the steel reinforcement. And *gross area* is base times height. The *reinforcement ratio* equation is the cross sectional area of the longitudinal reinforcement divided by the cross sectional of the concrete column. The *axial compressive strength* of a reinforced concrete member is

```
.85 x (Gross cross-sectional area of the concrete member - Total area of longitudinal steel reinforcement) + Specified yield strength of the steel reinforcement x Total area of longitudinal steel reinforcement
```

The units used throughout are *psf* = pounds per square foot, *psi* = pounds per square inch, and *kip* = kilopound.

References: [Ochshorn, *Structural Elements for Architects and Builders*, Ch. 5 (columns) and Appendix A-5.5](https://jonochshorn.com/structuralelements/Ochshorn-Structural-Elements-3.3.pdf).

### Footings

In construction, a *footing* is the enlarged base area where loads are transferred into the soil beneath it. Because soil is extremely weak, the footing must be spread at a specific area in order to ensure that the columns or walls are being supported properly and safely. Without footing, buildings would easily collapse as the load wouldn't be supported, leading to excessive stress and structural failure.

*Allowable soil bearing* is the maximum pressure that a specific amount of soil can handle without undergoing excessive stress or shear failure. This pressure is directly related to finding the required area for footing: required footing area = applied column load / allowable soil bearing (or pressure).

There are three failure modes that a footing must be checked against. In *one-way shear*, the footing behaves as a wide area that is cantilevered and extends from the column face. This failure occurs as a diagonal crack across the width of the footing. This is typically found at a critical section that is a length, d, from the column face. A *two-way shear*, otherwise known as a *punching shear*, occurs when a column threatens to puncture or punch through a footing area along a pyramid shaped surface around the column. The critical perimeter for this type of failure is found at a distance of d/2 from each side of the column. *Bending (flexure)* failure occurs when the upward-acting soil pressure begins to cause the footing area to bend or flex on the bottom face. The critical section for this type of failure is found at the face of the column.

Each failure mode governs a different part of the design. Two-way shear governs the *footing thickness* as its capacity depends on the footing depth around a specific and small critical perimeter. One-way shear also governs footing thickness as the diagonal cracks along the width of a footing need to be taken into consideration for it. Soil bearing capacity is what influences the *footing width* as there needs to be a specific or minimum amount in order to support the pressure caused by the soil. Bending governs the *area of steel reinforcement*, as it is required in order to minimize how much the footing area flexes.

![Footing failure modes: one-way shear, two-way punching shear, and bending](Footing.png)

References: [Concrete footing design reference](https://steelcalculator.app/reference/concrete-footing-design/); [Pad footing failure modes (SkyCiv)](https://skyciv.com/quick-calculators/pad-footing-calculator/#about); [Spread footing failure modes (Bentley RAM)](https://docs.bentley.com/LiveContent/web/RAM%20Structural%20System%20Help-v4/en/GUID-9008D48D-DBB2-4564-AB7E-F867D9C681CF.html); [Ochshorn, flexural design of reinforced concrete](https://jonochshorn.com/structuralelements/book/5.07-beams.html).

### Wind Force Resistance

A *Main Wind Force Resisting System* is the collection of structural elements that work together to resist the overall wind forces that act on a building. It transfers all of these forces down to the foundation.

Wind pressure varies with height according to the equation

```
qz = 0.00256 Kz Kzt Kd V²
```

*Overturning moment* is the rotational effect created when lateral winds act at a height above a building's foundation. It can make the building rotate and tip over. *Force couple* is two equal and opposite parallel forces separated by a distance and have a net force of 0. *Tension* is a pulling force that elongates structural parts and *compression* is a pushing force that shortens and squeezes a structure.

The sketch below shows a building subject to wind shear that produces an overturning moment, with the forces on the outer columns assuming they are the only ones resisting the overturning moment.

![Building under wind shear: overturning moment and forces on the outer columns](wind_sketch.png)

There are two failure modes to check. In *uplift* at the windward column, as wind tries to overturn the building, the windward side wants to lift off the foundation. The factored load for this check is 0.9D + 1.0W. For *allowable soil bearing* at the leeward column, wind overturning increases the downward compression on that side. The factored load for this check is D + 0.6W.

References: [Shear wall introduction (McVicker)](https://mcvicker.com/vwall/page001.htm); [Wind shear loads by tributary area (BG Structural Engineering)](https://www.bgstructuralengineering.com/BGSMA/BGTribArea/BGSMA_TA_03.htm); [Wind pressure formula per ASCE 7-16](https://www.littlepeng.com/single-post/wind-load-calculation-as-per-asce-7-16).


## Algorithms

### Role 1: Cut and Fill   
Lead: Finn Duzan

#### Input Data

- List of data 
- Constant X

#### Equations
Elevation difference (per cell):   Δ = existing elevation − proposed elevation        (ft)   

                                    Δ > 0 means cut, Δ < 0 means fill   

Volume in cubic feet (per cell):    V_ft3 = Δ × A_cell                                  (ft³)   
Convert to cubic yards (per cell):  V_yd3 = V_ft3 / 27                                  (yd³)   
Total cut:                          Cut  = sum of every V_yd3 that is greater than 0   
Total fill:                         Fill = sum of |V_yd3| for every V_yd3 less than 0   
Imbalance:                          I = |Cut − Fill|   
On-site volume:                     V_onsite = min(Cut, Fill)   
Haul-off volume:                    V_haul   = max(Cut − Fill, 0)   
Import volume:                      V_import = max(Fill − Cut, 0)   
Total earthwork cost:               Cost = 5 × V_onsite + 15 × V_haul + 25 × V_import   ($)


#### Steps
* Main function
   * import the elevations list and the cell area from `cut_fill_1`
   * set the cost rates: $5 per yd³ on-site, $15 per yd³ haul-off, and $25 per yd³ import
   * figure out how many rows and columns the elevation grid has so the proposed grid can be built the same size
   * set the proposed elevation to 95 ft to start
   * set up variables to remember the best-balanced elevation found so far, along with its total cut, total fill, and imbalance. start the imbalance at a very large number so the first pass always replaces it.
   * set up variables to remember the cheapest elevation found so far and its cost. start the cost at a very large number too.
   * repeat the following steps until the stopping condition is met:
      * build a proposed elevation grid that is the same size as the existing grid, with every cell set to the current proposed elevation (helper function)
      * call the compute differences function with the existing elevations and the proposed grid to get the difference grid
      * call the compute volumes function with the difference grid and the cell area to get the volume grid in cubic yards
      * call the calc total cut function and the calc total fill function on the volume grid
      * find the imbalance between total cut and total fill (take the absolute value)
      * call the calc earthwork cost function with the total cut, total fill, and the three cost rates
      * if this imbalance is smaller than the best imbalance saved so far, save this elevation, its total cut, its total fill, and its imbalance as the new best balance
      * if this cost is smaller than the cheapest cost saved so far, save this elevation and its cost as the new cheapest
      * if the total fill is now bigger than the total cut, stop. raising the site any higher would only add more fill and take away cut, so neither the balance nor the cost can get any better.
      * otherwise add 3 inches (0.25 ft) to the proposed elevation and go back to the top of the loop
   * report the best-balanced elevation with its total cut, total fill, and cost
   * report the cheapest elevation with its total cut, total fill, and cost
* Compute Differences Algorithm
   * create an empty list for the difference grid
   * for each row in the existing elevations, do the following:
      * create an empty list for this row of differences
      * for each cell in the row, subtract the proposed elevation from the existing elevation and add the result to the row list. a positive number means cut and a negative number means fill.
      * add the finished row list to the difference grid
   * report the difference grid
* Compute Volumes Algorithm
   * create an empty list for the volume grid
   * for each row in the difference grid, do the following:
      * create an empty list for this row of volumes
      * for each difference in the row:
         * multiply the difference by the cell area to get the volume in cubic feet
         * convert the volume to cubic yards by dividing the cubic feet by 27 (helper function)
         * add the cubic yard volume to the row list. the sign stays the same, so positive volumes are cut and negative volumes are fill.
      * add the finished row list to the volume grid
   * report the volume grid (in cubic yards)
* Calc Total Cut Algorithm
   * set a running total to zero
   * for each volume in each row of the volume grid, if the volume is greater than zero, add it to the running total
   * report the running total as the total cut
* Calc Total Fill Algorithm
   * set a running total to zero
   * for each volume in each row of the volume grid, if the volume is less than zero, add its absolute value to the running total
   * report the running total as the total fill (as a positive number)
* Calc Earthwork Cost Algorithm (helper)
   * take in the total cut, total fill, on-site rate, haul-off rate, and import rate
   * find the on-site volume, which is the smaller of total cut and total fill. this is the soil that gets dug up and reused on the site.
   * find the haul-off volume, which is total cut minus total fill if cut is bigger, otherwise zero
   * find the import volume, which is total fill minus total cut if fill is bigger, otherwise zero
   * multiply each volume by its rate and add the three together
   * report the total earthwork cost in dollars
* Make Level Grid Algorithm (helper)
   * take in the proposed elevation, the number of rows, and the number of columns
   * build a list of lists with that many rows and columns where every cell holds the proposed elevation
   * report the grid, so it can be passed to compute differences alongside the existing elevations
* Cubic Feet to Cubic Yards Algorithm (helper)
   * take in a volume in cubic feet
   * divide it by 27, since one cubic yard is 3 ft × 3 ft × 3 ft = 27 ft³
   * report the volume in cubic yards


---

### Role 2
Adi
 #### Input Data

- Dead load of 120 kips and live load of 100 kips (service loads for one interior column)
- Reinforcement ratios from 1.0% to 4.0% in 0.5% increments
- From `common.py`: `fcp` = 4000 psi (concrete compressive strength) and `fy` = 60000 psi (steel yield stress)
- Load factors 1.2 for dead load and 1.6 for live load
- Strength reduction factor φ = 0.65 for tied columns, with α = 0.80 for accidental eccentricity
- Column dimensions rounded up to the nearest 2 inch increment

#### Analytical equations: 
#### Analytical Equations

**Factored load design**

```
Factored design load = (1.2 * dead load) + (1.6 * live load)
```

**Required gross column area**

```
Required gross column area = (factored design load) / (resistance factor * [.85 * specified compressive strength of concrete * (1 - reinforcement ratio) + yield strength of reinforcing steel * reinforcement ratio])
```

**Required square column dimension**

```
Required square column width = sqrt(required gross column area)
```

**Actual gross column area**

```
Actual gross column area = (rounded column dimension)^2
```

**Area of longitudinal reinforcement**

```
Area of longitudinal steel reinforcement = selected reinforcement ratio * actual gross column area
```

**Actual reinforcement ratio**

```
Actual reinforcement ratio = (area of longitudinal steel reinforcement) / (actual gross column area)
```

**Nominal axial strength**

```
Nominal axial strength = 0.85 * specified compressive strength of concrete * (area of concrete) + (yield strength of reinforcing steel * area of longitudinal steel reinforcement)
```

**Factored axial capacity**

```
Factored axial capacity = resistance factor * nominal axial strength
```

#### Steps

* Main function
   * Set the following values: 120 kips for dead load, 100 kips for live load, 1.0% to start reinforcement ratio, 4.0% to stop ratio, and 0.5% to the reinforcement ratio increment.
   * Calculate the factored design load by adding (1.2 x dead load) + (1.6 x live load)
   * Call the function that determines the acceptable reinforcement ratios
   * Input the calculated factored design load, starting reinforcement ratio, stopping reinforcement ratio, and reinforcement increment into the function.
   * Use the acceptable reinforcement ratios returned from the function as an input for the column design function
   * Calculate the column dimensions for each acceptable reinforcement ratio
   * Round each calculated column dimension up to the nearest 2 inch increment
   * Report the different column dimensions and their corresponding actual reinforcement ratios
* Acceptable Reinforcement Ratios algorithm
   * Create an empty list for the acceptable reinforcement ratios
   * For each reinforcement ratio from 1.0% to 4.0% using 0.5% increments do the following:
      * Calculate the required column area using the design load and reinforcement ratio
      * Calculate the nominal axial strength of the column using Axial Strength = .85(specific compressive strength of concrete) x ( Gross cross-sectional area of column - total area of longitudinal steel reinforcement) + yield strength of the reinforcing steel x total area of longitudinal steel reinforcement.
      * Apply the appropriate resistance factor to the nominal strength
      * Compare the factored column strength to the design load
         * If the column strength is less than the design load, then move on to the next reinforcement ratio
         * If the column strength is greater than or equal to the design load, then add the reinforcement ratio to the acceptable reinforcement ratio list
   * Report the list of acceptable reinforcement ratios
* Design column algorithm
   * Create an empty list for the column dimensions and actual reinforcement ratios
   * For each acceptable reinforcement ratio do the following:
      * Calculate the required column are using the design load and reinforcement ratio
      * Calculator the required column dimension from the required column area
      * Round the calculated column dimension up to the nearest 2 inch increment
      * Calculate the actual column area using the rounded column dimension
      * Calculator the actual reinforcement area using the rounded column area and the reinforcement ratio
      * Recalculate the actual reinforcement ratio using the actual column area and reinforcement area
      * Recalculate the axial strength of the column using the rounded column dimension and actual reinforcement ratio
      * Apply the resistance factor to the calculated axial strength
      * Check the column for axial failure
         * If the factored axial strength is less than the design load increase the column dimension to the next 2 inch increment and repeat the axial strength check
         * If the factored axial strength is greater than or equal to the design load continue
      * Add the rounded column dimension and actual reinforcement ratio as an ordered list
   * Report the list of candidate column dimensions and actual reinforcement ratios
---

### Role 3: Footing Design
Marvin
#### Input Data

- Dead load of 120 kips and live load of 100 kips
- Column width of 14 inches
- From `common.py`: `q_allow` = 4500 psf, `fcp`, `fy`, `rebar_area` = 0.6 in², `rebar_dia` = 0.875 in, `cover` = 3 in
- Candidate footing thicknesses h from 12 to 28 inches in 1 inch increments

#### Analytical equations: 
## Main

```
service_load  = dead_load + live_load
factored_load = 1.2 * dead_load + 1.6 * live_load
footing_width = 12 * sqrt(service_load / (q_allow / 1000))   # round to nearest 3 in
```

## design_thickness_area_steel

```
eff_depth      = thickness - cover - rebar_dia
soil_pressure  = factored_load / footing_width^2
shear_demand   = factored_load - soil_pressure * (column_width + eff_depth)^2
shear_capacity = 0.75 * 4 * sqrt(fcp) * 4 * (column_width + eff_depth) * eff_depth
```

## design_area_steel

```
overhang       = (footing_width - column_width) / 2
moment         = soil_pressure * footing_width * overhang^2 / 2
a              = steel_area * fy / (0.85 * fcp * footing_width)
steel_area     = moment / (0.9 * fy * (eff_depth - a / 2))
min_steel_area = 0.0018 * footing_width * thickness
steel_area     = max(steel_area, min_steel_area)
num_rebar      = ceil(steel_area / rebar_area)
```

   

#### Steps
* Main function
   * set the following values to each one: 120 kips to dead load, 100 kips to live load, and 14 inches to column width.
   * calculate the service load by adding the dead load and live load together
   * calculate the factored load by adding (1.2 times dead load) + (1.6 times live load)
   * calculate the required footing width using the service load and the allowable soil bearing pressure, then round to the nearest 3 inch increment.
   * call the functions that calculate the design thickness and steel areas
   * input the given column width and the calculated factored load and footing width into the functions.
   * for each calculated thickness found, calculate the total number of rebar needed and the total length of rebar needed.
   * compare all of those calculations and select the one that required the least amount of rebar length.
   * report the footing thickness, number of rebar, length of rebar, and footing width.
* Design_Thickness_Area_Steel Algorithm
   * create two empty lists: one for the proper footing thicknesses, and one for the corresponding steal areas.
   * for each thickness from 12 to 28 inches, in 1 inch increments, do the following steps:
      * Calculate effective depth using thickness.
      * Check how the footing would work against two way shear using factored load, footing width, effective depth, and column width.
         * if this check fails, then move on to the next thickness
         * if the check passes, then continue to calculate the soil pressure under the footing
      * move on to the design area steel calculations, using thickness, effective depth, soil pressure, footing width, and column width.
      * add the passing thickness to the thickness list, and the calculated steel area into the steal area list.
   * report those two lists
* design area steel algorithm
   * calculate the bending moment at the face of the column using the soil pressure acting on the overhanging portion of the footing.
   * find the stress block depth by multiplying the calculated effective depth by 0.1
   * repeat the following procedure until the required number of rebar stops changing:
      * using the stress block depth, calculate the required area of steel from the bending moment.
      * using that steel area, recalculate the stress block depth.
      * determine the number of rebar that this steel area requires.
   * calculate the minimum area of steel that this footing size requires.
   * Compare the calculated steel area and the minimum steel area and choose the one that is the largest value.


---

### Role 4: Wind Resistance System
Leo Brown
#### Input Data
- `wind_zones` wind pressure by height. Imported from `common.py`
   -15 ft :20 psf
   -30 ft :23 psf
   -45 ft :25 psf
   -60 ft :27 psf
   -75 ft :28 psf
- `q_allow`: allowable soil bearing pressure. Imported from `common.py`
   -4500 psf
- Number of stories: 5
- Story height: 13 ft
- Footing height: 4 ft
- Column spacing: 20 ft
- Building width: 100 ft
- Dead load carried by one column: 120 kips
- Live load carried by one column: 100 kips
- 1000 Pounds per kip

#### Steps
* Main function main()
   * Import `wind_zones` and `q_allow` from `common.py`
   * Set the number of stories to 5
   * Set the story height to 13 ft
   * Set the footing height to 4 ft
   * Set the column spacing to 20 ft
   * Set the building width to 100 ft
   * Set the dead load on one column to 120 Kips
   * Set the live load on one column to 100 Kips
   * Call the calculate_wind_shear function using the number of stories, story height, and column spacing to get the list of wind shear forces and heights where the forces are acting.
  * Set overturning moment to 0
   * Go through each wind shear force and its height
      * Multiply wind shear force by its distance above the footing
      * Add this moment to the total overturning moment
   * Divide the overturning moment by the distance between the outermost columns for tension and compression.
   * Check to see if the windward column experiences uplift
   * Check to see if the leeward column's compression exceeds the allowable soil bearing pressure.
   * Report the overturning moment and tension/compression, and report whether each column fails or not.
* Wind pressure algorithm wind_pressure(height)
   * Use height in feet and go through wind zones
   * Find the wind zone where the height is greater than or equal to the given height
   * Get the wind pressure and then find the distance from the given height to the top of the wind zone.
 * Return the wind pressure and distance to the next zone
* Calculate Wind Shear algorithm calculate_wind_sheer(n, story_height, column_spacing)
   * Create a list for wind shear forces and heights
   * Go through each story from the bottom
   * For the bottom half of each story:
      * Find height covered by bottom half of the story.
      * Calculate the wind force over the bottom half of the story
      * Add wind shear force to force list
      * Add the height of the bottom of the story to the height list.
   * For the top half of each story.
      * Find the height covered by the top half.
      * Calculate the wind force over the half story
      * Add wind shear and height of the story to lists.
   * Calculate for every story
   * Return the lists


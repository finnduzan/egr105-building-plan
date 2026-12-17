# Building Design: B Milestone

For this milestone, the team will enhance the solutions from the C Milestone by reading elevation data from an Excel sheeet, using NumPy arrays for calculations, optimizing earthwork and footing costs, and integrating the four roles into one building design program. Outside packages are permitted for this milestone.

## AI Policy

**AI Tutor**  
You may utilize AI chat like a tutor, asking questions a TA would be willing to answer. For example, you might ask for resources for domain knowledge or how to do something in Python. 

You may *not* use AI to generate code, as that is a key learning objective in this milestone! Copy/pasting AI generated output or viewing it while you write your code are not allowed in this milestone.

You may do an internet search for how to implement a part of your algorithm in code and see an AI Overview. You may use this to get an idea or find documentation, but you are responsible for researching a new method and understanding how it works.

## Specifications

Here we provide the format of the provided data and the specifications for the individual roles and the integration of the team's code.

### Data

We provide `cut_fill_data.xls`, an Excel workbook with two sheets: `Original elevations` and `Proposed Elevations`. Treat the grid spacing as 10 ft in each direction, so each cell has an area of 100 square feet.

We also provide `common.py`, which contains floor and roof dead/live loads, concrete and reinforcement properties, allowable soil bearing pressure, concrete cover, and material cost rates. Use these shared values consistently across roles. The C Milestone wind-pressure zones are replaced by the height-dependent pressure calculation for this milestone.

Building area means the footprint area in square feet, not the total floor area across all stories. Assume a square building footprint and a regular square column grid. 

### Cut and Fill

Implement code that computes the desired cut and fill in `cut_fill.py`.

Specifically, you should:

- Read the original and proposed elevations from the Excel workbook into NumPy arrays.
- Compute elevation differences.
- Account for 15% compaction by dividing negative elevation differences by 0.85 before calculating volumes.
- Estimate each cell's volume in cubic yards.
- Calculate total cut as a positive volume and total fill as a negative volume.
- Calculate on-site handling cost at $5 per cubic yard of cut plus the magnitude of fill. Calculate off-site cost from the net imbalance: $15 per cubic yard of excess cut removed, or $25 per cubic yard of additional fill imported. Total earthwork cost is the sum of on-site and off-site costs.
- Iteratively shift the entire proposed elevation grid uniformly up or down to find the lowest total cost among the elevations considered. Iterate using 2 inch shifts, and print the cost for each iteration.
- Report the selected proposed elevations, cut and fill volumes, and total earthwork cost.
- Plot the selected cut/fill volume grid as a contour plot. Label the horizontal axes with site distance in feet and identify cut/fill volume units as cubic yards.

### Column Design

Implement code that computes the column design in `column_design.py`.

Specifically, you should:

- Create an array of candidate column spacings (about 10 ft to 40 ft).
- Adjust each candidate spacing to fit a whole number of equal bays across the square footprint. Use the actual spacing to calculate the tributary area of an interior column.
- Calculate the total dead and live load per column using the number of stories, one roof, and the tributary area.
- Calculate factored column demand using 1.2 times the dead load plus 1.6 times the live load.
- Create an array of candidate reinforcement ratios from 1.0% to 4.0%. Assume tied columns and four reinforcing bars of the size provided in `common.py`.
- Calculate the column dimensions and axial capacity for each reinforcement ratio. Use gross cross-sectional area, including concrete and steel, to calculate the square column width.
- Check combinations of spacing and reinforcement ratio for axial strength using the strength reduction factor of 0.65.
- Select the largest actual spacing with at least one feasible design. At that spacing, select the smallest reinforcement ratio that passes the strength check. The selected spacing and ratio must be feasible together.
- Report actual spacing (ft), column width (in), reinforcement ratio, and dead/live loads per column (lb). Report if no candidate design passes.

Note: Using NumPy, you can do this without any for loops!

### Footing Design

Implement code that computes the footing design in `footing_design.py`.

Specifically, you should:

- Use the actual column spacing and column width from column design. Calculate the loads per column using the same story count and tributary area as column design and wind resistance.
- Calculate the square footing width from the service load and allowable soil bearing pressure. Round the width up to the next 3 in increment.
- Create an array of candidate thicknesses from 12 in to 36 in, inclusive, in 2 in increments.
- Use the factored load for the shear and flexural design checks.
- Apply two-way and one-way shear checks to retain only thicknesses that support shear loading.
- Apply flexural design criteria to calculate the area of steel required to resist bending. Starting with an initial stress block depth of 0.1 times the effective reinforcement depth, iteratively update the area of steel and stress block depth until the required number of bars stops changing. Include an iteration limit and report failure to converge.
- Check against the minimum area of steel, and round the required number of bars up to a whole number. Provide reinforcement in both directions, but you only need to do the check in one direction.
- Choose the feasible footing thickness and reinforcement with the lowest total concrete and reinforcement cost. Convert concrete volume to cubic yards and total bar length in both directions to feet before applying the rates in `common.py`.
- Report footing width and thickness (in), required steel area per direction (square inches), bar count per direction, and total cost. Report if no candidate design passes.

For testing, before you have results from column design, use a 14 in square column at 18 ft spacing and a five-story building with one roof.

Note: Using NumPy, you can do this without looping over the candidate thicknesses. The flexural design does involve iteration, however.

### Wind Resisting System

Implement code that checks the lateral force resisting system in `wind_resist.py`.

Specifically, you should:

- Write a function to calculate wind pressure at a given building height:
  - Use the [ASCE Hazard Tool](https://ascehazardtool.org/) with Risk Category I and the default soil class to find the wind speed for Durham, NC. Record the wind speed and code edition used.
  - Use the simplified velocity-pressure model from the project's domain knowledge: exposure C, Kzt = 1.0, and Kd = 0.85. For the exposure coefficient, use alpha = 9.5, zg = 900 ft, and a minimum evaluation height of 15 ft. Use mph for wind speed and psf for pressure.
- Calculate wind forces and their application heights by dividing each story into bottom and top halves. Use the pressure evaluated at the midpoint of the full story for both halves. Apply the bottom half's force at the bottom floor level and the top half's force at the top floor level.
- As in the C Milestone, set the force for the bottom half of the lowest story to zero because the base reaction does not load the frame.
- Calculate the overturning moment about the footing level, including the specified vertical distance from the building base to that level. Use 4 ft for this distance in testing; it is separate from the footing thickness selected by footing design.
- Calculate the tension/compression couple assuming only the outermost columns resist overturning. Use the building width as the couple's lever arm and the actual column spacing as the tributary width for wind force.
- Calculate loads per column using the same story count and tributary area as column and footing design.
- Check the windward column for uplift using reduced dead load, as in the C Milestone.
- Check the leeward footing for exceeding allowable soil bearing using the footing area returned by footing design and the C Milestone loading assumptions.
- Report the half-story forces and application heights, overturning moment, couple force, and pass/fail results for uplift and soil bearing. Label units and the meaning of each check clearly.

For testing, before you have results from column and footing design, use columns spaced 18 ft apart, five stories at 13 ft per story, a 4 ft vertical distance to the footing reference level, and a 100 ft building width. Use a 10 ft square footing for this standalone test. What happens when columns are closer together (10 ft) or farther apart (20 ft)?

Note: Using NumPy, you can do this without any for loops!

### Integration

The team will integrate their individual parts into one program that designs an elevation plan, columns, and footings and checks wind resistance.

The program should have one main file that imports other code as modules. Its main function should accept an elevation workbook, building footprint area, number of stories, and uniform story height, then call the functions in your modules. Calculate building width from the square footprint. Use the same shared constants and building inputs in every role.

The program should:

1. Run the cut and fill design, and display the contour plot and earthwork summary.
2. Run column design to select a feasible actual spacing, width, and reinforcement ratio.
3. Pass actual spacing and column width to footing design, along with the building inputs needed to calculate loads.
4. Pass actual spacing and the designed footing area to wind resistance, along with building width, story count, story height, and the footing reference-level distance. If wind checks fail, reconsider column spacing and rerun column, footing, and wind checks together.
5. Stop when all checks pass or no candidate design remains. Make sure your program reports an unsuccessful search and does not just keep running.

Role functions should return the values needed by teammates, rather than only printing results. Imported modules should not run their standalone programs or generate output on import.

### Documentation

The B Milestone also asks you to document and organize your work. Here are the requirements for how to do so.

#### File Organization

The team Git repository should be clearly organized. A `README.md` should be at the root level. Move your C Milestone work to a subdirectory, and organize your B Milestone code as follows:

```
├── README.md
├── common.py
├── main.py
├── cut_fill.py
├── column_design.py
├── footing_design.py
├── wind_resist.py
├── c_ms
│   ├── cut_fill.py
│   ├── column_design.py
│   ├── footing_design.py
│   ├── wind_resist.py
```

Note: `common.py` represents any module that is shared between the others, but you do not need to use that name.

#### Version Control

Each team member should have a minimum of three commits with **significant** changes to the project, where commit messages should describe what changes were made.

#### README

The `README.md`, which is markdown file, has a title and all required sections from the template provided. 

See this resource for markdown format <https://www.markdownguide.org/basic-syntax>

#### Docstrings

Each function should have a docstring, i.e. a comment in triple quotes directly under the function declaration. Helper functions have a one-line docstring that describes what they do. 
**Important functions** have a multi-line docstring with description of function, as well as parameters and return values, as specified in PEP: <https://peps.python.org/pep-0257/>

Elsewhere in the code, write a comment for anything complex or unusual to help the reader understand your approach.

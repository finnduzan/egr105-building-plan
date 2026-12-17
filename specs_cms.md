# Building Design: C Milestone

For this milestone, each team member will write a Python program to design a component of a new building and its site. You will determine the optimal flat elevation, and choose column and footing dimensions. 

*For the C milestone, the use of outside packages for this program is not permitted.  Only the Python standard library can be used.*

## AI Policy

**AI Tutor**  
You may utilize AI chat like a tutor, asking questions a TA would be willing to answer. For example, you might ask for resources for domain knowledge or how to do something in Python. 

You may *not* use AI to generate code, as that is a key learning objective in this milestone! Copy/pasting AI generated output or viewing it while you write your code are not allowed in this milestone.

You may do an internet search for how to implement a part of your algorithm in code and see an AI Overview. You may use this to get an idea or find documentation, but you are responsible for researching a new method and understanding how it works. For example, if you searched "how to iterate over a list in python and get index", there may be an example of a for loop and the `enumerate` function, as well as an example with the `range` function. You could then either decide to use the range style, since you understand it already, or you could research "python.org enumerate" to learn about a new function.

## Data

For this milestone, we provide sample existing elevation data in a list of lists.

```python
from cut_fill_1 import elevations, area
```

## Team Roles

### Cut and fill

Write a Python program that determines the optimal elevation for the building site.

Specifically, you should:

- Create a file `cut_fill.py` with a `main` function that runs your program.
- Import the elevation data
- Write the function `compute_differences`, which takes two parameters, the original and proposed elevations. This function should return a list of lists representing the differences between original and proposed elevation.
- Write the function `compute_volumes`, which should take the elevation differences and area of one cell and compute the earth volumes represented by each one.
- Write the functions `calc_total_cut` and `calc_total_fill`, which take the volumes and return the sum of cut or fill volumes respectively.
- In main, call your functions to find the optimal level elevation for the site. Fore this milestone, begin at 95 ft proposed elevation, and increment higher by 3 in per iteration until you find the optimal cut/fill. For each proposed elevation, print the elevation, cut, and fill. Print the best proposed elevation and best total cut/fill.

### Column design

Write a Python program that designs column dimensions for a given load.

Specifically, you should:

- Create a file `column_design.py` with a `main` function that runs your program.
- Write the function `acceptable_reinforcement_ratios`, which has parameters: design load, start reinforcement ratio, stop reinforcement ratio, and increment. This function iterates from the start to end ratio (inclusive) by increment and returns a list of ratios that satisfy load and resistance factor design.
- Write the function `design_column`, which has parameters: design load and reinforcement ratios (as returned from previous function). This function iterates over acceptable reinforcement ratios, finds the column dimension to the nearest 2 inches and rechecks the design for axial failure. It returns a list of tuples, each the rounded column dimension and actual reinforcement ratio.
- In main, use the functions you have written to find candidate column dimensions for a given load. For this milestone, use a dead load of 120 kips and live load of 100 kips for this column. Consider reinforcement ratios from 1.0 to 4.0 % in 0.5 % increments. Your program should print the acceptable target reinforcement ratios and each designed column dimension with its actual reinforcement ratio.

### Footing design

Write a Python program that designs the dimensions of a column footing and the number of rebar for reinforcement.

Specifically, you should:

- Create a file `footing_design.py` with a `main` function that runs your program.
- Calculate the service load and factored load
- Calculate the footing width, given the allowable soil bearing and rounded to the nearest 3 in increment.
- Write the function `design_thickness_area_steel`, which takes three parameters, the factored load, footing width, and column width. This function should iterate over candidate footing thicknesses (h) from 12 to 28 in (1 in increments), and return two lists, the candidate thicknesses and the corresponding area of steel. This function should first do a two-way shear check, then design the area of steel by calling the following function:
- Write the function `design_area_steel`, which takes parameters: footing thickness, effective depth of reinforcement, soil pressure, footing width, and column width. It should iteratively determine the area of steel corresponding to the footing thickness by choosing the area of steel that gives the smallest allowable resisting moment in bending. Starting with an initial guess of stress block depth (a) of 0.1*d, iteratively compute the area of steel and stress block depth until the required number of rebar stops changing. Finally, check against minimum area of steel.
- In main, use the functions you have written to find candidate footing dimensions and reinforcement, including the number of rebar lengths required. For this milestone, use a dead load of 120 kips and live load of 100 kips for a 14 in square column. Report the dimensions that require the minimum length of rebar. Print the footing width, thickness, area of steel, and number of rebars for reinforcement (one way). 

### Wind resisting system

Write a Python program that calculates the wind shear load and checks for failure of two interior columns.

Specifically, you should:

- Create a file `wind_resist.py` with a `main` function that runs your program.
- Write the function `wind_pressure`, which takes a height (ft) as input and uses the wind zones to find the wind pressure at that height. It returns the wind pressure (psf) and distance to the next zone up (ft).
- Write the function `calculate_wind_shear`, which takes parameters number of storys `n`, height of one story, and column spacing. This function calculates the shear force due to wind on each half-story. It returns a list of shear forces and a list of heights where the forces are applied, each length 2`n`. For example: 4 story building with 13 ft floor height and 20 ft column spacing, where the wind pressure is 20 psf up to 30 ft and 25 psf above 30 ft high:
  - First floor bottom:  0 (special case assumes reaction at base of lowest story does not load frame)
  - First floor top:     13/2 ft x 20 ft x 20 psf applied at 13 ft
  - Second floor bottom: 13/2 ft x 20 ft x 20 psf applied at 13 ft
  - Second floor top:    13/2 ft x 20 ft x 20 psf applied at 26 ft
  - Third floor bottom:  4 ft x 20 ft x 20 psf + 2.5 ft x 20 ft x 25 psf at 26 ft (wind pressure changes zones)
  - Third floor top:     13/2 ft x 20 ft x 25 psf applied at 39 ft
  - Fourth floor bottom: 13/2 ft x 20 ft x 25 psf applied at 39 ft
  - Fourth floor top:    13/2 ft x 20 ft x 25 psf applied at 52 ft
- In main, use the functions you have written to find the overturn moment, due to wind, as well as its tension/compression couple. Assume only the outermost columns resist the overturning moment (While real buildings share this among more columns, we conservatively assign it all to the two outermost.)
- Use the gravity load and tension in the windward column to check for uplift.
- Use the gravity load and compression in the leeward column to check for exceeding the allowable soil bearing at the footing.
- For testing, use 5 storys, 13 ft story height, 4 ft footing height, 20 ft column spacing, building width 100 ft. for checking columns, assume one column carries a dead load 120 kips and live load 100 kips. What happens when you change the column spacing?
- Your program should print the wind shear force at each story height, total overning moment, tension/compression couple, and results of the uplift and allowable soil pressure tests.

### Common

All of the programs must meet the following specifications:

- Code to run the program is in the `main` function.
- In addition to the required function(s), the program should abstract out at least one helper function.
- The program may not use outside packages (for this milestone).
- The program should not generate any output when imported. 

## Provided

We provide `common.py`, which contains some sample values for assumed loading and concrete with reinforcement.

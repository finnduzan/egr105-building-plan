# Building Design: D Milestone

## Domain Knowledge

### Cut and fill

- What is *cut and fill*?
  - How is elevation data stored?
  - Write the equation for a volume unit
  - How is the cost of earth work computed?
  - How is soil compaction accounted for?
  - Make a sketch of an elevation grid and its corresponding volume grid.
  
### Structural engineering

- Describe Load and Resistance Factor Design (LRFD).
  - What are service and factored loads?
  - What is a *strength reduction factor*, and what are the specific values in the building code for axial compression, shear, and bending?
  - How are loads calculated with *tributary area*?
  - Make a sketch of the tributary areas for axial column load (top-down) and wind load (lateral).
- What is reinforced concrete?
  - Define equations for area of concrete, steel, gross area, and *reinforcement ratio*.
  - Write the equation for axial compressive strength of a reinforced concrete member
- Define units *psf*, *psi*, and *kip*.
- What is a *footing* in construction?
  - In construction, footing is the enlarged base area where loads are transfered into the soil beneath it. Because soil is extremely weak, the footing must be spread at a specific area in order to ensure that the columns or walls are being supported properly and safely. Without footing, buildings would easily collapse as the load wouldn't be supported, leading to excessive stress and structural failure.
  - What is *allowable soil bearing*?
    - allowable soil bearing is the maximum pressure that a specific amount of soil can handle without undergoing excessive stress or shear failure. This pressure is directly related to finding the required area for footing: required footing area = applied column load / allowable soil bearing (or pressure). 
  - Describe and sketch each of the failure modes:
	- One-way shear
      - The footing in a one-way shear behaves as a wide area that is cantilevered and extends from the column face. this failure occurs as a diagonal crack across the width of the footing. This is typically found at a critical section that is a lenght, d, from the column face.
	- Two-way shear 
      - A two-way shear, otherwise known as a punching shear, occurs when a column threatens to puncture or punch through a footing area along a pyramid shaped surface around the column. The critical perimeter for this type of failure is found a distance of d/2 from each side of the column.
	- Bending (flexure)
      - This type of failure occurs when the upward-acting soil pressure begins to cause the footing area to bend or flex on the bottom face. The critical section for this type of failure is found at the face of the column. 
  - Which failure modes govern the footing width, footing thickness, and area of steel in reinforcement?
    - Two-way shear governs the footing thickness as its capacity depends on the footing depth around a specific and small critical perimeter. One-way shear also governs footing thickness as the diagonal cracks along the width of a footing need to be taken into consideration for it. Soil bearing capacity is what influences the footing width as there needs to be a specific or minimum amount in order to support the pressure caused by the soil. Bending governs the area of steel reinforcement as it is required in order to minimize how much the footing area flexes.
- What is a Main Wind Force Resisting System (MWFRS)?
  - Write the equation for how wind pressure varies with height.
  - Define *overturning moment*, *force couple*, *tension*, *compression*.
  - Make a sketch of a building subject to wind shear that produces an overturning moment. Sketch the forces on the outer columns assuming they are the only ones resisting the overturning moment.
  - Describe each of these failure modes:
    - Uplift (windward column), including the factored load
	- Allowable soil bearing (leeward column), including the factored load

## Algorithms

For each role, read the C Milestone specifications, and write an English algorithm for your main function. Write separate algorithms for each required function, as well as any helper functions you find useful.

 - Footing Algorithm
    - Main function
      - set the following values to each one: 120 kips to dead load, 100 kips to live load, and 14 inches to column width.
      - calculate the service load by adding the dead load and live load together
      - calculate the factored load by adding (1.2 times dead load) + (1.6 times live load)
      - calculate the required footing width using the service load and the allowable soil bearing pressure, then round to the nearest 3 inch increment.
      - call the functions that calculate the design thickness and steel areas
      - input the given column width and the calculated factored load and footing width into the functions.
      - for each calculated thickness found, calculate the total number of rebar needed and the total length of rebar needed.
      - compare all of those calculations and select the one that required the least amount of rebar length. 
      - report the footing thickness, number of rebar, lenght of rebar, and footing width.
    - Design_Thickness_Area_Steel Algorithm
      - create two empty lists: one for the proper footing thicknesses, and one for the corresponding steal areas.
      - for each thickness from 12 to 18 inches, in 1 inch increments, do the following steps:
        - Calculate effective depth using thickness.
        - Check how the footing would work against two way shear using factored load, footing width, effective depth, and column width.
          - if this check fails, then move on to the next thickness
          - if the check passes, then continue to calculate the soil pressure under the footing
        - move on to the design area steel calculations, using thickness, effective depth, soil pressure, footing width, and column width.
        - add the passing thickness to the thickness list, and the calculated steel area into the steal area list.
      - report those two lists
    - design area steel algorithm
      - calculate the bending moment at the face of the column using the soil pressure acting on the overhanging portion of the footing.
      - find the stress block depth by multipling the calculated effective depth by 0.1
      - repeat the following procedure until the required number of rebar stops changing:
        - using the stress block depth, calculate the required area of steel from the the bending moment.
        - using that steel area, recalculate the stress block depth. 
        - determine the number of rebar that this steel area requires.
      - calculate the minimum area of steel that this footing size requires.
      compare the calculated steel area and the mininmum steel area and choose the one that is the largest value.
      



## Resources

- Cut and fill 
  - Procedure: <https://www.ce.memphis.edu/1112/notes/project_3/ponds/cut-and-fill_1.pdf>
  - Worked example: <https://www.ce.memphis.edu/1112/homework/Spring_2026/assignment_13_part2.html>
- Design of a reinforced column: <https://jonochshorn.com/structuralelements/Ochshorn-Structural-Elements-3.3.pdf> (Chapter 5, Section on columns)
- Footing
  - Worked examples: <https://steelcalculator.app/reference/concrete-footing-design/>
  - Illustrations of failure modes: <https://docs.bentley.com/LiveContent/web/RAM%20Structural%20System%20Help-v4/en/GUID-9008D48D-DBB2-4564-AB7E-F867D9C681CF.html>
  - Failure modes: <https://skyciv.com/quick-calculators/pad-footing-calculator/#about>
  - Flexural design of footing: <https://jonochshorn.com/structuralelements/book/5.07-beams.html>
- Wind force design
  - Shear wall intro: <https://mcvicker.com/vwall/page001.htm>
  - Calculating wind shear loads: <https://www.bgstructuralengineering.com/BGSMA/BGTribArea/BGSMA_TA_03.htm>
  - Wind pressure formula: <https://www.littlepeng.com/single-post/wind-load-calculation-as-per-asce-7-16>
  


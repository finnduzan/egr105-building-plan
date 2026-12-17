import math 
from common import fcp, fy 

#convert strengths from psi to ksi because loads are in kips
concrete_strength = fcp/1000
steel_strength = fy/1000

#set reduction factors for tied columns
phi = 0.65
alpha = 0.80
resistance_factor = phi * alpha 

def acceptable_reinforcement_ratios(design_load, start_ratio, stop_ratio, increment):
    #create a list to store the acceptable ratios 
    acceptable_ratios = []

    step = 0
    ratio = start_ratio 

    #check each ratio, inclduing the stopping ratio 
    while ratio <= stop_ratio + 1e-12:
    #calculate the gross column area needed 
        required_area = design_load / (resistance_factor*(.85*concrete_strength*(1-ratio)+steel_strength*ratio))
    #calculate the steel area and  net conrete area 
        steel_area = ratio * required_area
        concrete_area = required_area - steel_area

    #calculate nominal strength
        nominal_strength = ( .85 * concrete_strength * concrete_area + steel_strength * steel_area)

    #apply both reduction factors 
        factored_capacity = resistance_factor * nominal_strength
  #save the ratio if it passes.
        if factored_capacity >= design_load or math.isclose(
            factored_capacity, design_load, rel_tol=1e-9
        ):
            acceptable_ratios.append(ratio)

        #move to the next ratio whether it passes or fails.
        step += 1
        ratio = start_ratio + step * increment

    return acceptable_ratios

def design_column(design_load, reinforcement_ratios):
    #create a list to store the column designs 
    column_designs = []

    for ratio in reinforcement_ratios:
        #calculate the required gross column area
        required_area = design_load / (resistance_factor * (0.85 * concrete_strength * (1-ratio)+ steel_strength * ratio))
        #find the width of a spare column 
        required_width = math.sqrt(required_area)

        #round the width up to the nearest two inch increment 

        column_width = math.ceil(required_width/2)*2 

        #keep checking until the column can support the load 
        while True:
            actual_area = column_width**2
            steel_area = ratio * actual_area
            actual_ratio = steel_area / actual_area
            concrete_area = actual_area - steel_area

            #calculate strength using rounded dimensions 
            nominal_strength = ( .85 * concrete_strength * concrete_area + steel_strength * steel_area)
            factored_capacity = resistance_factor * nominal_strength
            #stop increasing the width when the column passes 
            if factored_capacity >= design_load:
                break

            #increase the width if column fails 
            column_width += 2
        #save the width and actual ratio as tuple
        column_designs.append ((column_width, actual_ratio))
    return column_designs

def main ():
    #assigning loads in kips
    dead_load = 120
    live_load = 100
    #percentages
    start_ratio = .01
    stop_ratio = .04
    increment = .005

#calculate the factored design load 
    design_load = 1.2 * dead_load + 1.6 * live_load
    #find the acceptable reinforcement ratios 
    ratios = acceptable_reinforcement_ratios(design_load, start_ratio, stop_ratio, increment)
    #finbd column dimensions for those ratios 
    column_designs = design_column(design_load, ratios)

    print(f"factored design load:{design_load:.2f}kips")
    for ratio in ratios:
        print(f"{ratio:.1%}")
    print("\nColumn dimensions and actual reinforcement ratios:")
    for width, actual_ratio in column_designs:
             print(f"{width} in x {width} in: {actual_ratio:.1%}")


# Run the program.
if __name__ == "__main__":
    main()

    
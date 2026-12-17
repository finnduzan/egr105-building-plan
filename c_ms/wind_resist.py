from common import q_allow, wind_zones #import data we need

def wind_pressure(height): #determine which wind zone its in
    for top in sorted(wind_zones):
        if height < top: #see if it is below the windzone
            pressure = wind_zones[top]
            distance = top - height
            return pressure, distance
    return wind_zones[max(wind_zones)], float("inf") #if it is at the tallest windzone

def wind_force(bottom, top, column_spacing): #determine the force from the wind.
    force = 0
    height = bottom
    while height < top: #untill the height is equal to the top
        pressure, distance = wind_pressure(height) #call wind pressure function to determine the pressure. 
        section = distance
        if section > top - height: #break into sections. 
            section = top - height
        force = force + pressure * section * column_spacing #force forumla
        height = height + section

    return force

def calculate_wind_shear(n, story_height, column_spacing): #get a list of forces at particular heights. 
    forces = []
    heights = []

    for story in range(n): #iterates through each story
        bottom = story * story_height
        middle = bottom + story_height / 2
        top = bottom + story_height
        if story == 0:
            bottom_force = 0 #bottem of first story has no force
        else:
            bottom_force = wind_force(bottom, middle, column_spacing) #find wind force at the bottem of the zones then append
        forces.append(bottom_force)
        heights.append(bottom)
        top_force = wind_force(middle, top, column_spacing) #find wind force at the top of the zones then append
        forces.append(top_force)
        heights.append(top)

    return forces, heights


def main():
    stories = 5 #our specifications
    story_height = 13
    footing_height = 4
    column_spacing = 20
    building_width = 100
    dead_load = 120 * 1000
    live_load = 100 * 1000
    footing_width = 7 #calculated number
    footing_area = footing_width * footing_width

    forces, heights = calculate_wind_shear(stories, story_height, column_spacing) #get the list of forces and heights
    print("Wind shear at each story height:")
    for story in range(1, stories + 1): #iterate through each floor
        floor_height = story * story_height #find each floor height
        floor_force = 0
        for i in range(len(forces)):
            if heights[i] == floor_height: 
                floor_force = floor_force + forces[i] #Adds together the forces acting on each floor. 
        print("Height:", floor_height, "ft - Force:", floor_force, "lb")

    moment = 0
    for i in range(len(forces)):
        distance = heights[i] + footing_height
        moment = moment + forces[i] * distance #Calculate the moment by going through the heights

    couple = moment / building_width
    windward_load = 0.9 * dead_load - couple #using previously found information
    leeward_load = dead_load + 0.6 * couple #previoulsy found information
    wind_soil_pressure = leeward_load / footing_area
    gravity_soil_pressure = (dead_load + live_load) / footing_area


    #Printing all of the results. 
    print("Selected column spacing:", column_spacing, "ft")
    print("Footing width:", footing_width, "ft")
    print("Overturning moment:", moment / 1000, "kip-ft")
    print("Tension/compression couple:", couple / 1000, "kips")
    print("Windward column load:", windward_load / 1000, "kips")
    if windward_load < 0: #Check if the test fails or passes.
        print("Uplift test fails")
    else:
        print("Uplift test passes")

    print("Leeward wind load:", leeward_load / 1000, "kips")
    print("Footing area:", footing_area, "sq ft")
    print("Soil pressure:", round(wind_soil_pressure, 2), "psf")
    print("Gravity soil pressure:", round(gravity_soil_pressure, 2), "psf")
    print("Allowable soil pressure:", q_allow, "psf")
    if wind_soil_pressure > q_allow: #Check if the soil passes or not
        print("soil bearing test fails")
    else:
        print(" soil bearing test passes")
    if gravity_soil_pressure > q_allow: #check if gravity is enough to make it fail
        print("Gravity soil bearing test fails")
    else:
        print("Gravity soil bearing test passes")


if __name__ == "__main__":
    main()

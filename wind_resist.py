import numpy as np
from common import (q_allow, dead_load_floor, dead_load_roof, live_load_floor, live_load_roof)

def wind_pressure(height, wind_speed):
    """
    Calculate Exposure C wind pressure using ASCE 7-22.

    Parameters: height, wind_speed
    Returns: wind velocity pressure in psf
    
    """
    height = np.maximum(np.asarray(height, dtype=float), 15)
    kz = 2.01 * (height / 900) ** (2 / 9.5)
    #Create an array of heights with the minimum one being 15, then find kz
    return 0.00256 * kz * 1.0 * 0.85 * 1.0 * wind_speed ** 2

def calculate_wind_shear(n, story_height, column_spacing, wind_speed):
    """
    Calculate half story wind forces and their heights
    Parameters: number of stories, story height, column spacing, and wind speed
    Returns: Two arrays of length 2*n: forces and heights. 
    """

    bottom = np.arange(n) * story_height
    top = bottom + story_height
    middle = bottom + story_height / 2
    #find the heights of the bottom top and middle of the stories, creates an array. 

    pressure = wind_pressure(middle, wind_speed)
    half_force = pressure * (story_height / 2) * column_spacing
    forces = np.repeat(half_force, 2)
    #Call wind pressure function then calculates the force on each half of the story. Then doubles for the other half. 

    forces[0] = 0
    heights = np.zeros(2*n)
    heights[0::2] = bottom
    heights [1::2] = top
    #Makes the first force zero then zippers in the heights of the forces. 

    return forces, heights 

def check_wind(n, story_height, footing_height, column_spacing, building_width, dead_load, live_load, footing_width, wind_speed):
    """
    Checks overturning, column uplift, and footing soil pressure. 
    Parameters: number of stories, story height, footing heihgt, column spacing, building width, dead load, live load, footing width, and wind speed. 
    Returns a dictionary of calculated results and whether it passes or fails. 
    """

    forces, heights = calculate_wind_shear(n, story_height, column_spacing, wind_speed)
    moment = np.sum(forces * (heights + footing_height))
    couple = moment / building_width
    #Calculates the forces and heights by calling function, then finds the moment and couple. 

    floor_forces = forces[1::2].copy()
    floor_forces[:-1] += forces[2::2]
    floor_heights = np.arange(1, n +1) * story_height
    #Finds the forces on the floor and adds them with the other force on the floor to get the total force of the floor. Then find floor heights. 

    windward_load = 0.9 * dead_load - couple
    gravity_load = dead_load + live_load
    wind_load = dead_load + 0.6 * couple
    combined_load = dead_load + 0.75 * live_load + 0.45 * couple
    leeward_load = max(gravity_load, wind_load, combined_load)
    soil_pressure = leeward_load / footing_width ** 2
    uplift_pass = windward_load >= 0
    bearing_pass = soil_pressure <= q_allow
    #Calculate all other criteria, and also checking if uplift and bearing passes. 

    return { "half_story_forces": forces,
        "half_story_heights": heights,
        "floor_heights": floor_heights,
        "floor_forces": floor_forces,
        "moment": moment,
        "couple": couple,
        "windward_load": windward_load,
        "soil_pressure": soil_pressure,
        "uplift_pass": uplift_pass,
        "bearing_pass": bearing_pass,
        "passes": uplift_pass and bearing_pass,}

def main():
    """Run the BMS comparison at 18.10, and 20 ft column spacings."""
    stories = 5
    story_height = 13
    footing_height = 4
    building_width = 100
    wind_speed = 105 #From ASCE 7/22

    footing_width = 10 

    for spacing in [18, 10, 20]:
        area = spacing ** 2
        dead_load = (stories * dead_load_floor + dead_load_roof) * area
        live_load = (stories * live_load_floor + live_load_roof) * area
        result = check_wind(stories, story_height, footing_height, spacing, building_width,
            dead_load, live_load, footing_width, wind_speed)
    #Check for each column spacing

        print(f"\nColumn spacing: {spacing} ft")
        print("Half-story heights (ft):", result["half_story_heights"])
        print("Half-story wind forces (lb):", np.round(result["half_story_forces"], 2))
        print("Floor heights (ft):", result["floor_heights"])
        print("Applied wind forces (lb):", np.round(result["floor_forces"], 2))
        print(f"Overturning moment: {result['moment'] / 1000:.2f} kip-ft")
        print(f"Tension/compression couple: {result['couple'] / 1000:.2f} kips")
        print(f"Windward column load: {result['windward_load'] / 1000:.2f} kips")
        print(f"Governing soil pressure: {result['soil_pressure']:.2f} psf")
        print(f"Allowable soil pressure: {q_allow} psf")
        print("Uplift:", "PASS" if result["uplift_pass"] else "FAIL")
        print("Soil bearing:", "PASS" if result["bearing_pass"] else "FAIL")
    #print results. 



if __name__ == "__main__":
    main()
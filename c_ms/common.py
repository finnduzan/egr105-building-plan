# assumed loading for building
dead_load_floor = 100 # psf
dead_load_roof = 50 # psf
live_load_floor = 100 # psf
live_load_roof = 20 # psf

# reinforced concrete values
rebar_area = 0.6 # in2 (#7)
rebar_dia = 0.875 # in (#7)
fcp = 4000 # psi, strength of concrete
fy = 60000 # psi, yield stress of reinforcement
rebar_cost_per_foot = 1.50 # $/ft
concr_cost_per_yd3 = 150.00 # $/yd^3

q_allow = 4500 # psf allowable soil bearing
cover = 3 # in, used in effective depth calc

# Wind pressure by height
# key is max height (ft), value is wind pressure (psf)
wind_zones = {15: 20, 30: 23, 45: 25, 60: 27, 75: 28}

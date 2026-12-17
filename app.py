"""Building Design (A Milestone): Streamlit web app

Run with:  streamlit run app.py

This file only builds the web page. All engineering calculations come from
the role modules (cut_fill, column_design, footing_design, wind_resist) and
the footing helper in main.py, so the web page and main.py give the same answers.
"""
import contextlib
import io
import math
import os
import tempfile

import matplotlib
matplotlib.use("Agg")  # draw plots in memory, no pop-up windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

import column_design
import cut_fill
import main
import wind_resist
from common import cover, q_allow

# the sample workbook that ships with the project
SAMPLE_WORKBOOK = "cut_fill_data.xls"
# the B Milestone workbook format: two sheets, each holding a 20 x 20 grid
REQUIRED_SHEETS = ["Original elevations", "Proposed Elevations"]
GRID_SHAPE = (20, 20)


# * Save Workbook Algorithm (helper)
def save_workbook(file_bytes, suffix):
    """Write the uploaded workbook to a temporary file and return its path.

    cut_fill.read_elevations opens the workbook by name once per sheet, so
    the uploaded bytes are saved to a real file it can open twice.
    """
    #    * make a temporary file with the same extension (.xls or .xlsx)
    temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    #    * write the workbook into it and close it so pandas can open it (needed on Windows)
    temp.write(file_bytes)
    temp.close()
    #    * report the file path
    return temp.name


# * Check Workbook Algorithm
def check_workbook(path):
    """Make sure the workbook matches the B Milestone format.

    Returns:
        str: an error message, or None if the workbook is fine
    """
    #    * for each required sheet, try to read the elevation grid with the cut and fill reader
    for sheet in REQUIRED_SHEETS:
        try:
            grid = cut_fill.read_elevations(path, sheet)
        #    * if the sheet is missing or has text where numbers should be, report the problem
        except ValueError as error:
            return f"Could not read sheet '{sheet}': {error}"
        except Exception as error:  # unreadable or wrong file type
            return f"Could not open the workbook: {error}"
        #    * if the grid is not 20 x 20, report the problem
        if grid.shape != GRID_SHAPE:
            return (f"Sheet '{sheet}' should have a 20 x 20 elevation grid in "
                    f"cells B9:U28, but it has {grid.shape[0]} x {grid.shape[1]}.")
        #    * if any cell in the grid is empty, report the problem
        if np.isnan(grid).any():
            return f"Sheet '{sheet}' has empty cells inside the elevation grid (B9:U28)."
    #    * no problems found
    return None


# * Check Building Inputs Algorithm
def check_building_inputs(footprint_area, num_stories, story_height):
    """Return a list of error messages for bad building inputs (empty if all good)."""
    errors = []
    #    * the footprint area must be positive
    if footprint_area <= 0:
        errors.append("Footprint area must be greater than 0 ft².")
    #    * the building must have at least one whole story
    if num_stories < 1 or num_stories != int(num_stories):
        errors.append("Number of stories must be a whole number of at least 1.")
    #    * the story height must be positive
    if story_height <= 0:
        errors.append("Story height must be greater than 0 ft.")
    return errors


# * Run Cut Fill Algorithm (cached so it only reruns when the workbook changes)
@st.cache_data(show_spinner="Running cut and fill...")
def run_cut_fill(file_bytes, suffix):
    """Run the cut and fill design on the workbook bytes.

    Returns:
        dict: shift (ft), grid (ft), volumes (yd^3), cut (yd^3), fill (yd^3), cost ($)
    """
    #    * save the workbook to a temporary file
    path = save_workbook(file_bytes, suffix)
    try:
        #    * run the cut and fill design, hiding the pass-by-pass printout
        with contextlib.redirect_stdout(io.StringIO()):
            shift, grid, volumes, cut, fill, cost = cut_fill.design_cut_fill(path)
    finally:
        #    * delete the temporary file
        os.remove(path)
    #    * report the results in a dictionary
    return {"shift": shift, "grid": grid, "volumes": volumes,
            "cut": float(cut), "fill": float(fill), "cost": float(cost)}


# * Search Structure Algorithm
def search_structure(footprint_area, num_stories, story_height):
    """Find the widest column spacing where column, footing, and wind all pass.

    Uses the same search as main.py: start with the largest spacing, and if
    the footing or wind check fails, try the next smaller spacing.

    Returns:
        design (dict or None): column, footing, and wind results that pass, or None
        attempts (list): one row per spacing tried, for the attempts table
    """
    #    * find the building width from the square footprint
    building_width = math.sqrt(footprint_area)
    #    * start with the 40 ft maximum spacing and an empty list of attempts
    max_spacing = 40.0
    attempts = []
    #    * repeat until a design passes or column design runs out of spacings
    while True:
        #       * get the largest feasible column spacing under the current limit
        column = column_design.propose_column_design(
            num_stories, footprint_area, max_spacing_ft=max_spacing)
        #       * if there is none, the search failed
        if column is None:
            return None, attempts
        #       * design the footing for this column
        footing = main.run_footing_design(column.width_in, column.dead_load_kips,
                                          column.live_load_kips)
        #       * if a footing exists, check wind (wind_resist works in lb and ft)
        wind = None
        if footing is not None:
            wind = wind_resist.check_wind(
                num_stories, story_height, main.FOOTING_DEPTH, column.spacing_ft,
                building_width, column.dead_load_kips * 1000,
                column.live_load_kips * 1000, footing["width_in"] / 12,
                main.WIND_SPEED)
        #       * record this attempt for the table
        attempts.append({
            "Spacing (ft)": round(column.spacing_ft, 2),
            "Bays per side": column.bays_per_side,
            "Column width (in)": column.width_in,
            "Footing": "PASS" if footing is not None else "FAIL (no thickness passes shear)",
            "Uplift": "-" if wind is None else ("PASS" if wind["uplift_pass"] else "FAIL"),
            "Soil bearing": "-" if wind is None else ("PASS" if wind["bearing_pass"] else "FAIL"),
        })
        #       * if everything passed, report the design
        if wind is not None and wind["passes"]:
            return {"column": column, "footing": footing, "wind": wind,
                    "building_width": building_width}, attempts
        #       * otherwise lower the limit just below this spacing and try again
        max_spacing = column.spacing_ft - 0.01


# * Pass Fail Label Algorithm (helper)
def pass_fail(passed):
    """Return a PASS/FAIL label with a colored icon."""
    return "✅ PASS" if passed else "❌ FAIL"


# ---------------------------------------------------------------------------
# Web page
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Building Design", page_icon="🏢", layout="wide")
st.title("🏢 Integrated Building Design")
st.caption("Cut and fill · Column design · Footing design · Wind resistance  |  "
           f"Design wind speed {main.WIND_SPEED} mph, footing reference depth "
           f"{main.FOOTING_DEPTH} ft, allowable soil bearing {q_allow} psf")

# * Inputs (sidebar form so the design only runs when the user clicks the button)
with st.sidebar.form("inputs"):
    st.header("Inputs")
    #    * choose the elevation workbook: the sample or an uploaded one
    source = st.radio("Elevation workbook",
                      ["Use sample workbook (cut_fill_data.xls)", "Upload my own"])
    uploaded = st.file_uploader("Upload workbook (.xls or .xlsx)", type=["xls", "xlsx"])
    #    * building inputs (min values left loose so bad inputs get a clear message)
    footprint_area = st.number_input("Building footprint area (ft²) — area of one floor",
                                     value=10000.0, step=100.0)
    num_stories = st.number_input("Number of stories", value=5, step=1)
    story_height = st.number_input("Story height (ft)", value=13.0, step=0.5)
    submitted = st.form_submit_button("Run design", type="primary")

# * remember that the user has clicked Run so results stay up between reruns
if submitted:
    st.session_state["ran"] = True
if not st.session_state.get("ran"):
    st.info("Set the inputs in the sidebar and click **Run design**.")
    st.stop()

# * Get the workbook bytes
if source.startswith("Upload"):
    #    * an upload was chosen but no file given
    if uploaded is None:
        st.error("Please upload an elevation workbook, or choose the sample workbook.")
        st.stop()
    file_bytes = uploaded.getvalue()
    suffix = os.path.splitext(uploaded.name)[1].lower()
    workbook_name = uploaded.name
else:
    with open(SAMPLE_WORKBOOK, "rb") as file:
        file_bytes = file.read()
    suffix = ".xls"
    workbook_name = SAMPLE_WORKBOOK

# * Validate inputs before running anything
errors = check_building_inputs(footprint_area, num_stories, story_height)
path = save_workbook(file_bytes, suffix)
workbook_error = check_workbook(path)
os.remove(path)
if workbook_error:
    errors.append(workbook_error)
if errors:
    st.error("**Invalid input — fix the following and run again:**\n\n- " + "\n- ".join(errors))
    st.stop()
num_stories = int(num_stories)

# * Run the integrated design
earthwork = run_cut_fill(file_bytes, suffix)
design, attempts = search_structure(footprint_area, num_stories, story_height)

# * Overall result banner
if design is None:
    st.error("**No feasible design found.** No column spacing between 10 ft and 40 ft "
             "passes the column, footing, and wind checks for these inputs. "
             "See the Summary tab for every spacing that was tried.")
else:
    st.success(f"**Integrated design PASSES all required checks** at "
               f"{design['column'].spacing_ft:.2f} ft column spacing.")

tab_summary, tab_cut, tab_column, tab_footing, tab_wind = st.tabs(
    ["📋 Summary", "⛏️ Cut & Fill", "🏛️ Column", "🧱 Footing", "🌬️ Wind"])

# * Summary tab: inputs, every check, and every spacing tried
with tab_summary:
    st.subheader("Inputs")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Workbook", workbook_name)
    col2.metric("Footprint area", f"{footprint_area:,.0f} ft²")
    col3.metric("Stories", num_stories)
    col4.metric("Story height", f"{story_height:g} ft")
    st.write(f"Building width (square footprint): **{math.sqrt(footprint_area):.2f} ft** · "
             f"Total height: **{num_stories * story_height:g} ft**")

    if design is not None:
        column, footing, wind = design["column"], design["footing"], design["wind"]
        st.subheader("Required checks")
        checks = pd.DataFrame([
            ["Column axial capacity", f"φPn = {column.capacity_kips:.1f} kips ≥ "
             f"Pu = {column.ultimate_load_kips:.1f} kips",
             pass_fail(column.capacity_kips >= column.ultimate_load_kips)],
            ["Footing shear (one- and two-way)",
             f"{footing['thickness_in']} in thickness passes", pass_fail(True)],
            ["Wind uplift (windward column stays in compression)",
             f"0.9D − T = {wind['windward_load'] / 1000:.2f} kips ≥ 0",
             pass_fail(wind["uplift_pass"])],
            ["Soil bearing (leeward footing)",
             f"{wind['soil_pressure']:.0f} psf ≤ {q_allow} psf",
             pass_fail(wind["bearing_pass"])],
        ], columns=["Check", "Value", "Result"])
        st.table(checks)

    st.subheader("Column spacings tried")
    if attempts:
        st.dataframe(pd.DataFrame(attempts), hide_index=True)
    else:
        st.warning("Column design found no spacing to try. A square footprint needs "
                   "sides of at least 20 ft (two 10 ft bays), and the column must carry "
                   "its factored load at some width.")

# * Cut and fill tab: contour plot, selected elevations, volumes, cost
with tab_cut:
    st.subheader("Earthwork summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Grade shift", f"{earthwork['shift']:+.2f} ft")
    col2.metric("Total cut", f"{earthwork['cut']:,.2f} yd³")
    col3.metric("Total fill", f"{abs(earthwork['fill']):,.2f} yd³")
    col4.metric("Total earthwork cost", f"${earthwork['cost']:,.2f}")
    st.caption("Fill volumes include the 15% compaction adjustment. Cost uses $5/yd³ "
               "on-site, $15/yd³ haul-off, and $25/yd³ import.")

    st.subheader("Cut/fill contour plot")
    cut_fill.plot_volumes(earthwork["volumes"], 10)
    st.pyplot(plt.gcf())
    plt.close("all")

    st.subheader("Selected proposed elevations (ft)")
    grid = pd.DataFrame(earthwork["grid"])
    grid.index = [f"{row * 10} ft" for row in range(len(grid))]
    grid.columns = [f"{col * 10} ft" for col in range(grid.shape[1])]
    st.dataframe(grid.round(2))

# * the structure tabs only have results if a design passed
if design is None:
    for tab in (tab_column, tab_footing, tab_wind):
        with tab:
            st.error("No feasible design was found, so there are no results to show here.")
    st.stop()

column, footing, wind = design["column"], design["footing"], design["wind"]
num_columns = (column.bays_per_side + 1) ** 2

# * Column tab
with tab_column:
    st.subheader("Selected column design")
    col1, col2, col3 = st.columns(3)
    col1.metric("Column spacing", f"{column.spacing_ft:.2f} ft")
    col2.metric("Column width", f'{column.width_in} in × {column.width_in} in')
    col3.metric("Reinforcement ratio", f"{column.reinforcement_ratio:.2%}")
    st.table(pd.DataFrame([
        ["Bays per side", f"{column.bays_per_side}"],
        ["Columns in the grid", f"{num_columns}"],
        ["Longitudinal steel", f"4 #7 bars = {column.steel_area_in2:.2f} in²"],
        ["Dead load per column", f"{column.dead_load_kips:.2f} kips"],
        ["Live load per column", f"{column.live_load_kips:.2f} kips"],
        ["Factored load Pu = 1.2D + 1.6L", f"{column.ultimate_load_kips:.2f} kips"],
        ["Design capacity φPn", f"{column.capacity_kips:.2f} kips"],
        ["Axial check", pass_fail(column.capacity_kips >= column.ultimate_load_kips)],
    ], columns=["Item", "Value"]))

# * Footing tab
with tab_footing:
    st.subheader("Selected footing design (one interior column)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Footing size", f"{footing['width_in']} in × {footing['width_in']} in",
                f"{footing['width_in'] / 12:.2f} ft square", delta_color="off")
    col2.metric("Thickness", f"{footing['thickness_in']} in")
    col3.metric("Footing cost (per footing)", f"${footing['cost']:,.2f}")
    st.table(pd.DataFrame([
        ["Steel area per direction", f"{footing['steel_area_in2']:.2f} in²"],
        ["#7 bars per direction", f"{footing['bars_per_direction']}"],
        ["Bar length", f"{footing['width_in'] - 2 * cover} in"],
        ["Total footing cost (all columns, if every footing matches)",
         f"${footing['cost'] * num_columns:,.2f}  ({num_columns} footings)"],
    ], columns=["Item", "Value"]))
    st.caption("Footing cost includes concrete ($150/yd³) and rebar in both "
               "directions ($1.50/ft).")

# * Wind tab
with tab_wind:
    st.subheader("Wind-check results")
    col1, col2 = st.columns(2)
    col1.metric("Overturning moment (about footing level)",
                f"{wind['moment'] / 1000:,.2f} kip-ft")
    col2.metric("Tension/compression couple", f"{wind['couple'] / 1000:,.2f} kips")
    col1, col2 = st.columns(2)
    col1.metric("Uplift: windward column load (0.9D − T)",
                f"{wind['windward_load'] / 1000:,.2f} kips",
                pass_fail(wind["uplift_pass"]),
                delta_color="normal" if wind["uplift_pass"] else "inverse")
    col2.metric("Soil bearing: leeward footing pressure",
                f"{wind['soil_pressure']:,.0f} psf",
                f"{pass_fail(wind['bearing_pass'])} (limit {q_allow} psf)",
                delta_color="off")
    st.caption(f"Lever arm = building width = {design['building_width']:.2f} ft. "
               f"Tributary width for wind = column spacing = {column.spacing_ft:.2f} ft.")

    st.subheader("Wind force at each floor")
    st.dataframe(pd.DataFrame({
        "Floor height (ft)": wind["floor_heights"],
        "Wind force (lb)": np.round(wind["floor_forces"], 1),
    }), hide_index=True)
    with st.expander("Half-story forces and application heights"):
        st.dataframe(pd.DataFrame({
            "Application height (ft)": wind["half_story_heights"],
            "Force (lb)": np.round(wind["half_story_forces"], 1),
        }), hide_index=True)

# Building Plan: Site & Structural Design Tool

**Python program and Streamlit web app that grades a building site and sizes the columns, footings and wind system for a multistory building in Durham, NC.**
Duke University · EGR 105 team project · Fall 2026

📄 **Project write-up:** [finnduzan.github.io/building-plan](https://finnduzan.github.io/building-plan/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white) ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C)

### Result for the default building (10,000 ft², 5 stories, 13 ft per story)

| | Result |
|---|---|
| Lowest-cost site grading | **$9,214.81** (892.84 yd³ cut, 864.20 yd³ fill) |
| Column spacing | **16.67 ft** (6 bays), 14 in square columns |
| Footing | **99 in × 22 in**, 7 bars each way |
| Soil pressure under wind | **4,367 psf** (limit 4,500) |
| Checks | ✅ Axial capacity, one- and two-way shear, bending, uplift, soil bearing |

### My role
**Finn Duzan:** cut-and-fill earthwork module ([`cut_fill.py`](cut_fill.py)) and the Streamlit web app ([`app.py`](app.py)).
Teammates: Advaith Sunkari (column design), Marvin Hernandez (footing design), Leo Brown (wind resistance and integration).

> Originally developed on Duke's GitLab; copied here as a portfolio snapshot without the original commit history.

---

## Description

This project combines site grading, column design, footing design, and wind resistance checks for a multistory building in Durham, North Carolina. The program compares design options using shared building inputs, material properties, and loading assumptions. It reports an elevation plan, structural dimensions, material costs, and the results of uplift and soil-bearing checks. For the A Milestone, a Streamlit web page lets a user choose an elevation workbook, enter the building inputs, and see each role's results.

## Installation

The program requires Python, NumPy, Matplotlib, pandas, and xlrd. The web app also requires Streamlit.


```
python -m pip install pandas xlrd streamlit
```

If you upload a `.xlsx` workbook to the web app, also install `openpyxl`.


## Usage

### Web app (A Milestone)

Open a terminal in the project folder and run:

```
streamlit run app.py
```

The app opens in your browser:

1. In the sidebar, choose **Use sample workbook** (`cut_fill_data.xls`) or **Upload my own**. An uploaded workbook must use the B Milestone format: sheets named `Original elevations` and `Proposed Elevations`, each with a 20 × 20 grid of elevations (ft) in cells B9:U28.
2. Enter the **building footprint area** in ft² (the area of one floor, not the total across all stories), the **number of stories**, and the **story height** in ft.
3. Click **Run design**.
4. A green banner means the integrated design passes all required checks. A red banner means the inputs were invalid or no feasible design was found. Use the tabs to see each role's results.

### Command line (B Milestone)

Open a terminal in the project folder and run:

```
python main.py
```

The combined program does not prompt for input or accept command-line arguments. Its default function call is:

```python
main("cut_fill_data.xls", 10000, 5, 13)
```

The arguments are:

| Argument | Meaning | Default |
|---|---|---:|
| `workbook` | Elevation workbook filename | `cut_fill_data.xls` |
| `footprint_area` | Building footprint area in square feet | 10000 |
| `num_stories` | Number of loaded floors, with one roof added separately | 5 |
| `story_height` | Uniform story height in feet | 13 |

To evaluate another building, change the arguments in the function call at the bottom of `main.py`. The footprint is assumed to be square, so the default building width is 100 ft.

The program prints its calculations and selected design, then displays a contour plot of cut and fill volumes. Close the plot window to finish the run.

## Features

- **Cut and fill:** Reads elevation data from Excel, accounts for 15% fill compaction, and calculates volumes in cubic yards. It compares uniform elevation shifts in 2-inch increments and selects the lowest-cost option evaluated, including handling, removal, and import costs.
- **Column design:** Evaluates square column grids with equal bays and calculates dead, live, and factored loads. It checks axial capacity and selects the largest feasible spacing among its generated candidates.
- **Footing design:** Rounds footing width up to a 3-inch increment and evaluates thicknesses from 12 through 36 inches in 2-inch increments. It checks one-way shear, two-way shear, bending, and minimum reinforcement, then selects the lowest-cost feasible footing.
- **Wind resistance:** Uses a height-dependent Exposure C pressure calculation. Each story is divided into two halves, with pressure evaluated at the full-story midpoint. The program calculates overturning moment, the outer-column force couple, uplift, and soil pressure.
- **Integration:** `main.py` runs cut and fill once, then starts at the widest column spacing, designs the footing, and checks wind. If the footing or a wind check fails, it tries the next smaller spacing, and it stops when everything passes or no spacing is left.
- **Web app:** `app.py` builds a Streamlit page with sidebar inputs and tabs for Summary, Cut & Fill, Column, Footing, and Wind. It shows the contour plot and every required result with units, a pass/fail table for all checks, and every column spacing the search tried. It gives clear messages for invalid inputs, bad workbooks, and when no feasible design is found. It uses the same role functions as `main.py`, so both give the same answers.

### File organization

```
├── README.md
├── app.py                # A Milestone web app
├── main.py               # B Milestone integrated program
├── common.py
├── cut_fill.py
├── column_design.py
├── footing_design.py
├── wind_resist.py
├── cut_fill_data.xls     # sample elevation workbook
├── specs_ams.md, specs_bms.md, specs_cms.md, specs_dms.md
├── c_ms/                 # C Milestone code
└── d_ms/                 # D Milestone background, algorithms, and sketches
```

## Running Tests

We tested each role on its own with the test cases from the B Milestone specs, then tested the integrated program and the web app.

**Standalone role tests** (run each file directly):

| Command | Test inputs | Result | Why we think it's right |
|---|---|---|---|
| `python cut_fill.py` | `cut_fill_data.xls` | Shift −0.33 ft, cut 892.84 yd³, fill 864.20 yd³, cost $9,214.81 | The search stops once fill gets bigger than cut. The cheapest step lands where cut and fill are nearly balanced, which is what we expected because on-site moving is the cheapest rate. |
| `python column_design.py` | 10,000 ft², 5 stories | 6 bays, 16.67 ft spacing, 14 in column, 1.22% steel | Pu = 414.44 kips ≤ φPn = 521.46 kips. One fewer bay (20 ft) fails capacity. |
| `python footing_design.py` | 14 in column, 18 ft spacing, 5 stories | 108 in × 22 in footing, 9 bars each way, $1,054.50 | Width checked by hand from service load ÷ 4.5 ksf, rounded up to 3 in. |
| `python wind_resist.py` | 18, 10, and 20 ft spacing; 5 × 13 ft stories; 100 ft width; 10 ft footing | 18 ft: moment 1058.16 kip-ft, couple 10.58 kips, uplift and bearing both pass | Bigger spacing means more wind tributary width and more column load, so the moment and soil pressure go up from 10 ft to 20 ft, as expected. |

**Integrated program and web app:**

| Inputs | Expected result |
|---|---|
| 10,000 ft², 5 stories, 13 ft | **Passes** at 16.67 ft spacing: 14 in column, 99 in × 22 in footing, 3.94 in² and 7 bars per direction, moment 979.78 kip-ft, couple 9.80 kips, soil pressure 4367 psf ≤ 4500 psf |
| 10,000 ft², 15 stories, 13 ft | **Passes** only after the spacing drops to 10 ft: soil pressure 4249 psf, windward column 77.16 kips |
| 40,000 ft², 30 stories, 15 ft | **No feasible design** message (no column width carries the load) |
| 300 ft², 2 stories, 10 ft | **No feasible design** message (each side is under 20 ft, too short for two 10 ft bays) |
| Negative area, 0 stories, 0 ft height | **Invalid input** message listing all three problems |
| Workbook without the required sheets, or a file that isn't a workbook | **Invalid input** message naming the problem |



## Roadmap

- Fix the `main.py` crash when no design is found (see Known issue).
- Add pytest files for each role so the test cases above run automatically.
- Let the user change the wind speed, footing depth, and cost rates on the web page instead of using fixed values.
- Support rectangular footprints, not just squares.
- Design edge and corner columns and footings, not just the interior ones.

## AI Use Statement

For the D, C, and B Milestones, we used generative AI only as a tutor under the course AI policy (the Socratic tutor in `AGENTS.md`). It asked questions to help us work examples, write algorithms, and debug. The algorithms and role code were written by our team.

For the A Milestone, we used Claude (Anthropic) as an AI developer, which the A Milestone policy allows. We gave it the A Milestone requirements and our B Milestone code. 

## Authors and Acknowledgment

- **Finn Duzan**: cut and fill (`cut_fill.py`), web app (`app.py`)
- **Advaith Sunkari**: column design (`column_design.py`)
- **Marvin Hernandez**: footing design (`footing_design.py`)
- **Leo Brown**: wind resistance (`wind_resist.py`) and integration (`main.py`)

Thanks to the EGR 105 teaching team and to the TAs who helped us during Project Work Days.

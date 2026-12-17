# Building Design: A Milestone

For this milestone, you will add functionality to create a web page that allows a user to interact with your integrated building design program.

## AI Policy

**AI Developer**  
You may give instructions to an AI agent for the purposes of producing code. 

The primary learning objective for this milestone is not to write code with a specific package. Rather, it is to develop the skills to give requirements to an AI agent, understand the code produced, and verify that your objectives have been met.

You are responsible for verifying the quality of the code before committing it. You should have the code reading skills to explain what the code does and the testing skills to make sure the code passes reasonable test cases.

## Specifications

### Web app

The goal is to create a web app with the [streamlit](https://streamlit.io/) package.

- The web page should allow a user to give inputs:
  - Choose an elevation workbook in the format specified for the B Milestone.
  - Specify the building footprint area in square feet, the number of stories, and one uniform story height in feet. Footprint area is the area of one floor, not the total floor area across all stories.
- The web page is organized, such as by tabs for the different design roles.
- The web page displays the cut/fill contour plot and reports the selected elevations, cut/fill volumes, and total earthwork cost.
- The web page reports the selected column spacing, column width, and reinforcement ratio.
- The web page reports the footing dimensions, steel area and bar count per direction, and total footing cost.
- The web page reports the wind-check results, including overturning moment, tension/compression couple, uplift, and soil bearing.
- Results include units and clearly indicate whether the integrated design passes all required checks.
- The web page gives a clear message for invalid inputs or when no feasible design is found.

### Documentation

The same file organization and documentation from the B Milestone is required.

### Presentation

To earn the A Milestone, there are required videos and a presentation at your final exam period. See Canvas for details about these components. You must also attend at least seven Project Work Days with the team.

1. Team Video Demo
2. Final Presentation
3. Individual Video Reflection

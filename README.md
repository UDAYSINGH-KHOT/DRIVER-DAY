DRIVERDAY – DRIVER LEAVE & SERVICE PLANNER

A data-driven decision-support tool that helps Uber drivers identify potentially low-earning days for taking a break, scheduling vehicle servicing, or planning repairs using historical earnings data.

THE GOAL

Help drivers make better decisions about when to work and when to take a break without unnecessarily sacrificing their earning opportunities.


1. PROJECT OVERVIEW

Project Name: DriverDay
Category: Data Analytics | Python | Predictive Analytics | Decision Support
Developed For: An Uber driver based in Malad, Mumbai
Fieldwork Date: 17 December 2026
Dataset Period: 17 November 2026 – 16 December 2026
Dataset Size: 30 days

The driver's identity has been kept confidential.


2. THE PROBLEM

Many Uber drivers struggle to balance their earnings with personal health and vehicle maintenance requirements.

During my field visit, I observed that the driver:

- Hesitates to take a day off because he does not want to miss high-demand earning opportunities.
- Frequently postpones vehicle servicing and necessary repairs because taking time away from driving affects his income.
- Finds it difficult to identify a suitable day for rest, even when he has health concerns.
- Sometimes spends long hours online but earns significantly less than his daily average.

One particularly interesting observation was that at least one day each week appeared to generate considerably lower-than-average earnings.

This highlighted an important problem:

Working longer hours does not necessarily mean earning more money.

Based on these observations, I developed DriverDay to help drivers identify comparatively low-earning days and make more informed decisions about their schedules.

For detailed field observations, refer to the file named fieldwork.md.


3. KEY FEATURES

3.1 SMART LEAVE PLANNING

- Recommends the best available 1–5 consecutive days for taking leave.
- Identifies date ranges with the lowest predicted earnings.
- Allows users to exclude specific dates, such as festivals or known busy days.
- Estimates the potential gross earnings sacrificed by taking leave.

3.2 LEAVE APPROVAL ASSISTANT

- Evaluates a driver's requested leave date.
- Determines whether the selected date is relatively suitable based on historical earning patterns.
- Suggests an alternative date when a better option is available.

3.3 EARNINGS ANALYSIS

- Analyses historical daily earnings and online hours.
- Compares average earnings per online hour across weekdays.
- Visualises the relationship between online hours and gross earnings.
- Helps identify days when longer working hours produce relatively lower returns.

3.4 COMMAND-LINE INTERFACE

Provides commands to analyse earnings, generate leave recommendations, and evaluate specific leave requests directly from the terminal.


4. TECHNOLOGY STACK

Python – Core application logic
Pandas – Data processing and analysis
Streamlit – Interactive web dashboard
Matplotlib – Data visualisation
Pytest – Automated testing
CSV – Earnings data storage


5. PROJECT STRUCTURE

DriverDay/
|
|-- app.py
|-- cli.py
|-- requirements.txt
|-- README.md
|-- fieldwork.md
|
|-- data/
|   |-- data.csv
|
|-- src/
|   |-- __init__.py
|   |-- analysis.py
|   |-- preprocessing.py
|
|-- tests/
    |-- Automated test cases


6. INSTALLATION AND SETUP

Prerequisites:

- Python 3.11 or later
- pip
- Git (optional)

Step 1: Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

Step 2: Navigate to the project directory

cd DriverDay

Step 3: Create a virtual environment

python -m venv venv

Activate the environment on Windows:

venv\Scripts\activate

Step 4: Install dependencies

pip install -r requirements.txt

Step 5: Run the Streamlit application

streamlit run app.py

Open the application in your browser:

http://localhost:8501


7. COMMAND-LINE USAGE

DriverDay also supports command-line operations.

Analyse historical earnings:

python cli.py analyze

Plan a three-day leave period:

python cli.py plan --length 3

Plan leave while avoiding specific dates:

python cli.py plan --length 3 --avoid 2026-12-25 2026-12-31

Evaluate a specific leave request:

python cli.py leave 2026-12-20

Analyse data when online hours are stored in decimal format:

python cli.py --decimal-hours analyze


8. DATASET INFORMATION

The application uses a CSV file containing historical earnings information collected from the Uber driver's account with his permission.

File Location: data/data.csv

Dataset Columns:

date – Date of the earning record in DD-MM-YY format.
day – Day of the week.
online_hours – Total online hours in H.MM format.
gross_earnings – Total gross earnings for the day.
status – Working status (worked or holiday).

Example dataset:

date,day,online_hours,gross_earnings,status
02-12-26,wed,6.38,2151,worked
03-12-26,thu,0,0,holiday
04-12-26,fri,15.47,5491,worked

IMPORTANT: Online hours are stored in H.MM format, not decimal hours.

For example:

6.38 means 6 hours and 38 minutes.
14.18 means 14 hours and 18 minutes.

For decimal-hour datasets, use the --decimal-hours option.

For multi-driver analysis, an additional driver column can be included.


9. HOW THE RECOMMENDATION SYSTEM WORKS

DriverDay uses historical earnings patterns to estimate which days may be more suitable for taking leave.

Step 1: DATA PREPROCESSING

- Reads historical earnings from the CSV file.
- Converts online hours into actual time durations.
- Separates working days from holidays.
- Validates the available records.

Step 2: EARNINGS PER HOUR CALCULATION

Daily earning efficiency is calculated using gross earnings divided by online hours.

This helps compare working days with different shift durations.

Step 3: WEEKDAY ANALYSIS

- Calculates the driver's average earnings per online hour.
- Identifies weekday earning patterns.
- Applies a weekday adjustment factor.
- Uses regularisation strength of 3 to reduce the influence of unusual observations.
- For multiple drivers, weekday patterns are pooled across the available data.

Step 4: EXPECTED EARNINGS PREDICTION

Expected earnings are estimated using the weekday-adjusted earning rate and the driver's median working duration.

Step 5: LEAVE RECOMMENDATION

- Evaluates available dates and date ranges.
- Estimates the earnings associated with each potential working day.
- Identifies the 1–5 day period with the lowest predicted earnings.
- Allows known busy dates to be excluded from recommendations.

Step 6: MODEL EVALUATION

A walk-forward backtest evaluates the model against a simple flat-average baseline to understand whether weekday-based predictions provide an improvement.


10. MODEL LIMITATIONS

Although DriverDay provides useful insights, its predictions have certain limitations.

Limited Dataset:
Thirty days of data provide only around four or five observations for each weekday.

Incentives and Bonuses:
Uber incentives, promotions, and additional bonuses are not separately modelled.

Festival and Seasonal Effects:
Festivals, special events, and seasonal changes can significantly affect ride demand and earnings.

External Factors:
Weather, traffic, ride availability, and customer demand are not included in the current model.

Missing Holiday Records:
Historical earnings information for some previously taken holidays is unavailable.

Gross Earnings:
The model uses gross earnings and does not deduct fuel expenses, platform commission, vehicle maintenance costs, or loan EMIs.

Prediction Uncertainty:
Historical earning patterns cannot guarantee future earnings.

Session Persistence:
Leave approvals made in the web application are not permanently stored and may be lost when the browser session ends.

Recommendations should therefore be treated as decision-support suggestions rather than guaranteed earning predictions.

HEALTH AND SAFETY DISCLAIMER

DriverDay should never encourage a driver to work when unwell or operate a vehicle that is unsafe. Health and road safety must always take priority over earnings.


11. TESTING

Automated tests are written using Pytest.

Run the test suite using:

pytest -q


12. SAMPLE OUTPUT

Earnings Analysis:

Replace this section with the actual output of:

python cli.py analyze

Leave Planning:

Replace this section with the actual output of:

python cli.py plan


13. FIELDWORK AND REAL-WORLD VALIDATION

This project originated from direct field observations and a conversation with an Uber driver in Malad, Mumbai.

The dataset was collected directly from the driver's Uber earnings section with his permission.

The fieldwork helped identify a real-world problem that is not always visible through earnings data alone: drivers may sacrifice their health and delay essential vehicle maintenance because they are uncertain about the financial impact of taking leave.

This project attempts to connect real-world observations with data-driven decision-making.


14. FUTURE IMPROVEMENTS

- Collect 8–12 weeks or more of historical earnings data.
- Include Uber incentives, bonuses, and promotional earnings.
- Add weather, rainfall, festival, and holiday information.
- Improve prediction accuracy with more historical observations.
- Add persistent storage for approved leave dates.
- Include fuel expenses, maintenance costs, commission, and EMI to estimate net earnings.
- Support multiple drivers with individual earning profiles.
- Introduce a more advanced predictive model after collecting sufficient data.
- Improve recommendations by considering both earnings and driver availability.


15. PROJECT DEMO

Project Demo Video: Add your 3-minute screen recording link here.

GitHub Repository: Add your repository link here.


16. AUTHOR

Udaysingh Khot

BE – Artificial Intelligence and Data Science

Project: DriverDay – Driver Leave & Service Planner

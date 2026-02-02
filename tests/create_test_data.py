"""Create test data for chronoreview

Create an data folder containing:
- work.ics example for calendar events
- work_projectA.txt example for textual data
- work_projectB.txt example for textual data
- work.xlsx example for excel sheet

- sleep_phases.tsv example for timestamp table
  by the simulate_sleep_phases function

- body_composition.xlsx example for quantitative and qualitative data
"""

import os
import pandas as pd
from datetime import datetime, timedelta
import chronoreview.data
import random

os.makedirs("data", exist_ok=True)
initial_date = datetime(2022, 10, 4)

# projects examples (2 years)
date = initial_date
# - ics data (calendar events)
dates = list()
for i in range(365 + 121):
    date = date + timedelta(days=1)
    if date.isoweekday() > 5:
        continue
    dates.append(date)

ics = pd.DataFrame({"Date": dates, "Start": "09:00:00", "End": "17:30:00", "Title": "work"})
ics["Start"] = ics["Date"] + pd.to_timedelta(ics["Start"])
ics["End"] = ics["Date"] + pd.to_timedelta(ics["End"])

start_diff={0:-60, 1:0, 2:0, 3:0, 4:0}
end_diff={0:-60, 1:0, 2:0, 3:0, 4:-30}
ics["Weekday"] = ics["Date"].dt.weekday
ics["Start_diff"] = ics["Weekday"].map(start_diff).fillna(0)
ics["End_diff"] = ics["Weekday"].map(end_diff).fillna(0)

ics["Start"] = ics["Start"] + pd.to_timedelta(ics["Start_diff"], unit="m")
ics["End"] = ics["End"] + pd.to_timedelta(ics["End_diff"], unit="m")

chronoreview.data.write_ics(
    ics, "data/work.ics", additional_fields={"Title": "SUMMARY"}
)

# - textual data
text_file_contentA = "# Project A\n\n"
text_file_contentB = "# Project B\n\n"
for i in range(90):
    date = date + timedelta(days=1)
    if date.isoweekday() > 5:
        continue
    text_file_contentA += str(date.date()) + " 09:00-13:00 work \n"
    text_file_contentB += (
        str(date.date()) + "\n13:30-15:00 meetings \n15:30-17:30 work \n"
    )


with open("data/work_projectA.txt", "w", encoding="utf-8") as f:
    f.write(text_file_contentA)

with open("data/work_projectB.txt", "w", encoding="utf-8") as f:
    f.write(text_file_contentB)

# - table data
dates = list()
for i in range(140):
    date = date + timedelta(days=1)
    if date.isoweekday() > 5:
        continue
    dates.append(date)

table = pd.concat(
    [
        pd.DataFrame(
            {
                "Start_date": dates,
                "Start_time": "09:00",
                "End_time": "13:00",
                "Context": "work",
                "Project": "Project A",
            }
        ),
        pd.DataFrame(
            {
                "Start_date": dates,
                "Start_time": "13:30",
                "End_time": "16:00",
                "Context": "work",
                "Project": "Project B",
            }
        ),
        pd.DataFrame(
            {
                "Start_date": dates,
                "Start_time": "16:00",
                "End_time": "17:30",
                "Context": "work",
                "Project": "Project C",
            }
        ),
    ]
)

table.to_excel("data/work.xlsx", index=False)
# alternative:
# table.to_csv("data/work.tsv", sep="\t", index=False)

# create color mapping file
color_mapping = pd.DataFrame(
    {
        "Project": ["Project A", "Project B", "Project C"],
        "Color": ["#1f77b4", "#2ca02c", "#d62728"],
    }
)
color_mapping.to_csv("data/work_colors.csv", index=False)


def simulate_sleep_phases(date: datetime) -> pd.DataFrame:
    """Simulate sleep phases for one night

    Create half minutes long wake, REM, light and deep phases randomly.
    Mimicking some general biological observations.
    Suppose that the sleeps starts 22:00+-1:00, begins with high
    contribution of deep sleep, which continuously moves to REM sleep.
    Light sleep and wake periods are repeating during the sleeps and
    sleeps ends randomly at the latest non wake phase.

    Parameters
    ----------
    date : datetime
        date of the day

    Returns
    -------
    pd.DataFrame
        containing Date, Start, End and Phase columns
    """
    # 5 cycles (90 min, 180 half min)
    # some general pattern
    sleep_prob = (
        [15] * 30
        + [70] * 90
        + [20] * 30
        + [15] * 30
        + [70] * 60
        + [20] * 50
        + [15] * 30
        + [60] * 50
        + [20] * 70
        + [15] * 30
        + [50] * 40
        + [20] * 80
        + [15] * 30
        + [40] * 20
        + [10] * 100
        + [-5] * 60
    )
    # add some stochastic
    sleep_prob = [s + random.randint(1, 30) for s in sleep_prob]

    def sleep_stages(x):
        if x >= 75:
            return "deep"
        if x >= 50:
            return "REM"
        if x >= 25:
            return "light"
        return "wake"

    sleep_phases = [sleep_stages(x) for x in sleep_prob]
    # remove last wake periods
    while sleep_phases and sleep_phases[-1] == "wake":
        sleep_phases.pop()

    sleeps = pd.DataFrame(
        {
            "Date": (date + timedelta(days=1)).date(),
            "Start": [
                date + timedelta(minutes=0.5 * i) for i in range(len(sleep_phases))
            ],
            "End": [
                date + timedelta(minutes=0.5 + 0.5 * i)
                for i in range(len(sleep_phases))
            ],
            "Phase": sleep_phases,
        }
    )
    return sleeps


# sleep phases example (3 month)
# - timestamp
# start 21:00 + random mins (max. 2 hours)
date = initial_date + timedelta(hours=21)
random.seed(0)
dates = list()
for i in range(92):
    date = date + timedelta(days=1)
    dates.append(date + timedelta(minutes=random.randint(0, 120)))

all_sleeps = list()
for date in dates:
    all_sleeps.append(simulate_sleep_phases(date))
all_sleeps = pd.concat(all_sleeps, ignore_index=True)

# alternative:
# all_sleeps.to_excel("data/sleeps.xlsx", index=False)
# with timestamps (ms):
del all_sleeps["Date"]
all_sleeps["Start"] = all_sleeps["Start"].dt.as_unit("ms").astype("int64")
all_sleeps["End"] = all_sleeps["End"].dt.as_unit("ms").astype("int64")
all_sleeps.to_csv("data/sleep_phases.tsv", index=False, sep="\t")

color_mapping = pd.DataFrame(
    {
        "Phase": ["wake", "REM", "light", "deep"],
        "Color": ["#ff0000", "#ffd700", "#00ffff", "#0000ff"],
    }
)
color_mapping.to_csv("data/sleep_phases_colors.csv", index=False)

# body composition example (half year)
# - quantitative and qualitative data
date = initial_date
dates = list()
for i in range(int(366 / 2)):
    date = date + timedelta(days=1)
    if date.isoweekday() != 6:
        continue
    dates.append(date.date())

body_composition = pd.DataFrame(
    {
        "Date": dates,
        "Weight": [100 - 0.5 * i for i in range(26)],
        "BMI": 0,
        "Bone Mass": 4,
        "Notes": ["very bad"] * 4
        + ["bad"] * 2
        + ["OK"] * 5
        + ["good"] * 5
        + ["very good"] * 10,
    }
)

height = 1.65
body_composition["BMI"] = round(body_composition["Weight"] / (height**2), 1)
body_composition.to_excel("data/body_composition.xlsx", index=False)

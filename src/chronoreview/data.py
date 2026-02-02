"""chronoreview package data handling module

It is required to have
- Start and End datetime columns or
- Start_date and/or End_date, with Start_time and End_time columns.
"""

import re
from io import StringIO
import pandas as pd

# import openpyxl
from pathlib import Path


def read_textual(filepath: str) -> pd.DataFrame:
    """Read manually defined text with ISO defined date and time format

    Example:

        2025-11-22 18:00-18:30 some notes
        # comments and new lines can be also there

        2025-11-23
        # date can also stay alone
        11:23-11:54 other notes
        13:00-13:35 tasks

        13:40-20:57 continued

    Parameters
    ----------
    filepath : str
        path to the file

    Returns
    -------
    pd.DataFrame
        containing Start_date, Start_time, End_time and Comment columns
    """
    date = ""
    data_str = "Start_date\tStart_time\tEnd_time\tComment"
    data_str += "\n"
    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if line != "":
                if line[0] == "#":
                    continue
                found = re.search(r"^(\d{4}-\d{2}-\d{2})", line)
                if found:
                    date = found.group(0)
                    line = line[10:].strip()
                if line == "":
                    continue
                found = re.search(r"^(\d{2}:\d{2}-)", line)
                if found:
                    start = found.group(0)[0:5]
                    line = line[6:].strip()
                else:
                    start = ""
                found = re.search(r"^(\d{2}:\d{2} )", line)
                if found:
                    end = found.group(0)[0:5]
                    line = line[6:].strip()
                else:
                    end = ""
                data_str += date + "\t" + start + "\t" + end + "\t" + line
                data_str += "\n"
    data_io = StringIO(data_str)
    data = pd.read_csv(data_io, sep="\t")
    return data


def read_ics(filepath: str) -> pd.DataFrame:
    """Read iCalendar (.ics) events (VEVENT) into dataframe

    Parameters
    ----------
    filepath : str
        path to the file

    Returns
    -------
    pd.DataFrame
        containing Start from DTSTART, End from DTEND and additional columns
    """
    data = pd.DataFrame()
    event = False
    event_data = {}
    with open(filepath, "r") as file:
        for line in file:
            if line.startswith("\t"):
                multiple_lines = True
            else:
                multiple_lines = False
            line = line.strip()
            if line == "":
                continue
            if line == "END:VEVENT" or line == "BEGIN:VALARM":
                if event:
                    event = False
                    data = pd.concat(
                        [data, pd.DataFrame([event_data])], ignore_index=True
                    )
                    event_data = {}
            if event:
                if multiple_lines:
                    event_data[key.strip()] += line.strip()
                else:
                    key, value = line.split(":", 1)
                    event_data[key.strip()] = value.strip()
            if line == "BEGIN:VEVENT":
                event = True
    data = data.rename(columns={"DTSTART": "Start", "DTEND": "End"})
    return data


def write_ics(
    data: pd.DataFrame,
    filepath: str,
    additional_fields: dict = {"SUMMARY": "Comment"},
    uid_prefix: str = "",
    uid_suffix: str = "",
):
    """Save iCalendar (.ics) events (VEVENT) from dataframe

    Parameters
    ----------
    data : pd.DataFrame
        contain Start (->DTSTART) and End (->DTEND) column,
        additional field can be defined later
    filepath : str
        path to the file
    additional_fields : dict, optional
        mapping between the dataframe columns (keys)
        to iCalendar properties (values),
        by default {"SUMMARY":"Comment"}
    uid_prefix : str, optional
        prefix for UID, by default ""
    uid_suffix : str, optional
        suffix for UID, by default ""
    """
    data["Start"] = data["Start"].dt.strftime("%Y%m%dT%H%M%SZ")
    data["End"] = data["End"].dt.strftime("%Y%m%dT%H%M%SZ")
    fields = {"Start": "DTSTART", "End": "DTEND"}
    fields.update(additional_fields)
    with open(filepath, "w") as file:
        file.write("BEGIN:VCALENDAR\nPRODID:-// //chronoreview//EN\nVERSION:2.0\n")
        data=data.reset_index()
        for index in data.index:
            file.write("BEGIN:VEVENT\n")
            file.write("UID:" + uid_prefix + str(index) + uid_suffix + "\n")
            for key in fields.keys():
                file.write(fields[key] + ":" + str(data.loc[index, key]) + "\n")
            file.write("END:VEVENT\n")
        file.write("END:VCALENDAR")


def read_file(filepath: str) -> pd.DataFrame:
    """Read data into data frame based on file extension

    Parameters
    ----------
    filepath : str
        path for file

    Returns
    -------
    pd.DataFrame
        containing the data

    Raises
    ------
    TypeError
        If not .csv, .tsv, .xlsx, .xls, .ods, .txt or .ics file was chosen.
    """
    ext = Path(filepath).suffix
    if ext == ".csv":
        data = pd.read_csv(filepath)
    elif ext == ".tsv":
        data = pd.read_csv(filepath, sep="\t")
    elif ext in [".xlsx", ".xls", ".ods"]:
        data = pd.read_excel(filepath)
    elif ext == ".txt":
        data = read_textual(filepath)
    elif ext == ".ics":
        data = read_ics(filepath)
    else:
        raise TypeError("Unknown file format selected: " + ext + ". Please try again.")
    return data


def convert_timestamps(
    data: pd.DataFrame, tz: str = "UTC", tdunit: str = "us"
) -> pd.DataFrame:
    """Convert Start and End columns from timestamps to date

    Parameters
    ----------
    data : pd.DataFrame
        contain Start and End columns
    tz : str, optional
        time zone, by default "UTC"
    tdunit : str, optional
        time date unit: D, s, ms, us, ns, by default "us"

    Returns
    -------
    pd.DataFrame
        with adjusted times
    """
    data["Start"] = pd.to_datetime(data["Start"], unit=tdunit, utc=True)
    data["Start"] = data["Start"].dt.tz_convert(tz).dt.tz_localize(None)
    data["End"] = pd.to_datetime(data["End"], unit=tdunit, utc=True)
    data["End"] = data["End"].dt.tz_convert(tz).dt.tz_localize(None)
    return data


def adjust_day_overflow(
    start_time: str, end_time: str, datetime: "DatetimeSeries", daydiff: int = 1
):
    """Increase or decrease date if it is on the next or previous day

    It checks if the start time bigger then the end time,
    otherwise it corrects.

    Parameters
    ----------
    start_time : str
        HH:MM format
    end_time : str
        HH:MM format
    datetime : DatetimeSeries
        Datetime column of a pandas data frame
    daydiff : int, optional
        +1 for End date and -1 for Start date testing, by default 1
    """
    sh, sm = start_time.split(":")
    eh, em = end_time.split(":")
    if int(sh) * 60 + int(sm) > int(eh) * 60 + int(em):
        datetime = datetime + pd.DateOffset(days=daydiff)
    return datetime


def adjust_times(data: pd.DataFrame, clean_up: bool = True) -> pd.DataFrame:
    """Adjust start and end times for visualization

    Parameters
    ----------
    data : pd.DataFrame
        containing
        - Start and End datetime column or an
        - Start_date and/or End_date, with Start_time and End_time columns.
        If Start_date is missing and Date is present,
        then it uses Date as Start_date.

    clean_up : bool, optional
        remove temporal columns, by default True

    Returns
    -------
    pd.DataFrame
        adjusted data with
        - Start (datetime),
        - End (datetime) and
        - Duration (datetime delta),
        with further intermediate columns, if clean_up is False

    Raises
    ------
    ValueError
        if the data frame does not contain the above mentioned columns
    """
    data = data.copy()
    column_names = data.keys().to_list()
    if ("Start" in column_names) and ("End" in column_names):
        data["End"] = pd.to_datetime(data["End"], utc=True, format="mixed")
        data["Start"] = pd.to_datetime(data["Start"], utc=True, format="mixed")
    else:
        if (
            ("Start_time" not in column_names)
            and ("End_time" not in column_names)
            and (("Start_date" not in column_names) or ("End_date" not in column_names))
        ):
            raise ValueError(
                "Missing Start_time and End_time and (Start_date or End_date) columns during data adjustment"
            )

        data = data[data["Start_time"].notna() & data["End_time"].notna()]
        if "Start_date" not in column_names and "Date" in column_names:
            data.rename(columns={"Date": "Start_date"}, inplace=True)
        if "Start_date" not in column_names:
            data["End"] = pd.to_datetime(
                data["End_date"].astype(str) + " " + data["End_time"].astype(str),
                utc=True,
                format="mixed",
            )
            data["Start"] = pd.to_datetime(
                data["End_date"].astype(str) + " " + data["Start_time"].astype(str),
                utc=True,
                format="mixed",
            )
            data["Start"] = data.apply(
                lambda row: adjust_day_overflow(
                    row["Start_time"], row["End_time"], row["Start"], daydiff=-1
                ),
                axis=1,
            )
        elif "End_date" not in column_names:
            data["Start"] = pd.to_datetime(
                data["Start_date"].astype(str) + " " + data["Start_time"].astype(str),
                utc=True,
                format="mixed",
            )
            data["End"] = pd.to_datetime(
                data["Start_date"].astype(str) + " " + data["End_time"].astype(str),
                utc=True,
                format="mixed",
            )
            data["End"] = data.apply(
                lambda row: adjust_day_overflow(
                    row["Start_time"], row["End_time"], row["End"], daydiff=1
                ),
                axis=1,
            )
        else:
            data["End"] = pd.to_datetime(
                data["End_date"].astype(str) + " " + data["End_time"].astype(str),
                utc=True,
                format="mixed",
            )
            data["Start"] = pd.to_datetime(
                data["Start_date"].astype(str) + " " + data["Start_time"].astype(str),
                utc=True,
                format="mixed",
            )

    data["Duration"] = data["End"] - data["Start"]
    if clean_up:
        columns = ["Start_time", "End_time", "Start_date", "End_date"]
        for column in columns:
            if column in data.columns:
                data = data.drop(column, axis=1)

    data["Start"] = data["Start"].dt.tz_localize(None)
    data["End"] = data["End"].dt.tz_localize(None)
    data["Duration"] = data["Duration"].astype(
        str
    )  # to stay readable in spreadsheet app
    data = data.reset_index(drop=True)
    return data


def compact_timeframes(data: pd.DataFrame, column: str = None) -> pd.DataFrame:
    """Compact neighboring continuous timeframes based on the column

    Parameters
    ----------
    data : pd.DataFrame
        containing a Start, an End and at least one additional column.
        If more additional columns are present
        use the column parameter to select the right one.
    column : str, optional
        if None it try to automatically identify the right one, by default None

    Returns
    -------
    pd.DataFrame
        compacted data

    Raises
    ------
    ValueError
        if Start and End columns are not present
    ValueError
        if there are more than one additional columns present
    """
    columns = data.keys().to_list()
    if "Start" not in columns and "End" not in columns:
        raise ValueError("Missing Start and/or End columns!")
    if column is None:
        column = [x for x in columns if x not in {"Start", "End"}]
        if len(column) != 1:
            raise TypeError(
                "Only 1 column can be used. ("
                + str(column)
                + ") Please define it manually with the column parameter."
            )
        column = column[0]

    contig = (data[column] != data[column].shift()) | (
        data["Start"] != data["End"].shift()
    )
    group_id = contig.cumsum()
    data = data.groupby(group_id).agg({"Start": "min", "End": "max", column: "first"})[
        ["Start", "End", column]
    ]
    return data


def convert_absolute_relative(data: pd.DataFrame, ref_hour: int = 0) -> pd.DataFrame:
    """Convert absolute to relative time for timeframes

    Parameters
    ----------
    data : pd.DataFrame
        with Start and End columns
    ref_hour : int, optional
        reference hour, where the day starts, by default 0

    Returns
    -------
    pd.DataFrame
        converted data
    """
    data["Date"] = (data["Start"] - pd.DateOffset(hours=ref_hour)).dt.date
    # Extract initial starting date
    initial_start = data.groupby("Date")["Start"].min().rename("Initial_start")
    data = data.join(initial_start, on="Date")
    # Subtract from times
    data["Start"] = data["Start"] - data["Initial_start"]
    data["End"] = data["End"] - data["Initial_start"]
    # Add date
    data["Start"] = pd.to_datetime(data["Date"]) + data["Start"]
    data["End"] = pd.to_datetime(data["Date"]) + data["End"]
    del data["Initial_start"]
    del data["Date"]
    return data


def convert_relative_absolute(
    data: pd.DataFrame, initial_start: pd.Series
) -> pd.DataFrame:
    """Convert relative to absolute time for timeframes

    Parameters
    ----------
    data : pd.DataFrame
        with Start and End columns
    initial_start : pd.Series
        datetime series with Date indexes

    Returns
    -------
    pd.DataFrame
        converted data
    """
    data["Date"] = data["Start"].dt.date
    initial_start = initial_start.rename("Initial_start")
    data = data.join(initial_start, on="Date")

    # Add initial start time
    data["Start"] = (
        data["Initial_start"] + pd.to_timedelta(data["Start"].dt.time.astype(str))
    ).astype(str(initial_start.dtype))
    data["End"] = (
        data["Initial_start"] + pd.to_timedelta(data["End"].dt.time.astype(str))
    ).astype(str(initial_start.dtype))
    del data["Initial_start"]
    del data["Date"]
    return data

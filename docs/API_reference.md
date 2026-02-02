# `chronoreview`

## Table of Contents

- 🅼 [chronoreview](#chronoreview)
- 🅼 [chronoreview\.\_\_main\_\_](#chronoreview-__main__)
- 🅼 [chronoreview\.data](#chronoreview-data)
- 🅼 [chronoreview\.dialogs](#chronoreview-dialogs)
- 🅼 [chronoreview\.plots](#chronoreview-plots)

<a name="chronoreview"></a>
## 🅼 chronoreview

chronoreview is a customizable Python package to visualize timeframes and time series data\.

Repository: https://github.com/EfficiencyAccelerator/chronoreview/
More information and installation: README.md
Tutorial (user guide or vignette): docs/tutorial.ipynb
API reference: docs/API_reference.md
<a name="chronoreview-__main__"></a>
## 🅼 chronoreview\.\_\_main\_\_

chronoreview package wizard

- **Functions:**
  - 🅵 [main](#chronoreview-__main__-main)

### Functions

<a name="chronoreview-__main__-main"></a>
### 🅵 chronoreview\.\_\_main\_\_\.main

```python
def main():
```

Ask files and input from the user via dialogs

**Raises:**

- **ValueError**: if no data file was selected
- **ValueError**: if color file does not contain color column
- **ValueError**: if color file does not contain the necessary additional column
or it contains more
- **ValueError**: if no saving directory was chosen
- **ValueError**: if no saving directory was chosen
- **TypeError**: if not the right columns are presented
<a name="chronoreview-data"></a>
## 🅼 chronoreview\.data

chronoreview package data handling module

It is required to have
- Start and End datetime columns or
- Start\_date and/or End\_date, with Start\_time and End\_time columns\.

- **Functions:**
  - 🅵 [read\_textual](#chronoreview-data-read_textual)
  - 🅵 [read\_ics](#chronoreview-data-read_ics)
  - 🅵 [write\_ics](#chronoreview-data-write_ics)
  - 🅵 [read\_file](#chronoreview-data-read_file)
  - 🅵 [convert\_timestamps](#chronoreview-data-convert_timestamps)
  - 🅵 [adjust\_day\_overflow](#chronoreview-data-adjust_day_overflow)
  - 🅵 [adjust\_times](#chronoreview-data-adjust_times)
  - 🅵 [compact\_timeframes](#chronoreview-data-compact_timeframes)
  - 🅵 [convert\_absolute\_relative](#chronoreview-data-convert_absolute_relative)
  - 🅵 [convert\_relative\_absolute](#chronoreview-data-convert_relative_absolute)

### Functions

<a name="chronoreview-data-read_textual"></a>
### 🅵 chronoreview\.data\.read\_textual

```python
def read_textual(filepath: str) -> pd.DataFrame:
```

Read manually defined text with ISO defined date and time format

Example:

    2025-11-22 18:00-18:30 some notes
    # comments and new lines can be also there

    2025-11-23
    # date can also stay alone
    11:23-11:54 other notes
    13:00-13:35 tasks

    13:40-20:57 continued

**Parameters:**

- **filepath** (`str`): path to the file

**Returns:**

- `pd.DataFrame`: containing Start\_date, Start\_time, End\_time and Comment columns
<a name="chronoreview-data-read_ics"></a>
### 🅵 chronoreview\.data\.read\_ics

```python
def read_ics(filepath: str) -> pd.DataFrame:
```

Read iCalendar \(\.ics\) events \(VEVENT\) into dataframe

**Parameters:**

- **filepath** (`str`): path to the file

**Returns:**

- `pd.DataFrame`: containing Start from DTSTART, End from DTEND and additional columns
<a name="chronoreview-data-write_ics"></a>
### 🅵 chronoreview\.data\.write\_ics

```python
def write_ics(data: pd.DataFrame, filepath: str, additional_fields: dict = {'SUMMARY': 'Comment'}, uid_prefix: str = '', uid_suffix: str = ''):
```

Save iCalendar \(\.ics\) events \(VEVENT\) from dataframe

**Parameters:**

- **data** (`pd.DataFrame`): contain Start \(-\>DTSTART\) and End \(-\>DTEND\) column,
additional field can be defined later
- **filepath** (`str`): path to the file
- **additional_fields** (`dict`): mapping between the dataframe columns \(keys\)
to iCalendar properties \(values\),
by default \{"SUMMARY":"Comment"\}
- **uid_prefix** (`str`): prefix for UID, by default ""
- **uid_suffix** (`str`): suffix for UID, by default ""
<a name="chronoreview-data-read_file"></a>
### 🅵 chronoreview\.data\.read\_file

```python
def read_file(filepath: str) -> pd.DataFrame:
```

Read data into data frame based on file extension

**Parameters:**

- **filepath** (`str`): path for file

**Returns:**

- `pd.DataFrame`: containing the data

**Raises:**

- **TypeError**: If not \.csv, \.tsv, \.xlsx, \.xls, \.ods, \.txt or \.ics file was chosen\.
<a name="chronoreview-data-convert_timestamps"></a>
### 🅵 chronoreview\.data\.convert\_timestamps

```python
def convert_timestamps(data: pd.DataFrame, tz: str = 'UTC', tdunit: str = 'us') -> pd.DataFrame:
```

Convert Start and End columns from timestamps to date

**Parameters:**

- **data** (`pd.DataFrame`): contain Start and End columns
- **tz** (`str`): time zone, by default "UTC"
- **tdunit** (`str`): time date unit: D, s, ms, us, ns, by default "us"

**Returns:**

- `pd.DataFrame`: with adjusted times
<a name="chronoreview-data-adjust_day_overflow"></a>
### 🅵 chronoreview\.data\.adjust\_day\_overflow

```python
def adjust_day_overflow(start_time: str, end_time: str, datetime: 'DatetimeSeries', daydiff: int = 1):
```

Increase or decrease date if it is on the next or previous day

It checks if the start time bigger then the end time,
otherwise it corrects\.

**Parameters:**

- **start_time** (`str`): HH:MM format
- **end_time** (`str`): HH:MM format
- **datetime** (`DatetimeSeries`): Datetime column of a pandas data frame
- **daydiff** (`int`) (default: `1`): \+1 for End date and -1 for Start date testing, by default 1
<a name="chronoreview-data-adjust_times"></a>
### 🅵 chronoreview\.data\.adjust\_times

```python
def adjust_times(data: pd.DataFrame, clean_up: bool = True) -> pd.DataFrame:
```

Adjust start and end times for visualization

**Parameters:**

- **data** (`pd.DataFrame`): containing
- Start and End datetime column or an
- Start\_date and/or End\_date, with Start\_time and End\_time columns\.
If Start\_date is missing and Date is present,
then it uses Date as Start\_date\.
- **clean_up** (`bool`) (default: `True`): remove temporal columns, by default True

**Returns:**

- `pd.DataFrame`: adjusted data with
- Start \(datetime\),
- End \(datetime\) and
- Duration \(datetime delta\),
with further intermediate columns, if clean\_up is False

**Raises:**

- **ValueError**: if the data frame does not contain the above mentioned columns
<a name="chronoreview-data-compact_timeframes"></a>
### 🅵 chronoreview\.data\.compact\_timeframes

```python
def compact_timeframes(data: pd.DataFrame, column: str = None) -> pd.DataFrame:
```

Compact neighboring continuous timeframes based on the column

**Parameters:**

- **data** (`pd.DataFrame`): containing a Start, an End and at least one additional column\.
If more additional columns are present
use the column parameter to select the right one\.
- **column** (`str`) (default: `None`): if None it try to automatically identify the right one, by default None

**Returns:**

- `pd.DataFrame`: compacted data

**Raises:**

- **ValueError**: if Start and End columns are not present
- **ValueError**: if there are more than one additional columns present
<a name="chronoreview-data-convert_absolute_relative"></a>
### 🅵 chronoreview\.data\.convert\_absolute\_relative

```python
def convert_absolute_relative(data: pd.DataFrame, ref_hour: int = 0) -> pd.DataFrame:
```

Convert absolute to relative time for timeframes

**Parameters:**

- **data** (`pd.DataFrame`): with Start and End columns
- **ref_hour** (`int`) (default: `0`): reference hour, where the day starts, by default 0

**Returns:**

- `pd.DataFrame`: converted data
<a name="chronoreview-data-convert_relative_absolute"></a>
### 🅵 chronoreview\.data\.convert\_relative\_absolute

```python
def convert_relative_absolute(data: pd.DataFrame, initial_start: pd.Series) -> pd.DataFrame:
```

Convert relative to absolute time for timeframes

**Parameters:**

- **data** (`pd.DataFrame`): with Start and End columns
- **initial_start** (`pd.Series`): datetime series with Date indexes

**Returns:**

- `pd.DataFrame`: converted data
<a name="chronoreview-dialogs"></a>
## 🅼 chronoreview\.dialogs

chronoreview package dialogs module

Needed only when used with GUI \(\_\_main\_\_\)\.

- **Functions:**
  - 🅵 [select\_file](#chronoreview-dialogs-select_file)
  - 🅵 [select\_directory](#chronoreview-dialogs-select_directory)
- **Classes:**
  - 🅲 [OptionsDialog](#chronoreview-dialogs-OptionsDialog)

### Functions

<a name="chronoreview-dialogs-select_file"></a>
### 🅵 chronoreview\.dialogs\.select\_file

```python
def select_file(file_title: str = 'data') -> str:
```

Select file

**Parameters:**

- **file_title** (`str`): specify which file you need, by default "data"

**Returns:**

- `str`: file path or None if not selected
<a name="chronoreview-dialogs-select_directory"></a>
### 🅵 chronoreview\.dialogs\.select\_directory

```python
def select_directory() -> str:
```

\_summary\_

**Returns:**

- `str`: directory path or None if not selected

### Classes

<a name="chronoreview-dialogs-OptionsDialog"></a>
### 🅲 chronoreview\.dialogs\.OptionsDialog

```python
class OptionsDialog(tk.Toplevel):
```

Options selections

**Parameters:**

- **tk** (`module`): Tkinter GUI

**Attributes:**

- **title** (`str`): e\.g\. name of the dataset
- **columns** (`list`): to choose for the time series, by default None
- **modes** (`dict`): for timeframes, by default None
- **timestamp_unit** (`list`): units for timeframes, by default None
- **Methods**
- **-------**
- **__init__(title** (`str, columns: list = None, modes: dict = None, timestamp_unit: list = None)`): create dialog
- **_on_radio_change()**: handle number field
- **_on_ok()**: check inputs, show errors and return chosen options

**Functions:**

<a name="chronoreview-dialogs-OptionsDialog-__init__"></a>
#### 🅵 chronoreview\.dialogs\.OptionsDialog\.\_\_init\_\_

```python
def __init__(self, parent, title: str, columns: list = None, modes: dict = None, timestamp_unit: list = None):
```
<a name="chronoreview-plots"></a>
## 🅼 chronoreview\.plots

chronoreview package plotting module

- **Functions:**
  - 🅵 [split\_date\_intervals](#chronoreview-plots-split_date_intervals)
  - 🅵 [visualize\_timeframes](#chronoreview-plots-visualize_timeframes)
  - 🅵 [visualize\_timeframes\_intervals](#chronoreview-plots-visualize_timeframes_intervals)
  - 🅵 [visualize\_timeframes\_ranges](#chronoreview-plots-visualize_timeframes_ranges)
  - 🅵 [visualize\_date\_series](#chronoreview-plots-visualize_date_series)
  - 🅵 [visualize\_date\_series\_intervals](#chronoreview-plots-visualize_date_series_intervals)
  - 🅵 [visualize\_date\_series\_ranges](#chronoreview-plots-visualize_date_series_ranges)

### Functions

<a name="chronoreview-plots-split_date_intervals"></a>
### 🅵 chronoreview\.plots\.split\_date\_intervals

```python
def split_date_intervals(dates: pd.Series, interval: str = 'quarter year') -> dict:
```

Split data based on date intervals

It identify the earliest and latest date to split the data based on

**Parameters:**

- **dates** (`pd.Series`): all of dates
- **interval** (`str`): categories: year, half year, quarter year, month, week,
by default "quarter year"

**Returns:**

- `dict`: date intervals dictionary with interval name as key and list \(0:from, 1:to\)
<a name="chronoreview-plots-visualize_timeframes"></a>
### 🅵 chronoreview\.plots\.visualize\_timeframes

```python
def visualize_timeframes(data: pd.DataFrame, mode: str = 'combined', ref_hour: int = 0, show: list = [], color_mapping: dict = None, title: str = '', filepath: str = None, pdf: PdfPages = None):
```

Combine and/or save plots for timeframes

If filepath \(for a single PDF\) or
pdf \(PdfPages, for multiple pages PDF\) provided then save the plots,
otherwise it plots directly without saving\.

**Parameters:**

- **data** (`pd.DataFrame`): containing Start \(datetime\), End \(datetime\) and
Duration \(timedelta\) columns
- **mode** (`str`): visualization modes:
- "tracks" to plot time frames over day
- "diffs" to plot aggregated time frames over day
- "combined" to combine the previous two,
by default "combined"
- **ref_hour** (`int`) (default: `0`): reference hour, where the plot starts, by default 0
- **show** (`list`): central tendencies,
- \[\], empty list - for none
- \["median"\] - for median
- \["moving mean"\] - for moving mean
- \["median", "moving mean"\] - for both,
by default \[\]
- **color_mapping** (`dict`) (default: `None`): One key should contain the name of one of the dataframe columns
along with all of the unique values as list,
the second key should contain "Color" along with the different
color codes as list \(same length as the previous\)\.
If not defined \(None\) black color is used, by default None
- **title** (`str`): of the plot, by default ""
- **filepath** (`str`) (default: `None`): save it into a single page PDF if defined, by default None
- **pdf** (`PdfPages`) (default: `None`): save it into a multiple pages PDF if PdfPages provided, by default None
<a name="chronoreview-plots-visualize_timeframes_intervals"></a>
### 🅵 chronoreview\.plots\.visualize\_timeframes\_intervals

```python
def visualize_timeframes_intervals(data: pd.DataFrame, date_intervals: dict, save_dir: str, filename_prefix: str = '', mode: str = 'combined', ref_hour: int = 0, show: list = [], color_mapping: int = None):
```

Break up timeframes based on date intervals

**Parameters:**

- **data** (`pd.DataFrame`): containing Start \(datetime\), End \(datetime\) and
Duration \(timedelta\) columns
- **date_intervals** (`dict`): with interval name as key and list \(0:from, 1:to\),
can be created automatically with split\_date\_intervals\(\)
- **save_dir** (`str`): path to saving directory
- **filename_prefix** (`str`): e\.g\. name of the dataset, by default ""
- **mode** (`str`): see visualize\_timeframes\(\), by default "combined"
- **ref_hour** (`int`) (default: `0`): see visualize\_timeframes\(\), by default 0
- **show** (`list`): see visualize\_timeframes\(\), by default \[\]
- **color_mapping** (`dict`) (default: `None`): see visualize\_timeframes\(\), by default None
<a name="chronoreview-plots-visualize_timeframes_ranges"></a>
### 🅵 chronoreview\.plots\.visualize\_timeframes\_ranges

```python
def visualize_timeframes_ranges(data: pd.DataFrame, range_size: int, save_dir: str, filename_prefix: str = '', mode: str = 'combined', ref_hour: int = 0, show: list = [], color_mapping: int = None):
```

Break up timeframes based on ranges

**Parameters:**

- **data** (`pd.DataFrame`): containing Start \(datetime\), End \(datetime\) and
Duration \(timedelta\) columns
- **range_size** (`int`): size of the chunks
- **save_dir** (`str`): path to saving directory
- **filename_prefix** (`str`): e\.g\. name of the dataset, by default ""
- **mode** (`str`): see visualize\_timeframes\(\), by default "combined"
- **ref_hour** (`int`) (default: `0`): see visualize\_timeframes\(\), by default 0
- **show** (`list`): see visualize\_timeframes\(\), by default \[\]
- **color_mapping** (`dict`) (default: `None`): see visualize\_timeframes\(\), by default None
<a name="chronoreview-plots-visualize_date_series"></a>
### 🅵 chronoreview\.plots\.visualize\_date\_series

```python
def visualize_date_series(data: pd.DataFrame, n_rows: int = 1, n_columns: int = 1, features: list = None, filepath: str = None, pdf: PdfPages = None, title: str = ''):
```

Combine and/or save plots for time series

If filepath \(for a single PDF\) or
pdf \(PdfPages, for multiple pages PDF\) provided then save the plots,
otherwise it plots directly without saving\.

Currently row numbers should be bigger or equal than column number,
the layout is not checked\.

**Parameters:**

- **data** (`pd.DataFrame`): containing the "Date" and the feature column
- **n_rows** (`int`) (default: `1`): number of rows, by default 1
- **n_columns** (`int`) (default: `1`): number of columns, by default 1
- **features** (`list`) (default: `None`): names of the columns, if None all of the column names are used
expect "Date", by default None
- **filepath** (`str`) (default: `None`): save it into a single page PDF if defined, by default None
- **pdf** (`PdfPages`) (default: `None`): save it into a multiple pages PDF if PdfPages provided, by default None
- **title** (`str`): of the plot, by default ""
<a name="chronoreview-plots-visualize_date_series_intervals"></a>
### 🅵 chronoreview\.plots\.visualize\_date\_series\_intervals

```python
def visualize_date_series_intervals(data: pd.DataFrame, date_intervals: dict, save_dir: str, filename_prefix: str = '', n_rows: int = 1, n_columns: int = 1, features: list = None):
```

Break up timeframes based on date intervals

**Parameters:**

- **data** (`pd.DataFrame`): containing the "Date" and the feature column
- **date_intervals** (`dict`): with interval name as key and list \(0:from, 1:to\),
can be created automatically with split\_date\_intervals\(\)
- **save_dir** (`str`): path to saving directory
- **filename_prefix** (`str`): e\.g\. name of the dataset, by default ""
- **n_rows** (`int`) (default: `1`): number of rows, by default 1
- **n_columns** (`int`) (default: `1`): number of columns, by default 1
- **features** (`list`) (default: `None`): names of the columns, by default None
<a name="chronoreview-plots-visualize_date_series_ranges"></a>
### 🅵 chronoreview\.plots\.visualize\_date\_series\_ranges

```python
def visualize_date_series_ranges(data: pd.DataFrame, range_size: int, save_dir: str, filename_prefix: str = '', n_rows: int = 1, n_columns: int = 1, features: list = None):
```

Break up timeframes based on ranges

**Parameters:**

- **data** (`pd.DataFrame`): containing the "Date" and the feature column
- **range_size** (`int`): size of the chunks
- **save_dir** (`str`): path to saving directory
- **filename_prefix** (`str`): e\.g\. name of the dataset, by default ""
- **n_rows** (`int`) (default: `1`): number of rows, by default 1
- **n_columns** (`int`) (default: `1`): number of columns, by default 1
- **features** (`list`) (default: `None`): names of the columns, by default None

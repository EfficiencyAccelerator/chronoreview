# chronoreview

`chronoreview` is a customizable Python package to visualize timeframes and time series data. Various file formats (spreadsheets, CSV, TSV, ICS and free text) are supported for data reading, writing and conversion. These plots can be split automatically into multiple page PDFs by date intervals (year, half year, quarter year, month, week) or by ranges (e.g. 100 chunks).

![Timeframes](timeframes.png)

Timeframes should contain the following columns (one of the following 2 variations):
 - Start and End (date and time or timestamps)
 - Start_time and End_time (HH:mm or HH:mm:ss) and Start_date (YYY-MM-DD) and End_date (YYY-MM-DD), however one of the date column can be skipped. (A Date column is used as Start_date.)
These columns are reduced to a Start, End and Duration after adjustments. A figure can contain the time frames and/or the time difference of each day optionally with the median(s) or moving mean(s). The starting (reference) hour of the day can also be changed. Relative times can be calculated from the absolute times, however it works the other way around too. Color can be added with a color mapping file containing two columns ("Color" for the hex code of the [web colors](https://en.wikipedia.org/wiki/Web_colors) and an additional column, which can be found in the data).

![Date series](date-series.png)

Date series should contain a Date and at least one other column. Several plots can be put into a page by defining the row and column numbers for the selected columns.

# Installation
1. [Install python](https://www.python.org/downloads/ "download and install python")
2. Install the package by copying, for example, the following command into the command line: `pip install git+https://github.com/EfficiencyAccelerator/chronoreview.git` and enter

# Usage without programming

You can easily use the basic functionality of this package with several file types automatically based on the file extension, if they are coming from a spreadsheet (.xlsx, .xls, .ods), calendar event (.ics), manually created text file (.txt)* or some specific program (e.g. [Tracker Tables](https://EfficiencyAccelerator.github.io/TrackerTables) derived coma (.csv) or tab (.tsv) separated file. Make sure you have the columns mentioned earlier.
\* Based of the structure of the following example:

```
2025-11-22 18:00-18:30 some notes
# comments and new lines can be also there

2025-11-23
# date can also stay alone
11:23-11:54 other notes
13:00-13:35 tasks

13:40-20:57 continued
```

3. Copy the following command into the command line `python -m chronoreview`, enter and the wizard guides you through the process with various dialogs.

If your situation is more complex and/or you would like code, then read further.

# Usage with programming
*  [Tutorial (user guide or vignette)](docs/tutorial.ipynb)
*  [API reference](docs/API_reference.md)

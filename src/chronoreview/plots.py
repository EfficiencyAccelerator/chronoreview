"""chronoreview package plotting module
"""

import matplotlib

matplotlib.use("Agg")

import math
import numpy as np
import pandas as pd

# import openpyxl
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Patch


def split_date_intervals(dates: pd.Series, interval: str = "quarter year") -> dict:
    """Split data based on date intervals

    It identify the earliest and latest date to split the data based on

    Parameters
    ----------
    dates : pd.Series
        all of dates
    interval : str, optional
        categories: year, half year, quarter year, month, week,
        by default "quarter year"

    Returns
    -------
    dict
        date intervals dictionary with interval name as key and list (0:from, 1:to)
    """
    date_intervals = {}
    start = dates.min()
    end = dates.max()
    if interval == "year":
        for year in range(start.year, end.year + 1):
            date_intervals[year] = [str(year) + "-01-01", str(year) + "-12-31"]
    elif interval == "half year":
        for year in range(start.year, end.year + 1):
            date_intervals[str(year) + "-I"] = [
                str(year) + "-01-01",
                str(year) + "-06-30",
            ]
            date_intervals[str(year) + "-II"] = [
                str(year) + "-07-01",
                str(year) + "-12-31",
            ]
    elif interval == "quarter year":
        for year in range(start.year, end.year + 1):
            date_intervals[str(year) + "-1"] = [
                str(year) + "-01-01",
                str(year) + "-03-31",
            ]
            date_intervals[str(year) + "-2"] = [
                str(year) + "-04-01",
                str(year) + "-06-30",
            ]
            date_intervals[str(year) + "-3"] = [
                str(year) + "-07-01",
                str(year) + "-09-30",
            ]
            date_intervals[str(year) + "-4"] = [
                str(year) + "-10-01",
                str(year) + "-12-31",
            ]
    elif interval == "month":
        for year in range(start.year, end.year + 1):
            for month in range(1, 13):
                # date_intervals[str(year)+"-"+str(month).zfill(2)]=[str(year)+"-"+str(month).zfill(2)+"-01",
                # str(datetime.date(year, next_month, 1)-datetime.timedelta(days=1))]
                month_start = pd.Timestamp(
                    str(year) + "-" + str(month).zfill(2) + "-01"
                )
                date_intervals[str(year) + "-" + str(month).zfill(2)] = [
                    str(month_start.date()),
                    str(
                        (
                            month_start
                            + pd.DateOffset(months=1)
                            - pd.DateOffset(days=1)
                        ).date()
                    ),
                ]
    elif interval == "week":
        for year in range(start.year, end.year + 1):
            week_start = pd.Timestamp(year, 1, 1)
            week_start = week_start - pd.Timedelta(days=week_start.weekday())
            for week in range(1, 53):
                date_intervals[str(year) + "-W" + str(week).zfill(2)] = [
                    str(week_start.date()),
                    str((week_start + pd.DateOffset(days=6)).date()),
                ]
                week_start = week_start + pd.DateOffset(days=7)
    return date_intervals


def _adjust_for_plotting(
    data: pd.DataFrame, ref_hour: int = 0, color_mapping: dict = None
) -> pd.DataFrame:
    """Calculate time differences for visualization with color scheme

    Create plots specific columns and
    append coloring scheme, if defined.

    Parameters
    ----------
    data : pd.DataFrame
        must contain Duration, Start and End datetime columns
        can be created by the adjust_times() in previous steps
    ref_hour : int, optional
        see visualize_timeframes(), by default 0
    color_mapping : dict, optional
        see visualize_timeframes(), by default None

    Returns
    -------
    pd.DataFrame
        with additional visualization helper columns
    """
    data = data.copy()
    data["Date"] = (data["Start"] - pd.DateOffset(hours=ref_hour)).dt.date
    data["Ref"] = pd.to_datetime(
        data["Date"].astype(str) + " " + str(ref_hour).zfill(2) + ":00:00"
    ).dt.tz_localize(None)
    data["Pre_timediff"] = (
        (data["Start"] - data["Ref"]).astype("timedelta64[s]").astype("int64") / 60 / 60
    )
    data["Post_timediff"] = (
        (data["End"] - data["Ref"]).astype("timedelta64[s]").astype("int64") / 60 / 60
    )
    data["Timediff"] = (
        pd.to_timedelta(data["Duration"]).astype("timedelta64[s]").astype("int64")
        / 60
        / 60
    )

    data = data.sort_values(by="Start")

    data["Color"] = "#000000"
    if color_mapping is not None:
        column_names = color_mapping.keys().to_list()
        cat_field = [x for x in column_names if x != "Color"][0]
        data["Color"] = (
            data[cat_field]
            .map(color_mapping.set_index(cat_field)["Color"])
            .fillna(data["Color"])
        )
    return data


def _plot_time_tracks(
    ax: plt.axes, data: pd.DataFrame, ref_hour: int = 0, show: list = ["median"]
) -> plt.axes:
    """Plot time frames over day

    Parameters
    ----------
    ax : plt.axes
        figure axes to draw
    data : pd.DataFrame
        see visualize_timeframes()
    ref_hour : int, optional
        see visualize_timeframes(), by default 0
    show : list, optional
        see visualize_timeframes(), by default ["median"]

    Returns
    -------
    plt.axes
        figure axes to draw multiple plots within a figure
    """
    dates = []
    i = 0
    date = data["Date"].min()
    while date <= data["Date"].max():
        dates.append(date)
        sequences = list(
            data.loc[data["Date"] == date, ["Pre_timediff", "Timediff"]].itertuples(
                index=False, name=None
            )
        )
        ax.broken_barh(
            sequences,
            (i - 0.4, 0.8),
            facecolor=data[data["Date"] == date]["Color"].tolist(),
        )
        i += 1
        date = (date + pd.DateOffset(days=1)).date()

    ax.set_xlim(0, 24)
    ax.set_xticks(np.arange(0, 24, 1))
    if i > 31:
        dates = [
            date.strftime("%Y-%m-%d") if date.weekday() == 0 else "" for date in dates
        ]
    else:
        dates = [date.strftime("%Y-%m-%d") for date in dates]
    ax.set_yticks(range(len(dates)), labels=dates)
    ax.invert_yaxis()

    ax.set_xticklabels(list(range(ref_hour, 24, 1)) + list(range(0, (ref_hour), 1)))

    ax.set_ylabel("date")
    ax.set_xlabel("hour")

    daily_data_start = data.groupby(data["Date"], as_index=False)[
        ["Pre_timediff"]
    ].min()
    daily_data_end = data.groupby(data["Date"], as_index=False)[["Post_timediff"]].max()
    if "median" in show:
        ax.axvline(
            x=daily_data_start["Pre_timediff"].median(), color="r", linestyle="-"
        )
        ax.axvline(x=daily_data_end["Post_timediff"].median(), color="r", linestyle="-")

    if "moving mean" in show:
        daily_data_start["Moving"] = (
            daily_data_start["Pre_timediff"].rolling(window=5).mean()
        )
        ax.plot(daily_data_start["Moving"], range(len(daily_data_start["Moving"])))
        daily_data_end["Moving"] = (
            daily_data_end["Post_timediff"].rolling(window=5).mean()
        )
        ax.plot(daily_data_end["Moving"], range(len(daily_data_end["Moving"])))

    return ax


def _plot_time_diffs(
    ax: plt.axes, data: pd.DataFrame, show: list = ["median"]
) -> plt.axes:
    """Plot aggregated time frames over day

    Parameters
    ----------
    ax : plt.axes
        figure axes to draw
    data : pd.DataFrame
        see visualize_timeframes()
    show : list, optional
        see visualize_timeframes(), by default ["median"]

    Returns
    -------
    plt.axes
        figure axes to draw multiple plots within a figure
    """
    data = data.sort_values(by="Color")
    dates = []
    i = 0
    date = data["Date"].min()
    while date <= data["Date"].max():
        dates.append(date)
        sequences = data.loc[data["Date"] == date, "Timediff"].values
        seqs = []
        if len(sequences) != 0:
            prev = 0
            for seq in sequences:
                seq = float(seq)
                seqs.append((prev, seq))
                prev += seq
        ax.broken_barh(
            seqs, (i - 0.4, 0.8), facecolor=data[data["Date"] == date]["Color"].tolist()
        )
        i += 1
        date = (date + pd.DateOffset(days=1)).date()

    if i > 31:
        dates = [
            date.strftime("%Y-%m-%d") if date.weekday() == 0 else "" for date in dates
        ]
    else:
        dates = [date.strftime("%Y-%m-%d") for date in dates]
    ax.set_yticks(range(len(dates)), labels=dates)
    ax.invert_yaxis()

    ax.set_ylabel("date")

    ax.set_xlabel("hour")

    daily_data = data.groupby(data["Date"], as_index=False)[["Timediff"]].sum()
    if "median" in show:
        ax.axvline(x=daily_data["Timediff"].median(), color="r", linestyle="-")

    if "moving mean" in show:
        daily_data["Moving"] = daily_data["Timediff"].rolling(window=5).mean()
        ax.plot(daily_data["Moving"], range(len(daily_data["Moving"])))

    return ax


def _add_color_legend(ax: plt.axes, color_mapping: dict = None) -> plt.axes:
    """Add color legend

    Parameters
    ----------
    ax : plt.axes
        figure axes to draw
    color_mapping : dict, optional
        see visualize_timeframes(), by default None

    Returns
    -------
    plt.axes
        figure axes to draw
    """
    if color_mapping is not None:
        column_names = color_mapping.keys().to_list()
        cat_field = [x for x in column_names if x != "Color"][0]
        handles = [Patch(facecolor=c) for c in color_mapping["Color"]]
        ax.legend(handles, color_mapping[cat_field])

    return ax


def visualize_timeframes(
    data: pd.DataFrame,
    mode: str = "combined",
    ref_hour: int = 0,
    show: list = [],
    color_mapping: dict = None,
    title: str = "",
    filepath: str = None,
    pdf: PdfPages = None,
):
    """Combine and/or save plots for timeframes

    If filepath (for a single PDF) or
    pdf (PdfPages, for multiple pages PDF) provided then save the plots,
    otherwise it plots directly without saving.

    Parameters
    ----------
    data : pd.DataFrame
        containing Start (datetime), End (datetime) and
        Duration (timedelta) columns
    mode : str, optional
        visualization modes:
        - "tracks" to plot time frames over day
        - "diffs" to plot aggregated time frames over day
        - "combined" to combine the previous two,
        by default "combined"
    ref_hour : int, optional
        reference hour, where the plot starts, by default 0
    show : list, optional
        central tendencies,
        - [], empty list - for none
        - ["median"] - for median
        - ["moving mean"] - for moving mean
        - ["median", "moving mean"] - for both,
        by default []
    color_mapping : dict, optional
        One key should contain the name of one of the dataframe columns
        along with all of the unique values as list,
        the second key should contain "Color" along with the different
        color codes as list (same length as the previous).
        If not defined (None) black color is used, by default None
    title : str, optional
        of the plot, by default ""
    filepath : str, optional
        save it into a single page PDF if defined, by default None
    pdf : PdfPages, optional
        save it into a multiple pages PDF if PdfPages provided, by default None
    """
    data = _adjust_for_plotting(
        data=data, ref_hour=ref_hour, color_mapping=color_mapping
    )

    cm = 1 / 2.54
    if mode == "tracks":
        fig, ax = plt.subplots(figsize=(29.7 * cm, 21 * cm))
        ax = _plot_time_tracks(ax, data, ref_hour=ref_hour, show=show)
        ax.set_title(title)
        ax = _add_color_legend(ax=ax, color_mapping=color_mapping)
    elif mode == "diffs":
        fig, ax = plt.subplots(figsize=(29.7 * cm, 21 * cm))
        ax = _plot_time_diffs(ax, data, show=show)
        ax.set_title(title)
        ax = _add_color_legend(ax=ax, color_mapping=color_mapping)
    elif mode == "combined":
        fig, ax = plt.subplots(
            figsize=(21 * cm, 29.7 * cm),
            ncols=2,
            nrows=1,
            gridspec_kw={"width_ratios": [3, 1]},
        )
        ax[0] = _plot_time_tracks(ax[0], data, ref_hour=ref_hour, show=show)
        ax[0].set_title(title)
        ax[0] = _add_color_legend(ax=ax[0], color_mapping=color_mapping)
        ax[1] = _plot_time_diffs(ax[1], data, show=show)
        ax[1].get_yaxis().set_visible(False)

    if pdf is not None:
        pdf.savefig()
    elif filepath is not None:
        plt.savefig(filepath, format="pdf")
    else:
        plt.show()


def visualize_timeframes_intervals(
    data: pd.DataFrame,
    date_intervals: dict,
    save_dir: str,
    filename_prefix: str = "",
    mode: str = "combined",
    ref_hour: int = 0,
    show: list = [],
    color_mapping: int = None,
):
    """Break up timeframes based on date intervals

    Parameters
    ----------
    data : pd.DataFrame
        containing Start (datetime), End (datetime) and
        Duration (timedelta) columns
    date_intervals : dict
        with interval name as key and list (0:from, 1:to),
        can be created automatically with split_date_intervals()
    save_dir : str
        path to saving directory
    filename_prefix : str, optional
        e.g. name of the dataset, by default ""
    mode : str, optional
        see visualize_timeframes(), by default "combined"
    ref_hour : int, optional
        see visualize_timeframes(), by default 0
    show : list, optional
        see visualize_timeframes(), by default []
    color_mapping : dict, optional
        see visualize_timeframes(), by default None
    """
    filename_prefix = filename_prefix + "_" + mode
    with PdfPages(save_dir + filename_prefix + ".pdf") as pdf:
        for interval_name in date_intervals.keys():
            data_subset = data[
                (
                    pd.to_datetime(data["Start"])
                    > pd.to_datetime(date_intervals[interval_name][0])
                    - pd.DateOffset(hours=ref_hour)
                )
                & (
                    pd.to_datetime(data["Start"])
                    < pd.to_datetime(date_intervals[interval_name][1])
                    - pd.DateOffset(hours=ref_hour)
                )
            ]
            if data_subset.shape[0] == 0:
                continue
            visualize_timeframes(
                data_subset,
                mode=mode,
                ref_hour=ref_hour,
                show=show,
                color_mapping=color_mapping,
                title=interval_name,
                pdf=pdf,
            )


def visualize_timeframes_ranges(
    data: pd.DataFrame,
    range_size: int,
    save_dir: str,
    filename_prefix: str = "",
    mode: str = "combined",
    ref_hour: int = 0,
    show: list = [],
    color_mapping: int = None,
):
    """Break up timeframes based on ranges

    Parameters
    ----------
    data : pd.DataFrame
        containing Start (datetime), End (datetime) and
        Duration (timedelta) columns
    range_size : int
        size of the chunks
    save_dir : str
        path to saving directory
    filename_prefix : str, optional
        e.g. name of the dataset, by default ""
    mode : str, optional
        see visualize_timeframes(), by default "combined"
    ref_hour : int, optional
        see visualize_timeframes(), by default 0
    show : list, optional
        see visualize_timeframes(), by default []
    color_mapping : dict, optional
        see visualize_timeframes(), by default None
    """
    filename_prefix = filename_prefix + "_" + mode
    with PdfPages(save_dir + filename_prefix + ".pdf") as pdf:
        for n in range(math.ceil(len(data) / range_size)):
            start = n * range_size
            end = start + range_size
            data_subset = data.iloc[start:end]
            visualize_timeframes(
                data_subset,
                mode=mode,
                ref_hour=ref_hour,
                show=show,
                color_mapping=color_mapping,
                title=str(start + 1) + "-" + str(end),
                pdf=pdf,
            )


def _plot_date_series(
    ax: plt.axes, data: pd.DataFrame, feature: str, connect_dots: bool = True
) -> plt.axes:
    """Plot quantitative and qualitative data over time

    Parameters
    ----------
    ax : plt.axes
        figure axes to draw
    data : pd.DataFrame
        containing the "Date" and the feature column
    feature : str
        name of the column
    connect_dots : bool, optional
        plot additional line graph if data are not qualitative,
        by default True

    Returns
    -------
    plt.axes
        figure axes to draw multiple plots within a figure
    """
    if not pd.api.types.is_integer_dtype(
        data[feature]
    ) and not pd.api.types.is_float_dtype(data[feature]):
        connect_dots = False
    if connect_dots:
        ax.plot(data["Date"], data[feature])
    ax.scatter(data["Date"], data[feature])
    ax.set_ylabel(feature)
    # ax.set_xlabel("Date")
    ax.set_xticks(data[data[feature].notna()]["Date"])
    ax.tick_params(axis="x", rotation=45, labelsize=7)
    return ax


def visualize_date_series(
    data: pd.DataFrame,
    n_rows: int = 1,
    n_columns: int = 1,
    features: list = None,
    filepath: str = None,
    pdf: PdfPages = None,
    title: str = "",
):
    """Combine and/or save plots for time series

    If filepath (for a single PDF) or
    pdf (PdfPages, for multiple pages PDF) provided then save the plots,
    otherwise it plots directly without saving.

    Currently row numbers should be bigger or equal than column number,
    the layout is not checked.

    Parameters
    ----------
    data : pd.DataFrame
        containing the "Date" and the feature column
    n_rows : int, optional
        number of rows, by default 1
    n_columns : int, optional
        number of columns, by default 1
    features : list, optional
        names of the columns, if None all of the column names are used
        expect "Date", by default None
    filepath : str, optional
        save it into a single page PDF if defined, by default None
    pdf : PdfPages, optional
        save it into a multiple pages PDF if PdfPages provided, by default None
    title : str, optional
        of the plot, by default ""
    """
    cm = 1 / 2.54
    fig, ax = plt.subplots(nrows=n_rows, ncols=n_columns, figsize=(29.7 * cm, 21 * cm))
    ax = np.atleast_2d(ax)
    r = 0
    c = 0
    if features is None:
        features = data.columns.to_list()
    for feature in features:
        if feature == "Date":
            continue
        if feature == "Time":
            continue
        # print(feature+"; column: "+str(c)+" row: "+str(r))
        ax[r, c] = _plot_date_series(ax[r, c], data, feature)
        c = c + 1
        if c > (n_columns - 1):
            c = 0
            r = r + 1

    # do not show empty plots
    for row in range(r, n_rows):
        for column in range(c, n_columns):
            # print("- empty -; column: "+str(c)+" row: "+str(r))
            ax[row, column].axis("off")

    plt.subplots_adjust(
        left=0.07, bottom=0.07, right=0.97, top=0.95, wspace=0.6, hspace=0.6
    )
    fig.suptitle(title)
    if pdf is not None:
        pdf.savefig()
    elif filepath is not None:
        plt.savefig(filepath, format="pdf")
    else:
        plt.show()


def visualize_date_series_intervals(
    data: pd.DataFrame,
    date_intervals: dict,
    save_dir: str,
    filename_prefix: str = "",
    n_rows: int = 1,
    n_columns: int = 1,
    features: list = None,
):
    """Break up timeframes based on date intervals

    Parameters
    ----------
    data : pd.DataFrame
        containing the "Date" and the feature column
    date_intervals : dict
        with interval name as key and list (0:from, 1:to),
        can be created automatically with split_date_intervals()
    save_dir : str
        path to saving directory
    filename_prefix : str, optional
        e.g. name of the dataset, by default ""
    n_rows : int, optional
        number of rows, by default 1
    n_columns : int, optional
        number of columns, by default 1
    features : list, optional
        names of the columns, by default None
    """
    with PdfPages(save_dir + filename_prefix + ".pdf") as pdf:
        for interval_name in date_intervals.keys():
            data_subset = data[
                (
                    pd.to_datetime(data["Date"])
                    > pd.to_datetime(date_intervals[interval_name][0])
                )
                & (
                    pd.to_datetime(data["Date"])
                    < pd.to_datetime(date_intervals[interval_name][1])
                )
            ]
            if data_subset.shape[0] == 0:
                continue
            visualize_date_series(
                data_subset,
                n_rows=n_rows,
                n_columns=n_columns,
                features=features,
                filepath=None,
                pdf=pdf,
                title=interval_name,
            )


def visualize_date_series_ranges(
    data: pd.DataFrame,
    range_size: int,
    save_dir: str,
    filename_prefix: str = "",
    n_rows: int = 1,
    n_columns: int = 1,
    features: list = None,
):
    """Break up timeframes based on ranges

    Parameters
    ----------
    data : pd.DataFrame
        containing the "Date" and the feature column
    range_size : int
        size of the chunks
    save_dir : str
        path to saving directory
    filename_prefix : str, optional
        e.g. name of the dataset, by default ""
    n_rows : int, optional
        number of rows, by default 1
    n_columns : int, optional
        number of columns, by default 1
    features : list, optional
        names of the columns, by default None
    """
    with PdfPages(save_dir + filename_prefix + ".pdf") as pdf:
        for n in range(math.ceil(len(data) / range_size)):
            start = n * range_size
            end = start + range_size
            data_subset = data.iloc[start:end]
            visualize_date_series(
                data_subset,
                n_rows=n_rows,
                n_columns=n_columns,
                features=features,
                filepath=None,
                pdf=pdf,
                title=str(start + 1) + "-" + str(end),
            )

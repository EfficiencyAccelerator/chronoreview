"""chronoreview package wizard"""

import chronoreview.data
import chronoreview.plots
import chronoreview.dialogs

import os
from pathlib import Path

try:
    import tkinter as tk
except ImportError:
    print("Please install Tkinter to use GUI. Examples:")
    print("Debian/Ubuntu: sudo apt-get install python3-tk")
    print("Fedora/RHEL: sudo dnf install python3-tkinter")
    print("MacOS (Homebrew): brew install python-tk")
    raise ImportError("Tkinter is not installed.")


def main():
    """Ask files and input from the user via dialogs

    Raises
    ------
    ValueError
        if no data file was selected
    ValueError
        if color file does not contain color column
    ValueError
        if color file does not contain the necessary additional column
        or it contains more
    ValueError
        if no saving directory was chosen
    ValueError
        if no saving directory was chosen
    TypeError
        if not the right columns are presented
    """
    filepath = chronoreview.dialogs.select_file("data")
    if not filepath:
        raise ValueError("No file selected. Run again to select a file.")
    print("Data file: " + filepath)
    title = Path(filepath).stem
    data = chronoreview.data.read_file(filepath)

    columns = data.columns.to_list()

    if ("Start" in columns and "End" in columns) or (
        "Start_time" in columns and "End_time" in columns
    ):
        """Time frames
        """
        filepath_colors = chronoreview.dialogs.select_file("color mapping")
        if not filepath_colors:
            color_mapping = None
        else:
            print("Color mapping file: " + filepath_colors)
            color_mapping = chronoreview.data.read_file(filepath_colors)
            columns_color = color_mapping.columns.to_list()
            if "Color" not in columns_color:
                raise ValueError("Missing Color column!")
            columns_color.remove("Color")
            if "Date" in columns_color:
                columns_color.remove("Date")
            if "Start" in columns_color:
                columns_color.remove("Start")
            if "End" in columns_color:
                columns_color.remove("End")
            ref_column = [x for x in columns_color if x in columns]
            if len(ref_column) != 1:
                raise ValueError(
                    "Missing addition column or there are more than one column for the data. Column name can not be Date, Start and End."
                )
            color_mapping = color_mapping[["Color", ref_column[0]]]

        modes = {
            "tracks": "time frames over day",
            "diffs": "aggregated time frames over day",
            "combined": "combine both",
        }

        # check if it is timestamp
        timestamp_unit = None
        if "Start" in columns and data["Start"].dtype.kind == "i":
            timestamp_unit = ["D", "s", "ms", "us", "ns"]

        root = tk.Tk()
        root.withdraw()
        options = chronoreview.dialogs.OptionsDialog(
            root, title=title, modes=modes, timestamp_unit=timestamp_unit
        )
        print("Title: " + options.title)

        if timestamp_unit is not None:
            data = chronoreview.data.convert_timestamps(
                data, tz=options.tz, tdunit=options.tdunit
            )

        data = chronoreview.data.adjust_times(data)

        save_dir = chronoreview.dialogs.select_directory() + os.sep
        if not dir:
            raise ValueError("Missing directory. Please try again.")
        print("Save directory: " + save_dir)

        if options.splitting_option == "No":
            chronoreview.plots.visualize_timeframes(
                data=data,
                filepath=save_dir + options.title + ".pdf",
                mode=options.mode,
                ref_hour=options.ref_hour,
                color_mapping=color_mapping,
            )
        elif options.splitting_option == "number":
            chronoreview.plots.visualize_timeframes_ranges(
                data=data,
                range_size=options.range_size,
                save_dir=save_dir,
                filename_prefix=options.title,
                mode=options.mode,
                ref_hour=options.ref_hour,
                color_mapping=color_mapping,
            )
        else:
            date_intervals = chronoreview.plots.split_date_intervals(
                data["Start"], interval=options.splitting_option
            )
            chronoreview.plots.visualize_timeframes_intervals(
                data=data,
                date_intervals=date_intervals,
                save_dir=save_dir,
                filename_prefix=options.title,
                mode=options.mode,
                ref_hour=options.ref_hour,
                color_mapping=color_mapping,
            )
        data.to_excel(save_dir + options.title + ".xlsx", index=False)

    elif "Date" in columns:
        """Time series
        """
        columns.remove("Date")

        root = tk.Tk()
        root.withdraw()
        options = chronoreview.dialogs.OptionsDialog(root, title=title, columns=columns)
        print("Title: " + options.title)

        save_dir = chronoreview.dialogs.select_directory() + os.sep
        if not dir:
            raise ValueError("Missing directory. Please try again.")
        print("Save directory: " + save_dir)

        if options.splitting_option == "No":
            chronoreview.plots.visualize_date_series(
                data=data,
                filepath=save_dir + options.title + ".pdf",
                n_rows=options.n_rows,
                n_columns=options.n_columns,
                features=options.features,
            )
        elif options.splitting_option == "number":
            chronoreview.plots.visualize_date_series_ranges(
                data=data,
                range_size=options.range_size,
                save_dir=save_dir,
                filename_prefix=options.title,
                n_rows=options.n_rows,
                n_columns=options.n_columns,
                features=options.features,
            )
        else:
            date_intervals = chronoreview.plots.split_date_intervals(
                data["Date"], interval=options.splitting_option
            )
            chronoreview.plots.visualize_date_series_intervals(
                data=data,
                date_intervals=date_intervals,
                save_dir=save_dir,
                filename_prefix=options.title,
                n_rows=options.n_rows,
                n_columns=options.n_columns,
                features=options.features,
            )

    else:
        raise TypeError("Missing columns, see requirements in the manual.")


if __name__ == "__main__":
    main()

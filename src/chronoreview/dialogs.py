"""chronoreview package dialogs module

Needed only when used with GUI (__main__).
"""

import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox


def select_file(file_title: str = "data") -> str:
    """Select file

    Parameters
    ----------
    file_title : str, optional
        specify which file you need, by default "data"

    Returns
    -------
    str
        file path or None if not selected
    """
    root = tk.Tk()
    root.withdraw()
    filepath = filedialog.askopenfilename(
        title="Select the " + file_title + " file",
        filetypes=[
            # ("All files", "*.*"),
            (
                "All supported files",
                ("*.xlsx", "*.xls", "*.ods", "*.ics", "*.csv", "*.tsv", "*.txt"),
            ),
            ("Spread sheet files", ("*.xlsx", "*.xls", "*.ods")),
            ("Calender event files", "*.ics"),
            ("Comma-separated values files", "*.csv"),
            ("Tab-separated values files", "*.tsv"),
            ("Text files", "*.txt"),
        ],
    )
    root.destroy()
    return filepath


def select_directory() -> str:
    """_summary_

    Returns
    -------
    str
        directory path or None if not selected
    """
    root = tk.Tk()
    root.withdraw()
    dir = filedialog.askdirectory()
    root.destroy()
    return dir


class OptionsDialog(tk.Toplevel):
    """Options selections

    Parameters
    ----------
    tk : module
        Tkinter GUI

    Attributes
    ----------
    title: str
        e.g. name of the dataset
    columns: list, optional
        to choose for the time series, by default None
    modes: dict, optional
        for timeframes, by default None
    timestamp_unit: list, optional
        units for timeframes, by default None

    Methods
    -------
    __init__(title: str, columns: list = None, modes: dict = None, timestamp_unit: list = None)
        create dialog
    _on_radio_change()
        handle number field
    _on_ok()
        check inputs, show errors and return chosen options    
    """
    def __init__(
        self,
        parent,
        title: str,
        columns: list = None,
        modes: dict = None,
        timestamp_unit: list = None,
    ):
        super().__init__(parent)
        self.result = None
        self.title = title
        self.columns = columns
        self.modes = modes
        self.timestamp_unit = timestamp_unit

        if self.columns is not None:
            tk.Label(self, text="Select columns:").pack()
            self.lb = tk.Listbox(self, selectmode="extended", height=4)
            self.lb.pack()
            for column in self.columns:
                self.lb.insert("end", column)
            # select first
            self.lb.select_set(0)
            #            # select all
            #            for i in range(len(self.columns)):
            #                self.lb.select_set(i)

            tk.Label(self, text="Row number:").pack()
            self.nr = tk.Entry(self)
            self.nr.pack()
            self.nr.insert(0, "1")

            tk.Label(self, text="Column number:").pack()
            self.nc = tk.Entry(self)
            self.nc.pack()
            self.nc.insert(0, "1")

        if self.timestamp_unit is not None:
            self.timestamp_var = tk.StringVar(value="ms")
            tk.Label(self, text="Timestamp:").pack(anchor="w")
            self.m = tk.Frame(self)
            self.m.pack(anchor="w", pady=(2, 6))
            for unit in self.timestamp_unit:
                tk.Radiobutton(
                    self.m,
                    text=unit,
                    variable=self.timestamp_var,
                    value=unit,
                    command=self._on_radio_change,
                ).pack(side="left", padx=6)

            tk.Label(self, text="Time zone:").pack()
            self.tz_var = tk.Entry(self)
            self.tz_var.pack()
            self.tz_var.insert(0, "UTC")

        if self.modes is not None:
            self.mode_var = tk.StringVar(value="combined")
            tk.Label(self, text="Plot:").pack(anchor="w")
            self.m = tk.Frame(self)
            self.m.pack(anchor="w", pady=(2, 6))
            for k, v in self.modes.items():
                tk.Radiobutton(
                    self.m,
                    text=v,
                    variable=self.mode_var,
                    value=k,
                    command=self._on_radio_change,
                ).pack(side="left", padx=6)

            tk.Label(self, text="Reference hour:").pack()
            self.rh = tk.Entry(self)
            self.rh.pack()
            self.rh.insert(0, "0")

        tk.Label(self, text="Title:").pack()
        self.t = tk.Entry(self)
        self.t.pack()
        self.t.insert(0, self.title)

        self.split_var = tk.StringVar(value="quarter year")
        tk.Label(self, text="Split data:").pack(anchor="w", pady=(0, 4))

        sp1 = tk.Frame(self)
        sp1.pack(anchor="w", pady=(0, 6))
        tk.Radiobutton(
            sp1,
            text="No",
            variable=self.split_var,
            value="No",
            command=self._on_radio_change,
        ).pack(side="left")

        tk.Label(self, text="   by intervals:").pack(anchor="w")
        sp2 = tk.Frame(self)
        sp2.pack(anchor="w", pady=(2, 6))
        for interval in ("year", "half year", "quarter year"):
            tk.Radiobutton(
                sp2,
                text=interval + "ly",
                variable=self.split_var,
                value=interval,
                command=self._on_radio_change,
            ).pack(side="left", padx=6)

        sp3 = tk.Frame(self)
        sp3.pack(anchor="w", pady=(2, 6))
        for interval in ("month", "week"):
            tk.Radiobutton(
                sp3,
                text=interval + "ly",
                variable=self.split_var,
                value=interval,
                command=self._on_radio_change,
            ).pack(side="left", padx=6)

        sp4 = tk.Frame(self)
        sp4.pack(anchor="w", pady=(2, 6))
        tk.Label(sp4, text="   by number:").pack(side="left")
        tk.Radiobutton(
            sp4,
            text="after each",
            variable=self.split_var,
            value="number",
            command=self._on_radio_change,
        ).pack(side="left", padx=6)
        self.rsize = tk.Entry(sp4, width=8, state="disabled")
        self.rsize.pack(side="left")

        tk.Button(self, text="OK", command=self._on_ok).pack(pady=5)

        self.grab_set()
        self._on_radio_change()
        parent.wait_window(self)

    def _on_radio_change(self):
        if self.split_var.get() == "number":
            self.rsize.config(state="normal")
        else:
            self.rsize.delete(0, "end")
            self.rsize.config(state="disabled")

    def _on_ok(self):
        if self.columns is not None:
            if not self.lb.curselection():
                messagebox.showerror("Error", "Select at least one item")
                return

            try:
                self.n_rows = int(self.nr.get())
                self.n_columns = int(self.nc.get())
            except ValueError:
                messagebox.showerror(
                    "Error", "Enter valid integers for rows and columns"
                )
                return
            self.features = [self.columns[i] for i in self.lb.curselection()]

        if self.timestamp_unit is not None:
            self.tdunit = self.timestamp_var.get()
            self.tz = self.tz_var.get()

        if self.modes is not None:
            try:
                self.ref_hour = int(self.rh.get())
            except ValueError:
                messagebox.showerror("Error", "Enter valid hour number (0-23)")
                return
            if self.ref_hour > 23:
                messagebox.showerror("Error", "Enter valid hour number (0-23)")
                return
            self.mode = self.mode_var.get()

        self.splitting_option = self.split_var.get()
        if not self.splitting_option:
            messagebox.showerror("Error", "Select an option for splitting")
            return
        if self.splitting_option == "number":
            self.range_size = self.rsize.get().strip()
            if not self.range_size:
                messagebox.showerror("Error", "Enter a number for 'after each'")
                return
            try:
                self.range_size = int(self.range_size)
            except ValueError:
                messagebox.showerror("Error", "'after each' must be an integer")
                return
        else:
            self.range_size = None

        self.title = self.t.get()

        self.destroy()

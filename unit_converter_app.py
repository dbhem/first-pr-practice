"""A touch-friendly Unit Converter desktop app.

Runs on Windows (and anywhere else Python + tkinter is available). tkinter
ships with the standard Python installer on Windows, so there is nothing extra
to install on a laptop or Surface tablet.

Run it with:

    python unit_converter_app.py

The layout uses large fonts and big buttons so it works well with touch as
well as a mouse and keyboard.
"""

import tkinter as tk
from tkinter import ttk

import unit_converter


# Sizing tuned to be comfortable to tap with a finger on a Surface tablet.
BASE_FONT = ("Segoe UI", 16)
BIG_FONT = ("Segoe UI", 22, "bold")
RESULT_FONT = ("Segoe UI", 28, "bold")
PAD = 12


class ConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Unit Converter")
        self.minsize(480, 480)
        self.configure(padx=PAD, pady=PAD)

        # Make widgets scale nicely when the window is resized / rotated.
        self.columnconfigure(0, weight=1)

        self._build_styles()
        self._build_widgets()
        self._on_category_change()

    def _build_styles(self):
        style = ttk.Style(self)
        # "clam" is available on all platforms and respects our font sizes.
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=BASE_FONT, padding=PAD)
        style.configure("TLabel", font=BASE_FONT)
        style.configure("TCombobox", font=BASE_FONT, padding=8)
        style.configure("Big.TButton", font=BIG_FONT, padding=PAD)

    def _build_widgets(self):
        row = 0

        title = ttk.Label(self, text="Unit Converter", font=BIG_FONT)
        title.grid(row=row, column=0, sticky="w", pady=(0, PAD))
        row += 1

        # Category selector.
        ttk.Label(self, text="Category").grid(row=row, column=0, sticky="w")
        row += 1
        self.category_var = tk.StringVar(value=unit_converter.categories()[0])
        self.category_box = ttk.Combobox(
            self,
            textvariable=self.category_var,
            values=unit_converter.categories(),
            state="readonly",
            font=BASE_FONT,
        )
        self.category_box.grid(row=row, column=0, sticky="ew", pady=(0, PAD))
        self.category_box.bind("<<ComboboxSelected>>", lambda e: self._on_category_change())
        row += 1

        # Value entry.
        ttk.Label(self, text="Value").grid(row=row, column=0, sticky="w")
        row += 1
        self.value_var = tk.StringVar(value="0")
        self.value_entry = ttk.Entry(self, textvariable=self.value_var, font=BIG_FONT)
        self.value_entry.grid(row=row, column=0, sticky="ew", pady=(0, PAD))
        self.value_var.trace_add("write", lambda *a: self._update_result())
        row += 1

        # From / To unit selectors, side by side.
        units_frame = ttk.Frame(self)
        units_frame.grid(row=row, column=0, sticky="ew", pady=(0, PAD))
        units_frame.columnconfigure(0, weight=1)
        units_frame.columnconfigure(2, weight=1)

        ttk.Label(units_frame, text="From").grid(row=0, column=0, sticky="w")
        ttk.Label(units_frame, text="To").grid(row=0, column=2, sticky="w")

        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()
        self.from_box = ttk.Combobox(
            units_frame, textvariable=self.from_var, state="readonly", font=BASE_FONT
        )
        self.to_box = ttk.Combobox(
            units_frame, textvariable=self.to_var, state="readonly", font=BASE_FONT
        )
        self.from_box.grid(row=1, column=0, sticky="ew")
        self.to_box.grid(row=1, column=2, sticky="ew")
        self.from_box.bind("<<ComboboxSelected>>", lambda e: self._update_result())
        self.to_box.bind("<<ComboboxSelected>>", lambda e: self._update_result())

        swap_btn = ttk.Button(units_frame, text="⇄", width=3, command=self._swap_units)
        swap_btn.grid(row=1, column=1, padx=8)
        row += 1

        # Result display.
        self.result_var = tk.StringVar(value="")
        result_label = ttk.Label(
            self, textvariable=self.result_var, font=RESULT_FONT, anchor="center"
        )
        result_label.grid(row=row, column=0, sticky="ew", pady=PAD)
        row += 1

    def _on_category_change(self):
        """Refresh the unit dropdowns to match the selected category."""
        units = unit_converter.units_for(self.category_var.get())
        self.from_box["values"] = units
        self.to_box["values"] = units
        self.from_var.set(units[0])
        # Default "to" to a different unit than "from" when possible.
        self.to_var.set(units[1] if len(units) > 1 else units[0])
        self._update_result()

    def _swap_units(self):
        self.from_var.set(self.to_var.get() or self.from_var.get())
        old_from = self.from_box.get()
        self.to_var.set(old_from)
        self._update_result()

    def _update_result(self):
        raw = self.value_var.get().strip()
        if raw in ("", "-", "+", ".", "-.", "+."):
            self.result_var.set("")
            return
        try:
            value = float(raw)
        except ValueError:
            self.result_var.set("Enter a number")
            return

        try:
            result = unit_converter.convert(
                value, self.from_var.get(), self.to_var.get(), self.category_var.get()
            )
        except ValueError:
            self.result_var.set("")
            return

        self.result_var.set(f"{self._format(result)} {self.to_var.get()}")

    @staticmethod
    def _format(number):
        """Format a result without trailing zeros, but keep it readable."""
        rounded = round(number, 6)
        if rounded == int(rounded):
            return str(int(rounded))
        return f"{rounded:g}"


def main():
    ConverterApp().mainloop()


if __name__ == "__main__":
    main()

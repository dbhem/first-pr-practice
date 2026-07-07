# first-pr-practice

A tiny practice project for learning the GitHub pull request workflow.

## Unit Converter app

A touch-friendly desktop **Unit Converter** you can run on a laptop or a
Microsoft Surface tablet. It converts temperature, length, weight, and volume,
with large buttons and text so it works well with touch as well as a mouse.

```bash
python unit_converter_app.py
```

It uses Python's built-in `tkinter`, which ships with the standard Python
installer on Windows — so there is nothing extra to install. Type a value, pick
the units, and the result updates as you go. The `⇄` button swaps the two units.

The conversion math lives in `unit_converter.py` (no GUI, easy to test), and the
window is built in `unit_converter_app.py`.

```python
from unit_converter import convert

convert(100, "Celsius", "Fahrenheit", "Temperature")  # 212
convert(1, "Miles", "Kilometers", "Length")           # 1.609344
convert(1, "Gallons", "Liters", "Volume")             # 3.785411784
```

## Temperature functions

`convert_temperature.py` provides two standalone functions:

- `convert_celsius_to_fahrenheit()` — converts degrees Celsius to Fahrenheit
- `convert_fahrenheit_to_celsius()` — converts degrees Fahrenheit to Celsius

```python
from convert_temperature import convert_celsius_to_fahrenheit, convert_fahrenheit_to_celsius

convert_celsius_to_fahrenheit(100)   # 212
convert_fahrenheit_to_celsius(32)    # 0
```

## Running tests

```bash
python tests/run_tests.py            # temperature functions
python tests/test_unit_converter.py  # unit converter
```

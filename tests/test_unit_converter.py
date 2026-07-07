import sys
from pathlib import Path

# Add parent directory to path so we can import unit_converter
sys.path.insert(0, str(Path(__file__).parent.parent))

from unit_converter import convert, units_for, categories

failures = 0


def assert_close(name, expected, actual, tol=1e-6):
    global failures
    if abs(expected - actual) < tol:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name} (expected {expected}, got {actual})")
        failures += 1


# Temperature
assert_close("boiling C to F", 212, convert(100, "Celsius", "Fahrenheit", "Temperature"))
assert_close("freezing F to C", 0, convert(32, "Fahrenheit", "Celsius", "Temperature"))
assert_close("parity point", -40, convert(-40, "Fahrenheit", "Celsius", "Temperature"))
assert_close("0 C to Kelvin", 273.15, convert(0, "Celsius", "Kelvin", "Temperature"))
assert_close("absolute zero K to C", -273.15, convert(0, "Kelvin", "Celsius", "Temperature"))
assert_close("same unit no change", 37, convert(37, "Celsius", "Celsius", "Temperature"))

# Length
assert_close("1 km to m", 1000, convert(1, "Kilometers", "Meters", "Length"))
assert_close("1 mile to km", 1.609344, convert(1, "Miles", "Kilometers", "Length"))
assert_close("12 inches to feet", 1, convert(12, "Inches", "Feet", "Length"))
assert_close("100 cm to m", 1, convert(100, "Centimeters", "Meters", "Length"))

# Weight
assert_close("1 kg to g", 1000, convert(1, "Kilograms", "Grams", "Weight"))
assert_close("16 oz to lb", 1, convert(16, "Ounces", "Pounds", "Weight"))
assert_close("1 stone to lb", 14, convert(1, "Stone", "Pounds", "Weight"))

# Volume
assert_close("1 gallon to liters", 3.785411784, convert(1, "Gallons", "Liters", "Volume"))
assert_close("1 liter to ml", 1000, convert(1, "Liters", "Milliliters", "Volume"))
assert_close("2 cups to pints", 1, convert(2, "Cups", "Pints", "Volume"))

# Round-trip sanity: converting there and back returns the original value.
there = convert(5, "Feet", "Meters", "Length")
back = convert(there, "Meters", "Feet", "Length")
assert_close("length round trip", 5, back)


def assert_true(name, condition):
    global failures
    if condition:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}")
        failures += 1


# Metadata helpers
assert_true("categories includes Temperature", "Temperature" in categories())
assert_true("categories includes Length", "Length" in categories())
assert_true("temperature has 3 units", len(units_for("Temperature")) == 3)
assert_true("length units non-empty", len(units_for("Length")) > 0)


if failures > 0:
    print(f"\n{failures} test(s) failed.")
    sys.exit(1)
print("\nAll tests passed.")

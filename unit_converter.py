"""Pure unit-conversion logic (no GUI).

This module has no external dependencies so it can be imported and tested on
its own. The GUI in ``unit_converter_app.py`` builds on top of it.

Each category converts through a common base unit:

- Linear units (length, weight, volume) store a factor relative to the base
  unit, so ``value_in_base = value * factor``.
- Temperature is handled separately because it needs offsets, not just
  multiplication.
"""

# Linear categories: unit name -> factor to convert that unit into the base unit.
# For example, 1 kilometer = 1000 meters, so "Kilometers" has a factor of 1000.
LINEAR_CATEGORIES = {
    "Length": {
        "base": "Meters",
        "units": {
            "Millimeters": 0.001,
            "Centimeters": 0.01,
            "Meters": 1.0,
            "Kilometers": 1000.0,
            "Inches": 0.0254,
            "Feet": 0.3048,
            "Yards": 0.9144,
            "Miles": 1609.344,
        },
    },
    "Weight": {
        "base": "Grams",
        "units": {
            "Milligrams": 0.001,
            "Grams": 1.0,
            "Kilograms": 1000.0,
            "Ounces": 28.349523125,
            "Pounds": 453.59237,
            "Stone": 6350.29318,
        },
    },
    "Volume": {
        "base": "Liters",
        "units": {
            "Milliliters": 0.001,
            "Liters": 1.0,
            "Teaspoons": 0.00492892159375,
            "Tablespoons": 0.01478676478125,
            "Cups": 0.2365882365,
            "Fluid ounces": 0.0295735295625,
            "Pints": 0.473176473,
            "Quarts": 0.946352946,
            "Gallons": 3.785411784,
        },
    },
}

TEMPERATURE_UNITS = ["Celsius", "Fahrenheit", "Kelvin"]


def convert_temperature(value, from_unit, to_unit):
    """Convert a temperature between Celsius, Fahrenheit, and Kelvin."""
    # First convert the input into Celsius (our base), then out to the target.
    if from_unit == "Celsius":
        celsius = value
    elif from_unit == "Fahrenheit":
        celsius = (value - 32) * 5 / 9
    elif from_unit == "Kelvin":
        celsius = value - 273.15
    else:
        raise ValueError(f"Unknown temperature unit: {from_unit}")

    if to_unit == "Celsius":
        return celsius
    if to_unit == "Fahrenheit":
        return (celsius * 9 / 5) + 32
    if to_unit == "Kelvin":
        return celsius + 273.15
    raise ValueError(f"Unknown temperature unit: {to_unit}")


def convert_linear(value, from_unit, to_unit, category):
    """Convert a value within a linear category (Length, Weight, Volume)."""
    if category not in LINEAR_CATEGORIES:
        raise ValueError(f"Unknown category: {category}")
    units = LINEAR_CATEGORIES[category]["units"]
    if from_unit not in units:
        raise ValueError(f"Unknown {category} unit: {from_unit}")
    if to_unit not in units:
        raise ValueError(f"Unknown {category} unit: {to_unit}")
    value_in_base = value * units[from_unit]
    return value_in_base / units[to_unit]


def convert(value, from_unit, to_unit, category):
    """Convert ``value`` from ``from_unit`` to ``to_unit`` within ``category``.

    This is the single entry point the GUI uses. It routes to the temperature
    or linear helper depending on the category.
    """
    if category == "Temperature":
        return convert_temperature(value, from_unit, to_unit)
    return convert_linear(value, from_unit, to_unit, category)


def units_for(category):
    """Return the list of unit names available in a category."""
    if category == "Temperature":
        return list(TEMPERATURE_UNITS)
    return list(LINEAR_CATEGORIES[category]["units"].keys())


def categories():
    """Return all available conversion categories."""
    return ["Temperature"] + list(LINEAR_CATEGORIES.keys())

import sys
from pathlib import Path

# Add parent directory to path so we can import convert_temperature
sys.path.insert(0, str(Path(__file__).parent.parent))

from convert_temperature import convert_celsius_to_fahrenheit, convert_fahrenheit_to_celsius

failures = 0


def assert_equal(name, expected, actual):
    global failures
    if abs(expected - actual) < 1e-9:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name} (expected {expected}, got {actual})")
        failures += 1


assert_equal("boiling point C to F", 212, convert_celsius_to_fahrenheit(100))
assert_equal("freezing point C to F", 32, convert_celsius_to_fahrenheit(0))
assert_equal("body temp C to F", 98.6, convert_celsius_to_fahrenheit(37))
assert_equal("freezing point F to C", 0, convert_fahrenheit_to_celsius(32))
assert_equal("boiling point F to C", 100, convert_fahrenheit_to_celsius(212))
assert_equal("parity point", -40, convert_fahrenheit_to_celsius(-40))

if failures > 0:
    print(f"\n{failures} test(s) failed.")
    sys.exit(1)

print("\nAll tests passed.")

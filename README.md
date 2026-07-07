# first-pr-practice

A tiny practice project for learning the GitHub pull request workflow.

## What's here

`Convert-Temperature.ps1` provides two functions for temperature conversion:

- `Convert-CelsiusToFahrenheit` — converts degrees Celsius to Fahrenheit
- `Convert-FahrenheitToCelsius` — converts degrees Fahrenheit to Celsius

## Usage

```powershell
. .\Convert-Temperature.ps1
Convert-CelsiusToFahrenheit -Celsius 100   # 212
Convert-FahrenheitToCelsius -Fahrenheit 32 # 0
```

## Running tests

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tests\run-tests.ps1
```

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\Convert-Temperature.ps1')

$failures = 0

function Assert-Equal {
    param(
        [string]$Name,
        [double]$Expected,
        [double]$Actual
    )
    if ([math]::Abs($Expected - $Actual) -lt 1e-9) {
        Write-Host "PASS: $Name"
    } else {
        Write-Host "FAIL: $Name (expected $Expected, got $Actual)"
        $script:failures++
    }
}

Assert-Equal 'boiling point C to F'  212  (Convert-CelsiusToFahrenheit -Celsius 100)
Assert-Equal 'freezing point C to F' 32   (Convert-CelsiusToFahrenheit -Celsius 0)
Assert-Equal 'body temp C to F'      98.6 (Convert-CelsiusToFahrenheit -Celsius 37)
Assert-Equal 'freezing point F to C' 0    (Convert-FahrenheitToCelsius -Fahrenheit 32)
Assert-Equal 'boiling point F to C'  100  (Convert-FahrenheitToCelsius -Fahrenheit 212)
Assert-Equal 'parity point'          -40  (Convert-FahrenheitToCelsius -Fahrenheit -40)

if ($failures -gt 0) {
    Write-Host "$failures test(s) failed."
    exit 1
}
Write-Host 'All tests passed.'

function Convert-CelsiusToFahrenheit {
    param(
        [Parameter(Mandatory)]
        [double]$Celsius
    )
    return ($Celsius * 9 / 5) + 32
}

function Convert-FahrenheitToCelsius {
    param(
        [Parameter(Mandatory)]
        [double]$Fahrenheit
    )
    return ($Fahrenheit - 32) * 5 / 9
}

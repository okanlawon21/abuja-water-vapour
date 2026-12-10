# Water vapour pressure at the surface in Abuja, 2015 to 2024

This repository extends the analysis of my final-year project in Industrial Physics at Covenant University. The script calculates the water vapour pressure at the surface in Abuja for every day of ten years, compares it with the MERRA-2 reanalysis and tests both records for a trend.

## What the script does

1. Reads ten years of daily weather data for Abuja (3,653 days) and counts the sources listed for each day.
2. Calculates the water vapour pressure for each day from temperature, relative humidity and pressure, with the formulas of Recommendation ITU-R P.453-14.
3. Gives the monthly mean for every year and the ten-year mean for each calendar month.
4. Fits a linear model of the formula and compares it with the formula day by day, then checks the logarithmic form of the formula.
5. Compares the daily and monthly values with MERRA-2, and tests the daily method on MERRA-2's own fields.
6. Fits a line to the yearly means of both records and of their difference, also with each year left out in turn, splits the rise into a temperature part and a relative-humidity part, and tests the difference for a step at 2022, when the sources of this record changed.
7. Calculates the radio refractivity of the air at the surface for each month.
8. Gives the mean daily solar energy for each month.

## Results

### The seasons

| Water vapour pressure | hPa |
|---|---|
| Ten-year mean for January | 13.3 |
| Ten-year mean for May | 28.1 |
| Lowest of the 120 monthly means (January 2016) | 9.3 |
| Highest of the 120 monthly means (May 2024) | 29.8 |

![Ten-year monthly means of temperature, relative humidity and water vapour pressure in Abuja](yearly_cycle.png)

*Figure 1. Ten-year mean temperature (°C), relative humidity (%) and water vapour pressure (hPa) for each calendar month in Abuja, 2015 to 2024.*

May has the highest ten-year mean and is the highest month in 7 of the 10 years. From May to October the monthly means stay between 26.7 and 28.1 hPa, while relative humidity climbs from 75% in May to 85% in August. The climb comes from cooling, not from more water vapour: August is 3.0 °C cooler than May, and August's mean vapour pressure at May's mean temperature would give a relative humidity of 71%.

### Radio refractivity

| Ten-year monthly mean (N-units) | January | May |
|---|---|---|
| Surface refractivity | 305 | 365 |
| Wet term | 58 | 123 |
| Dry term | 247 | 241 |

The wet term, which depends on water vapour, doubles from January to May and carries the whole seasonal change in refractivity; the dry term falls by 6 N-units.

### Solar energy

Mean daily solar energy on a horizontal surface, from the same file, is highest in November (5.8 kWh per square metre) and lowest in August (4.0), 30% less, in the middle of the rainy season.

### The linear model and the logarithmic form

| Check | Result |
|---|---|
| Days on which the linear model is within 1 hPa of the formula, with or without the pressure term | 88% |
| Share of the linear model's misses that fall in January to March | 57% |
| Days with relative humidity below 30% on which the linear model misses by more than 1 hPa | 63% |
| Largest difference between the logarithmic form and the formula | 0.16 hPa |

![Percentage of days in each month on which the linear model is more than 1 hPa from the formula](linear_model_misses.png)

*Figure 2. Percentage of days in each calendar month, 2015 to 2024, on which the linear model is more than 1 hPa from the formula.*

The target of the linear model is calculated from its own inputs, so the fit tests the form of the model, not its power to predict. The model misses mostly in the dry season, and its pressure term adds nothing. The formula is a product, e = rh × es(t), so its logarithm is a sum, and a fit of ln e on ln(rh) and t returns 1.000 for ln(rh) and 0.0585 per °C for t. At 27 °C the formula's saturation pressure rises at 0.0587 per °C, the Clausius-Clapeyron rate, so the fit checks that the code multiplies relative humidity by a saturation pressure that rises at that rate. A linear model adds the two effects, and so gives a degree of warming the same weight in dry air as in humid air, where the formula gives it less.

### The comparison with MERRA-2

| Values compared | Correlation with MERRA-2 |
|---|---|
| Daily values | 0.95 |
| Monthly means | 0.98 |
| Monthly means with the seasonal cycle removed | 0.80 |

Both records peak in May in the same 7 of the 10 years.

This record is 1.4 hPa higher than MERRA-2 on average (23.2 against 21.8 hPa), and part of that gap is the daily method. On MERRA-2's own daily fields, with vapour pressure from specific humidity as the reference, vapour pressure from the daily mean temperature and relative humidity comes out 0.68 hPa too high, most in March and April (1.35 and 1.13 hPa), because temperature and humidity move in opposite directions during a day. From the daily mean dew point it comes out 0.05 hPa too low. Calculated from its dew point, this record averages 22.6 hPa and is 0.74 hPa above MERRA-2: 1.03 hPa from November to March and 0.49 hPa from May to October. Some gap is expected between a blend of reports for one city and a model grid cell of 0.5° by 0.625°, about 55 by 69 km at Abuja. MERRA-2 does not assimilate temperature or humidity at 2 m over land (Gelaro et al., 2017), so its surface temperature and humidity at Abuja come from the model, constrained by the other observations it assimilates.

### The trend

| Slope of the yearly means (95% confidence interval) | This record | MERRA-2 | This record minus MERRA-2 |
|---|---|---|---|
| Water vapour pressure, hPa a year | +0.27 (+0.16 to +0.38) | +0.11 (-0.03 to +0.25) | +0.16 (+0.01 to +0.31) |
| Temperature, °C a year | +0.08 (+0.01 to +0.15) | -0.05 (-0.19 to +0.10) | +0.13 (+0.02 to +0.24) |
| Relative humidity, points a year | +0.51 (+0.18 to +0.83) | +0.45 (-0.27 to +1.17) | +0.06 (-0.53 to +0.65) |

![Yearly mean water vapour pressure in this record and in MERRA-2, with fitted lines](yearly_means_two_records.png)

*Figure 3. Yearly mean water vapour pressure (hPa) in this record (Visual Crossing, circles) and in MERRA-2 (squares), 2015 to 2024, with the fitted lines.*

The yearly means of this record rise by 0.27 hPa a year, 12% of the mean per decade (7% to 16%; Figure 3). At 27 °C and constant relative humidity, the formula gives 5.9% more water vapour per °C, so warming at the present global rate of about 0.2 °C a decade (IPCC, 2018) would give about 1% a decade, and twice that rate about 2%. The record's own rates, 0.8 °C and 5 points of relative humidity a decade, are also far beyond climate trends, so over ten years its slope more likely reflects variation between years, or the record itself, than a change in climate. With temperature held at its ten-year mean for each calendar month, the rise in relative humidity alone gives 0.18 hPa a year (0.06 to 0.30); with relative humidity held instead, the rise in temperature alone gives 0.10 (0.01 to 0.18). MERRA-2 rises by 0.11 hPa a year, with an interval that includes zero, and most of its slope comes from a low 2015: without that year it is +0.03.

The difference between the records grows by 0.16 hPa a year (0.01 to 0.31; Figure 4). Part of the gap in level comes from the daily method, so I repeated the test with both records calculated from the dew point, the route that the check on MERRA-2's fields shows to be nearly unbiased: the difference then grows by 0.18 hPa a year (0.02 to 0.33). This record also warms against MERRA-2, by 0.13 °C a year (0.02 to 0.24). The trend in their difference in relative humidity, +0.06 points a year (-0.53 to +0.65), is +0.02 hPa a year in vapour pressure, with an interval of -0.19 to +0.23 that is as wide as the drift itself. Vapour pressure depends on the dew point alone, so a split of the drift between temperature and relative humidity describes it without finding its cause, and these intervals cannot rule out an equal share from relative humidity. From year to year, the difference in vapour pressure follows the difference in relative humidity (correlation 0.69) more closely than the difference in temperature (0.32), and this record has the lower relative humidity in 8 of the 10 years. The yearly temperature difference rises from 0.68 °C in 2019 to 1.60 °C in 2020, because MERRA-2 cools from 26.23 to 25.33 °C while this record stays at 26.9 °C. I noticed this jump after looking at the yearly values and have not tested it.

![Yearly mean difference between this record and MERRA-2, with fitted line](difference_between_records.png)

*Figure 4. Yearly mean of this record minus MERRA-2 (hPa), 2015 to 2024, with the fitted line; the dotted line marks the start of the remote source in 2022.*

The trend in the difference is weak evidence. It rests on ten values and its lower limit is only 0.01 hPa a year, so with each year left out in turn the interval includes zero in 8 of the 10 cases, although the slope stays between +0.11 and +0.24 and no single year drives it. With both records calculated from the dew point, the interval includes zero in 4 of the 10 cases.

| Year left out | This record, hPa a year | MERRA-2, hPa a year | Difference, hPa a year (95% confidence interval) |
|---|---|---|---|
| 2015 | +0.27 | +0.03 | +0.24 (+0.10 to +0.37) |
| 2016 | +0.28 | +0.13 | +0.15 (-0.03 to +0.33) |
| 2017 | +0.26 | +0.12 | +0.14 (-0.02 to +0.30) |
| 2018 | +0.27 | +0.12 | +0.15 (-0.01 to +0.31) |
| 2019 | +0.27 | +0.11 | +0.16 (-0.00 to +0.32) |
| 2020 | +0.27 | +0.11 | +0.16 (-0.01 to +0.32) |
| 2021 | +0.26 | +0.12 | +0.15 (-0.01 to +0.30) |
| 2022 | +0.30 | +0.11 | +0.19 (+0.03 to +0.34) |
| 2023 | +0.24 | +0.07 | +0.16 (-0.02 to +0.34) |
| 2024 | +0.29 | +0.17 | +0.11 (-0.06 to +0.29) |

The sources behind this record also changed. For each day the file lists the sources Visual Crossing used. DNAA, the code of Abuja's airport, appears on 3,381 days, and two numeric station codes on 3,374 and 3,301 days. On 197 days before 2022 no station is listed, 185 of them in 2015, 2017 and 2018. From 2022 a source called remote appears on 827 of 1,096 days, and on none before; Visual Crossing's documentation gives satellite and radar observations as the most common examples of remote sources. The station codes appear on about the same number of days in every year from 2019, so the source list shows no change in 2020. A change of sources can put an inhomogeneity into a record, which a trend test then reads as a trend.

I tested the difference between the records for a step at 2022. In 2022 to 2024 the days with a remote source are no further from MERRA-2 than the other days (1.9 against 2.1 hPa), but that comparison cannot detect a change that affects every day from 2022. So I fitted a line and a step at 2022 together, to the ten yearly differences and to the 120 monthly ones. The monthly residuals have a lag-1 autocorrelation of 0.60, which gives an effective sample size of about 30 (Santer et al., 2000), and the monthly intervals use it. Neither fit separates a steady drift from a step: the half-widths of the step intervals, 1.7 and 1.5 hPa, are larger than the 1.4 hPa by which the fitted difference rises over the ten years. The days with no station listed are further from MERRA-2 (2.2 against 1.1 hPa), and because they fall in the early years, they lower the slope of the difference.

| Fit to the difference between the records | Slope, hPa a year (95% confidence interval) | Step at 2022, hPa (95% confidence interval) |
|---|---|---|
| Line, 10 yearly values | +0.16 (+0.01 to +0.31) | |
| Line and step, 10 yearly values | +0.19 (-0.08 to +0.46) | -0.25 (-1.95 to +1.44) |
| Line, 120 monthly values | +0.16 (+0.01 to +0.30) | |
| Line and step, 120 monthly values | +0.18 (-0.05 to +0.42) | -0.23 (-1.72 to +1.26) |

The intervals assume that the residuals about each line are independent and normally distributed. For the monthly fits the effective sample size allows for autocorrelation; for the yearly fits, ten values are too few to check the assumption.

With these two records I cannot tell how much of the rise is in the air and how much is in the record. The rise is several times what climate warming would give, the records drift apart by an amount that ten years can barely detect, MERRA-2's surface temperature and humidity over land come from its model, and the sources of this record change during the decade. The test needs a longer record from one instrument whose sources do not change.

## Data

Daily data for Abuja from Visual Crossing (visualcrossing.com), 1 January 2015 to 31 December 2024: location "Abuja, Nigeria", metric units, one row per day, saved as an Excel file. The script also reads the same data saved as CSV, and uses the columns datetime, temp, humidity, dew, sealevelpressure, solarenergy and stations. The file is not included. Visual Crossing blends reports from weather stations with other sources and revises its data, so a new download for the same place and dates may differ slightly from mine. `monthly_means.csv` holds the monthly means calculated from it, and `results.txt` holds everything the script prints.

In the stations column, DNAA is the code of Nnamdi Azikiwe International Airport, Abuja. On 2 days the column holds one long code that looks like two codes run together; the script counts it as written.

The record has no pressure value on 334 of the days, most of them in 2015, 2017 and 2018. Those days are given the mean pressure of the record. The formula uses the pressure at the station, and the file gives the pressure reduced to sea level. Neither substitution changes the calculated vapour pressure by more than 0.01 hPa.

`nasa_power_abuja_2015_2024.csv` holds daily values from the MERRA-2 reanalysis for the grid cell that contains Abuja (latitude 9.06, longitude 7.49), from the NASA POWER service (power.larc.nasa.gov): temperature (T2M), relative humidity (RH2M), specific humidity (QV2M) and dew point (T2MDEW) at 2 m, and surface pressure (PS). Vapour pressure follows from specific humidity q and pressure p as e = q p / (0.622 + 0.378 q). The refractivity uses this surface pressure. These data were obtained from the NASA Langley Research Center (LaRC) POWER Project funded through the NASA Earth Science/Applied Science Program.

## How to run it

```
pip install "pandas>=2.1" numpy matplotlib openpyxl scipy
python abuja_water_vapour.py "ABUJA, NIGERIA 2015_2024.xlsx" nasa_power_abuja_2015_2024.csv
```

`results.txt` was produced with Python 3.13, pandas 3.0.6, NumPy 2.3.0, Matplotlib 3.11.2, openpyxl 3.1.5 and SciPy 1.18.1.

## Next steps

1. Repeat the trend test on a longer record from one instrument, such as the radiosonde or synoptic record of a single station.
2. Put the daily values through the ITU-R method for attenuation by atmospheric gases, to see how the seasonal cycle of water vapour changes the loss on a link near 22 GHz.

## References

Gelaro, R., and others (2017). The Modern-Era Retrospective Analysis for Research and Applications, Version 2 (MERRA-2). *Journal of Climate*, 30(13), 5419–5454. https://doi.org/10.1175/JCLI-D-16-0758.1

IPCC (2018). Summary for Policymakers. In *Global Warming of 1.5 °C*, an IPCC Special Report, statement A.1.1. https://www.ipcc.ch/sr15/chapter/spm/

ITU-R (2019). Recommendation ITU-R P.453-14: The radio refractive index: its formula and refractivity data. International Telecommunication Union, Geneva.

Santer, B. D., and others (2000). Statistical significance of trends and trend differences in layer-average atmospheric temperature time series. *Journal of Geophysical Research*, 105(D6), 7337–7356. https://doi.org/10.1029/1999JD901105

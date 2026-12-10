"""Water vapour pressure at the surface in Abuja, Nigeria, 2015-2024, from daily weather data.

Usage:  python abuja_water_vapour.py VISUAL_CROSSING_FILE nasa_power_abuja_2015_2024.csv

Input 1: one row per day from Visual Crossing (.csv or .xlsx, metric units) with the columns
         datetime, temp (deg C), humidity (%), dew (deg C), sealevelpressure (hPa),
         solarenergy (MJ per square metre per day) and stations (the sources of that day).
Input 2: daily values from NASA POWER (MERRA-2 reanalysis) for the grid cell that contains
         Abuja: temperature (T2M, deg C), relative humidity (RH2M, %), specific humidity
         (QV2M, g/kg) and dew point (T2MDEW, deg C) at 2 m, and surface pressure (PS, kPa).
Output:  printed results, monthly_means.csv and four figures.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def student_t(degrees_of_freedom):
    """Student's t for a two-sided 95% confidence interval."""
    return stats.t.ppf(0.975, degrees_of_freedom)


def saturation_vapour_pressure(t, p):
    """Saturation vapour pressure over water in hPa (Recommendation ITU-R P.453-14).

    t is the air temperature in deg C and p is the total pressure in hPa.
    """
    enhancement = 1 + 1e-4 * (7.2 + p * (0.0320 + 5.9e-6 * t**2))
    return enhancement * 6.1121 * np.exp((18.678 - t / 234.5) * t / (t + 257.14))


def vapour_pressure(t, rh, p):
    """Water vapour pressure in hPa from temperature, relative humidity (%) and pressure."""
    return rh / 100 * saturation_vapour_pressure(t, p)


def read_power(path):
    """Daily temperature, vapour pressure and surface pressure from a NASA POWER file.

    Vapour pressure follows from specific humidity q (kg/kg) and pressure p:
    e = q p / (0.622 + 0.378 q). NASA POWER marks a missing value with -999.
    """
    with open(path) as handle:
        skip = next(i for i, line in enumerate(handle) if line.startswith("-END HEADER-")) + 1
    power = pd.read_csv(path, skiprows=skip)
    columns = ["T2M", "RH2M", "QV2M", "PS", "T2MDEW"]
    missing = int((power[columns] <= -999).sum().sum())
    print(f"Missing values in the NASA POWER file: {missing}")
    power[columns] = power[columns].mask(power[columns] <= -999)
    power["date"] = pd.to_datetime((power["YEAR"] * 1000 + power["DOY"]).astype(str), format="%Y%j")
    q = power["QV2M"] / 1000
    power["p_surface"] = power["PS"] * 10
    power["e_merra"] = q * power["p_surface"] / (0.622 + 0.378 * q)
    power["t_merra"] = power["T2M"]
    power["rh_merra"] = power["RH2M"]
    #    The two other ways of getting e, used below to check the method on MERRA-2's own fields.
    power["e_merra_trh"] = vapour_pressure(power["T2M"], power["RH2M"], power["p_surface"])
    power["e_merra_dew"] = saturation_vapour_pressure(power["T2MDEW"], power["p_surface"])
    return power[["date", "t_merra", "rh_merra", "e_merra", "e_merra_trh", "e_merra_dew", "p_surface"]]


def slope_interval(years, values):
    """Least-squares slope per year and the ends of its 95% confidence interval."""
    slope, intercept = np.polyfit(years, values, 1)
    residual = values - (intercept + slope * years)
    standard_error = np.sqrt((residual**2).sum() / (len(years) - 2) / ((years - years.mean()) ** 2).sum())
    half = student_t(len(years) - 2) * standard_error
    return slope, slope - half, slope + half


def slope_text(years, values, unit):
    """Least-squares slope per year with its 95% confidence interval, as text."""
    slope, low, high = slope_interval(years, values)
    return f"{slope:+.2f} {unit} per year (95% confidence interval {low:+.2f} to {high:+.2f})"


# 1. Read the data. The formula uses the pressure at the station and the file gives the
#    pressure reduced to sea level. Some days have no pressure value at all. Steps 4 and 5
#    show that pressure changes the result by less than 0.01 hPa, so the sea-level value is
#    used and the days without one get the mean pressure of the record.
if sys.argv[1].lower().endswith(".csv"):
    raw = pd.read_csv(sys.argv[1], dtype={"stations": str})
else:
    raw = pd.read_excel(sys.argv[1], dtype={"stations": str})
raw["datetime"] = pd.to_datetime(raw["datetime"])
days = raw[["datetime", "temp", "humidity", "dew", "sealevelpressure", "solarenergy", "stations"]].copy()
days.columns = ["date", "t", "rh", "dew", "p", "solar", "sources"]
assert days["t"].dropna().between(-10, 50).all(), "Temperatures must be in deg C: download with unitGroup=metric"
days["year"] = days["date"].dt.year
days["month"] = days["date"].dt.month
no_values = int(days[["t", "rh", "dew"]].isna().any(axis=1).sum())
print(f"Days in the record: {len(days)}; days without temperature, humidity or dew point: {no_values}")
no_pressure = days["p"].isna()
print(f"Days without pressure: {int(no_pressure.sum())}; by year:",
      days.loc[no_pressure, "year"].value_counts().sort_index().to_dict())
days["p"] = days["p"].fillna(days["p"].mean())
days["e"] = vapour_pressure(days["t"], days["rh"], days["p"])
#    The stations column lists the sources of each day, separated by commas. DNAA is the code
#    of Abuja's airport. On two days two numeric codes are run together into one number, a
#    trace of the file having passed through Excel.
codes = days["sources"].dropna().astype(str).str.split(",").explode().str.strip()
print("Sources and the number of days that list each:", codes[codes != ""].value_counts().to_dict())

# 2. Monthly means for every year, and the ten-year mean for each calendar month.
monthly = days.groupby(["year", "month"])[["t", "rh", "p", "e"]].mean()
monthly.round(2).to_csv("monthly_means.csv")
lowest, highest = monthly["e"].idxmin(), monthly["e"].idxmax()
print(f"Lowest monthly mean:  {monthly['e'].min():.1f} hPa in {MONTHS[lowest[1] - 1]} {lowest[0]}")
print(f"Highest monthly mean: {monthly['e'].max():.1f} hPa in {MONTHS[highest[1] - 1]} {highest[0]}")
calendar = days.groupby("month")[["t", "rh", "e"]].mean()
print()
print("Ten-year mean for each calendar month:")
print(calendar.round(1).set_axis(MONTHS).to_string())
#    Relative humidity is not the amount of water vapour: e = rh * es(t). From May to October
#    e hardly changes while the air cools, so relative humidity rises to its August peak.
wet = calendar.loc[5:10, "e"]
print(f"Water vapour pressure from May to October: {wet.min():.1f} to {wet.max():.1f} hPa; "
      f"August is {calendar.loc[5, 't'] - calendar.loc[8, 't']:.1f} deg C cooler than May")
print(f"Relative humidity of August's mean vapour pressure at May's mean temperature: "
      f"{100 * calendar.loc[8, 'e'] / saturation_vapour_pressure(calendar.loc[5, 't'], 1013.0):.0f}% "
      f"(May's mean: {calendar.loc[5, 'rh']:.0f}%)")

# 3. How closely does a straight-line model follow the formula?
#    e is modelled as b0 + b1*t + b2*rh + b3*p by least squares. The target is calculated
#    from the same three inputs, so it has no noise: this tests the form of the model.
X = np.column_stack([np.ones(len(days)), days["t"], days["rh"], days["p"]])
coefficients, *_ = np.linalg.lstsq(X, days["e"], rcond=None)
days["linear"] = X @ coefficients
days["miss"] = (days["e"] - days["linear"]).abs() > 1
print()
terms = " ".join(f"{'+' if b >= 0 else '-'} {abs(b):.3f} {name}" for b, name in zip(coefficients[1:], ["t", "rh", "p"]))
print(f"Linear model: e = {coefficients[0]:.2f} {terms}")
print(f"Days within 1 hPa of the formula: {100 * (1 - days['miss'].mean()):.0f}%")
X2 = X[:, :3]
coefficients2, *_ = np.linalg.lstsq(X2, days["e"], rcond=None)
within2 = ((days["e"] - X2 @ coefficients2).abs() <= 1).mean()
print(f"The same model without the pressure term: {100 * within2:.0f}%")
miss_share = days.groupby("month")["miss"].mean() * 100
dry = days["miss"] & days["month"].isin([1, 2, 3])
print(f"Share of the misses that fall in January to March: {100 * dry.sum() / days['miss'].sum():.0f}%")
print(f"Days with humidity below 30% on which the linear model misses by more than 1 hPa: {100 * days.loc[days['rh'] < 30, 'miss'].mean():.0f}%")

#    The formula is a product, e = rh * es(t), so its logarithm is a sum.
#    ln e is fitted as c0 + c1*ln(rh) + c2*t. This is a check on the calculation:
#    c1 must come out as 1, and c2 as the rate at which ln es rises with temperature
#    (the Clausius-Clapeyron rate), which is about 6% per deg C at these temperatures.
L = np.column_stack([np.ones(len(days)), np.log(days["rh"]), days["t"]])
log_coefficients, *_ = np.linalg.lstsq(L, np.log(days["e"]), rcond=None)
log_error = (days["e"] - np.exp(L @ log_coefficients)).abs()
print("Logarithmic form: ln e = {:.3f} + {:.3f} ln rh + {:.4f} t".format(*log_coefficients))
mean_t = days["t"].mean()
rate = np.log(saturation_vapour_pressure(mean_t + 0.5, 1013.0) / saturation_vapour_pressure(mean_t - 0.5, 1013.0))
print(f"Rate at which ln es rises with temperature at {mean_t:.0f} deg C, from the formula: {rate:.4f} per deg C")
print(f"Largest difference of the logarithmic form from the formula: {log_error.max():.2f} hPa "
      f"(linear model: {(days['e'] - days['linear']).abs().max():.1f} hPa)")

# 4. How much does pressure matter in the formula itself?
fixed = vapour_pressure(days["t"], days["rh"], 1013.0)
print(f"Largest change in e when pressure is fixed at 1013 hPa: {(days['e'] - fixed).abs().max():.4f} hPa")

# 5. A second estimate: the MERRA-2 reanalysis, from NASA POWER. It is model output for a
#    grid cell of 0.5 deg latitude by 0.625 deg longitude, about 55 by 69 km at Abuja, so this
#    compares two estimates.
print()
both = days.merge(read_power(sys.argv[2]), on="date")
both["difference"] = both["e"] - both["e_merra"]
monthly_both = both.groupby(["year", "month"])[["e", "e_merra"]].mean()
print(f"Second record (MERRA-2), {len(both)} days in common")
print(f"Correlation of daily values:  {both['e'].corr(both['e_merra']):.2f}")
print(f"Correlation of monthly means: {monthly_both['e'].corr(monthly_both['e_merra']):.2f}")
#    Most of that agreement is the seasonal cycle, which both records share. The stricter test
#    removes it: each monthly mean minus the ten-year mean of the same calendar month.
#    DataFrame.map below needs pandas 2.1 or later.
anomalies = monthly_both - monthly_both.groupby("month").transform("mean")
print(f"Correlation with the seasonal cycle removed: {anomalies['e'].corr(anomalies['e_merra']):.2f}")
peaks = monthly_both.groupby("year").idxmax().map(lambda key: MONTHS[key[1] - 1])
print("Month with the highest mean in each year, this record:", dict(peaks["e"]))
print("Month with the highest mean in each year, MERRA-2:    ", dict(peaks["e_merra"]))
#    The two records differ in level. Part of that is the method. e calculated from the
#    daily mean temperature and humidity is usually too high, because temperature and
#    humidity move in opposite directions during a day. e calculated from the daily mean
#    dew point is too low, because e rises faster than linearly with the dew point. The
#    daily mean of e should lie between the two.
both["e_dew"] = saturation_vapour_pressure(both["dew"], both["p"])
print(f"Mean over the ten years: {both['e'].mean():.1f} hPa here, {both['e_merra'].mean():.1f} hPa in MERRA-2, "
      f"{both['e_dew'].mean():.1f} hPa here when calculated from the dew point")
at_surface = vapour_pressure(both["t"], both["rh"], both["p_surface"])
print(f"Largest change in e when the surface pressure of MERRA-2 is used: {(both['e'] - at_surface).abs().max():.4f} hPa")
#    The same two methods on MERRA-2's own fields, where e from specific humidity is the reference.
merra_trh = both["e_merra_trh"].mean() - both["e_merra"].mean()
merra_dew = both["e_merra_dew"].mean() - both["e_merra"].mean()
print(f"On MERRA-2's own fields: e from the daily mean temperature and relative humidity {merra_trh:+.2f} hPa, "
      f"from the daily mean dew point {merra_dew:+.2f} hPa, against e from specific humidity")
by_month = both.groupby("month")[["e_merra_trh", "e_merra"]].mean()
print("  temperature and relative humidity, by month:",
      {MONTHS[m - 1]: round(float(v), 2) for m, v in (by_month["e_merra_trh"] - by_month["e_merra"]).items()})
dew_gap = both["e_dew"] - both["e_merra"]
dry_season = both["month"].isin([11, 12, 1, 2, 3])
wet_season = both["month"].isin([5, 6, 7, 8, 9, 10])
print(f"From the dew point, this record minus MERRA-2: {dew_gap.mean():+.2f} hPa; "
      f"November to March {dew_gap[dry_season].mean():+.2f}, May to October {dew_gap[wet_season].mean():+.2f}")

# 6. Did water vapour increase over the ten years? Slope of the yearly means.
yearly = both.groupby("year")[["e", "e_merra", "difference", "e_dew", "e_merra_dew", "t", "t_merra", "rh",
                               "rh_merra"]].mean()
years = yearly.index.to_numpy(dtype=float)
print()
print("This record:        ", slope_text(years, yearly["e"].to_numpy(), "hPa"))
print("MERRA-2:            ", slope_text(years, yearly["e_merra"].to_numpy(), "hPa"))
#    Two slopes with overlapping intervals are not a test of whether the records disagree.
#    The test is the slope of the difference between them.
print("Difference:         ", slope_text(years, yearly["difference"].to_numpy(), "hPa"))
print("From the dew point: ", slope_text(years, yearly["e_dew"].to_numpy(), "hPa"))
#    Each year is left out in turn: the slopes of both records, and the slope of the difference
#    with its interval.
print("With one year left out (hPa per year): this record, MERRA-2, difference (95% confidence interval)")
including_zero = 0
for left_out in years:
    keep = years != left_out
    s = [np.polyfit(years[keep], yearly[c].to_numpy()[keep], 1)[0] for c in ["e", "e_merra"]]
    slope, low, high = slope_interval(years[keep], yearly["difference"].to_numpy()[keep])
    including_zero += int(low <= 0 <= high)
    print(f"  without {int(left_out)}: {s[0]:+.2f}  {s[1]:+.2f}  {slope:+.2f} ({low:+.2f} to {high:+.2f})")
print(f"Intervals of the difference that include zero: {including_zero} of {len(years)}")
#    The intervals assume that the yearly values are independent. This is the check:
#    the correlation between each year's residual and the next year's.
for name, column in [("this record", "e"), ("the difference", "difference")]:
    values = yearly[column].to_numpy()
    slope, intercept = np.polyfit(years, values, 1)
    residual = values - (intercept + slope * years)
    lag1 = (residual[:-1] * residual[1:]).sum() / (residual**2).sum()
    print(f"Lag-1 autocorrelation of the residuals, {name}: {lag1:+.2f}")

#    How large is the rise, and where does it come from?
rise = 10 * np.array(slope_interval(years, yearly["e"].to_numpy())) / both["e"].mean()
mean_t = both["t"].mean()
per_degree = (saturation_vapour_pressure(mean_t + 0.5, 1013.0) - saturation_vapour_pressure(mean_t - 0.5, 1013.0)) \
    / saturation_vapour_pressure(mean_t, 1013.0)
print(f"Rate of rise in this record: {100 * rise[0]:.0f}% of its mean per decade "
      f"(95% confidence interval {100 * rise[1]:.0f}% to {100 * rise[2]:.0f}%)")
print(f"At {mean_t:.0f} deg C the formula gives {100 * per_degree:.1f}% more water vapour per deg C at constant "
      f"relative humidity")
print("Temperature, this record:", slope_text(years, yearly["t"].to_numpy(), "deg C"))
print("Temperature, MERRA-2:    ", slope_text(years, yearly["t_merra"].to_numpy(), "deg C"))
print("Relative humidity, this record:", slope_text(years, yearly["rh"].to_numpy(), "points"))
#    Hold one input at its ten-year mean for the calendar month and let the other vary.
usual = both.groupby("month")[["t", "rh"]].transform("mean")
both["e_temperature"] = vapour_pressure(both["t"], usual["rh"], both["p"])
both["e_humidity"] = vapour_pressure(usual["t"], both["rh"], both["p"])
parts = both.groupby("year")[["e_temperature", "e_humidity"]].mean()
print("With only temperature varying:      ", slope_text(years, parts["e_temperature"].to_numpy(), "hPa"))
print("With only relative humidity varying:", slope_text(years, parts["e_humidity"].to_numpy(), "hPa"))
de_dt = per_degree * both["e"].mean()
print(f"At constant relative humidity, e rises by {de_dt:.2f} hPa per deg C, so the record's warming gives "
      f"{de_dt * np.polyfit(years, yearly['t'], 1)[0]:+.2f} hPa a year")

#    Which variable do the two records disagree in? Each difference gets its own slope. e depends on the
#    dew point alone, so a split of its drift between temperature and humidity describes it, not its cause.
print("Relative humidity, MERRA-2:      ", slope_text(years, yearly["rh_merra"].to_numpy(), "points"))
t_difference = (yearly["t"] - yearly["t_merra"]).to_numpy()
print("Temperature, this record minus MERRA-2:      ", slope_text(years, t_difference, "deg C"))
print("Relative humidity, this record minus MERRA-2:",
      slope_text(years, (yearly["rh"] - yearly["rh_merra"]).to_numpy(), "points"))
rh_difference = (yearly["rh"] - yearly["rh_merra"]).to_numpy()
per_point = saturation_vapour_pressure(both["t"], both["p"]).mean() / 100
rh_slope, rh_low, rh_high = (per_point * v for v in slope_interval(years, rh_difference))
print(f"The relative humidity difference in vapour pressure ({per_point:.2f} hPa per point): {rh_slope:+.2f} hPa a "
      f"year (95% confidence interval {rh_low:+.2f} to {rh_high:+.2f})")
print("Years with lower relative humidity here than in MERRA-2:", int((rh_difference < 0).sum()), "of", len(years))
gap = (yearly["e"] - yearly["e_merra"]).to_numpy()
print("Correlation of the yearly vapour pressure difference with the temperature difference "
      f"{np.corrcoef(gap, t_difference)[0, 1]:.2f}, with the relative humidity difference "
      f"{np.corrcoef(gap, rh_difference)[0, 1]:.2f}")
dew_difference = (yearly["e_dew"] - yearly["e_merra_dew"]).to_numpy()
print("Difference with both records calculated from the dew point:", slope_text(years, dew_difference, "hPa"))
crossing = 0
for left_out in range(len(years)):
    keep = np.arange(len(years)) != left_out
    crossing += int(slope_interval(years[keep], dew_difference[keep])[1] <= 0)
print(f"  with one year left out, intervals that include zero: {crossing} of {len(years)}")
print("Yearly mean temperature, this record minus MERRA-2 (deg C):",
      {int(y): round(float(v), 2) for y, v in (yearly["t"] - yearly["t_merra"]).items()})
print("Yearly means:")
print(yearly[["e", "e_merra", "t", "t_merra", "rh", "rh_merra"]].round(2).to_string())

#    Did the sources behind the record change? The stations column lists them for each day.
#    Visual Crossing's documentation describes a source named "remote" as satellite or radar data.
sources = both["sources"].fillna("").astype(str)
stations = sources.str.split(",").apply(lambda items: [i.strip() for i in items if i.strip() not in ("", "remote")])
both["no_station"] = stations.str.len() == 0
both["remote"] = sources.str.contains("remote")
changes = both.groupby("year")[["no_station", "remote"]].sum()
print()
print("Days with no station listed, and days with a remote (satellite or radar) source, by year:")
print(changes.T.to_string())
listed = both[["year"]].assign(code=sources.str.split(",")).explode("code")
listed["code"] = listed["code"].str.strip()
print("Days that list each source, by year:")
print(listed[listed["code"] != ""].groupby(["code", "year"]).size().unstack(fill_value=0).to_string())
early, late = both[both["year"] < 2022], both[both["year"] >= 2022]
print(f"Mean difference, this record minus MERRA-2: {early['difference'].mean():.1f} hPa in 2015-2021, "
      f"{late['difference'].mean():.1f} hPa in 2022-2024")
print(f"In 2022-2024: {late.loc[late['remote'], 'difference'].mean():.1f} hPa on the {int(late['remote'].sum())} days "
      f"with a remote source, {late.loc[~late['remote'], 'difference'].mean():.1f} hPa on the other "
      f"{int((~late['remote']).sum())} days")
print(f"In 2015-2021: {early.loc[early['no_station'], 'difference'].mean():.1f} hPa on the "
      f"{int(early['no_station'].sum())} days with no station listed, "
      f"{early.loc[~early['no_station'], 'difference'].mean():.1f} hPa on the other days")
#    Comparing days with and without a remote source cannot detect a change that affects every
#    day from 2022. A second check fits the yearly differences with a line and a step at 2022
#    together (7 degrees of freedom).
difference = yearly["difference"].to_numpy()
print("Yearly mean difference, this record minus MERRA-2 (hPa):", {int(y): round(float(d), 2) for y, d in zip(years, difference)})
design = np.column_stack([np.ones(len(years)), years - years.mean(), (years >= 2022).astype(float)])
fit, *_ = np.linalg.lstsq(design, difference, rcond=None)
residual = difference - design @ fit
covariance = (residual**2).sum() / (len(years) - 3) * np.linalg.inv(design.T @ design)
for name, k, unit in [("slope", 1, "hPa per year"), ("step at 2022", 2, "hPa")]:
    half = student_t(len(years) - 3) * np.sqrt(covariance[k, k])
    print(f"Line and step fitted together, {name}: {fit[k]:+.2f} {unit} "
          f"(95% confidence interval {fit[k] - half:+.2f} to {fit[k] + half:+.2f})")

#    Ten yearly values are few. The 120 monthly differences give the same two fits more values,
#    but a month is not independent of the month before it. The seasonal cycle is removed as
#    in step 5. For each fit, r is the correlation between one month's residual and the next,
#    and n values with that correlation give an effective sample size of n (1 - r) / (1 + r)
#    (Santer and others, 2000). The intervals use it.
monthly_difference = (anomalies["e"] - anomalies["e_merra"]).to_numpy()
when = np.array([year + (month - 0.5) / 12 for year, month in anomalies.index])
line = np.column_stack([np.ones(len(when)), when - when.mean()])
line_and_step = np.column_stack([line, (when >= 2022).astype(float)])
for title, design, names in [("line only", line, [("slope", 1, "hPa per year")]),
                             ("line and step fitted together", line_and_step,
                              [("slope", 1, "hPa per year"), ("step at 2022", 2, "hPa")])]:
    fit, *_ = np.linalg.lstsq(design, monthly_difference, rcond=None)
    residual = monthly_difference - design @ fit
    r = (residual[:-1] * residual[1:]).sum() / (residual**2).sum()
    independent = len(when) * (1 - r) / (1 + r)
    covariance = (residual**2).sum() / (independent - design.shape[1]) * np.linalg.inv(design.T @ design)
    print(f"Monthly differences, {title}: {len(when)} values, correlation between one month's residual "
          f"and the next {r:.2f}, effective sample size about {independent:.0f}")
    for name, k, unit in names:
        half = student_t(independent - design.shape[1]) * np.sqrt(covariance[k, k])
        print(f"Monthly differences, {title}, {name}: {fit[k]:+.2f} {unit} "
              f"(95% confidence interval {fit[k] - half:+.2f} to {fit[k] + half:+.2f})")

# 7. Radio refractivity at the surface (Recommendation ITU-R P.453-14):
#    N = 77.6 pd / T + 72 e / T + 3.75e5 e / T**2, with T in kelvin and pd = p - e the
#    pressure of the dry air at the surface. The first term is the dry term and the other
#    two together are the wet term.
kelvin = both["t"] + 273.15
both["n_dry"] = 77.6 * (both["p_surface"] - both["e"]) / kelvin
both["n_wet"] = 72 * both["e"] / kelvin + 3.75e5 * both["e"] / kelvin**2
both["n"] = both["n_dry"] + both["n_wet"]
refractivity = both.groupby("month")[["n_dry", "n_wet", "n"]].mean()
print()
print("Surface refractivity, ten-year mean for each calendar month (N-units):")
print(refractivity.round(0).astype(int).set_axis(MONTHS).to_string())

# 8. Solar energy on a horizontal surface, from the same file (1 kWh = 3.6 MJ).
solar_kwh = days.groupby("month")["solar"].mean() / 3.6
print()
print("Mean daily solar energy (kWh per square metre): highest {:.1f} in {}, lowest {:.1f} in {}, {:.0f}% less".format(
    solar_kwh.max(), MONTHS[solar_kwh.idxmax() - 1], solar_kwh.min(), MONTHS[solar_kwh.idxmin() - 1],
    100 * (1 - solar_kwh.min() / solar_kwh.max())))

# Figure 1: the yearly cycle of temperature, humidity and vapour pressure.
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
x = np.arange(1, 13)
fig, axes = plt.subplots(3, 1, figsize=(6.3, 6.5), sharex=True)
for ax, column, label in zip(axes, ["t", "rh", "e"],
                             ["Temperature (°C)", "Relative humidity (%)", "Water vapour pressure (hPa)"]):
    ax.plot(x, calendar[column], color="black", marker="o", markersize=4, linewidth=1.2)
    ax.set_ylabel(label)
axes[2].set_xticks(x, MONTHS)
axes[2].set_xlabel("Month (mean of 2015 to 2024)")
fig.align_ylabels(axes)
fig.tight_layout()
fig.savefig("yearly_cycle.png", dpi=300)

# Figure 2: where the straight-line model fails.
fig, ax = plt.subplots(figsize=(6.3, 3.2))
ax.bar(x, miss_share, color="0.35")
ax.set_xticks(x, MONTHS)
ax.set_xlabel("Month")
ax.set_ylabel("Days more than 1 hPa\nfrom the formula (%)")
fig.tight_layout()
fig.savefig("linear_model_misses.png", dpi=300)

# Figure 3: yearly means in the two records, with their fitted lines.
fig, ax = plt.subplots(figsize=(6.3, 3.4))
for column, label, marker, style in [("e", "This record (Visual Crossing)", "o", "-"),
                                     ("e_merra", "MERRA-2 reanalysis", "s", "--")]:
    slope, intercept = np.polyfit(years, yearly[column], 1)
    ax.plot(years, yearly[column], marker=marker, markersize=5, linestyle="none", color="black",
            markerfacecolor="black" if marker == "o" else "white", label=label)
    ax.plot(years, intercept + slope * years, linestyle=style, linewidth=1, color="black")
ax.set_xticks(years)
ax.set_xlabel("Year")
ax.set_ylabel("Yearly mean water vapour pressure (hPa)")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("yearly_means_two_records.png", dpi=300)

# Figure 4: the yearly mean difference between the two records, with its fitted line.
fig, ax = plt.subplots(figsize=(6.3, 3.2))
slope, intercept = np.polyfit(years, yearly["difference"], 1)
ax.plot(years, yearly["difference"], marker="o", markersize=5, linestyle="none", color="black")
ax.plot(years, intercept + slope * years, linewidth=1, color="black")
ax.axvline(2021.5, linestyle=":", linewidth=1, color="0.4")
ax.text(2021.6, yearly["difference"].min(), "remote source from 2022", fontsize=8, color="0.3")
ax.set_xticks(years)
ax.set_xlabel("Year")
ax.set_ylabel("This record minus MERRA-2 (hPa)")
fig.tight_layout()
fig.savefig("difference_between_records.png", dpi=300)

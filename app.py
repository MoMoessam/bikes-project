import pandas as pd
import streamlit as st

import figures

st.set_page_config(page_title="Bike Sharing Demand", page_icon="🚲", layout="wide")

SEASONS = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}  # Readme mislabels 1 as spring
WEATHER = {1: "Clear", 2: "Mist/Cloudy", 3: "Light rain/snow", 4: "Heavy rain/snow"}
MONTHS = figures.MONTHS


@st.cache_data
def load() -> pd.DataFrame:
    df = pd.read_csv("data/hour.csv", parse_dates=["dteday"])
    df["year"] = df["yr"].map({0: 2011, 1: 2012})
    df["season"] = df["season"].map(SEASONS)
    df["weather"] = df["weathersit"].map(WEATHER)
    df["month"] = df["mnth"].map(lambda m: MONTHS[m - 1])
    df["day_type"] = df["workingday"].map({1: "Working day", 0: "Weekend / holiday"})
    df["temp_c"] = df["temp"] * 41          # un-normalise to °C
    df["hum_pct"] = df["hum"] * 100
    return df


df = load()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
years = st.sidebar.multiselect("Year", [2011, 2012], default=[2011, 2012])
seasons = st.sidebar.multiselect("Season", list(SEASONS.values()), default=list(SEASONS.values()))
weather = st.sidebar.multiselect("Weather", list(WEATHER.values()), default=list(WEATHER.values()))
day_type = st.sidebar.radio("Day type", ["All", "Working day", "Weekend / holiday"])
hours = st.sidebar.slider("Hour of day", 0, 23, (0, 23))
temp_rng = st.sidebar.slider("Temperature (°C)", 0, 41, (0, 41))

f = df[
    df.year.isin(years)
    & df.season.isin(seasons)
    & df.weather.isin(weather)
    & df.hr.between(*hours)
    & df.temp_c.between(*temp_rng)
]
if day_type != "All":
    f = f[f.day_type == day_type]

st.title("🚲 Bike Sharing Demand: Washington D.C., 2011–2012")
st.caption("Source: Capital Bikeshare hourly data (UCI Bike Sharing Dataset). Use the sidebar to slice the data.")

if f.empty:
    st.warning("No data for these filters. Widen the selection.")
    st.stop()

# ---------------- KPIs ----------------
peak_hr = int(f.groupby("hr").cnt.mean().idxmax())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total rentals", f"{f.cnt.sum():,}")
c2.metric("Avg rentals / hour", f"{f.cnt.mean():.0f}")
c3.metric("Peak hour (avg)", f"{peak_hr}:00")
c4.metric("Registered share", f"{f.registered.sum() / f.cnt.sum():.0%}")

st.divider()

# ---------------- Charts ----------------
a, b = st.columns(2)
a.plotly_chart(figures.hourly_by_day_type(f), width="stretch")
b.plotly_chart(figures.users_by_hour(f), width="stretch")

c, d = st.columns(2)
c.plotly_chart(figures.monthly_by_year(f), width="stretch")
d.plotly_chart(figures.weather_box(f), width="stretch")

e, g = st.columns(2)
e.plotly_chart(figures.temperature_bars(f), width="stretch")
g.plotly_chart(figures.weekday_hour_heatmap(f), width="stretch")

st.divider()

# ---------------- Conclusion ----------------
st.header("Conclusion")
st.markdown(
    """
**Bike demand is mostly a commuting story, shaped by weather and the calendar.**

- **Time of day:** On working days rentals peak at about **8 am (~477/hour)** and **5 pm (~525/hour)**.
  On weekends there is no commute spike; demand rises to a flat plateau around **12–3 pm (~370/hour)**.
- **Who rides:** Registered users (**81% of all rentals**) drive the commute peaks; casual users ride
  mainly on weekends and afternoons (casual weekend use is ~2× weekday use).
- **Weather and temperature:** Clear hours average **~205 rentals**, mist **~175**, light rain/snow **~112**.
  Demand rises steadily with warmth, from ~49/hour below 5 °C to ~235/hour at 25–30 °C.
- **Season:** Winter is the weakest season (~111/hour); summer and fall are the strongest (~236 and ~199/hour).
  Monthly totals peak in summer and early fall and fall off in December–February.
- **Growth:** Total rentals grew **~65% from 2011 to 2012** (1.24M → 2.05M), and the seasonal pattern repeated.
- **Outlier day:** 2012-10-29 saw only 22 rentals (Hurricane Sandy).

**Takeaway for operators:** stock bikes and docks for the 8 am and 5 pm commuter rushes on working days,
schedule maintenance for cold or wet periods when demand is lowest, and expect more leisure demand
on warm weekend afternoons.

*Caveats: this is observational data from one city over two years. Weather and season are correlated,
so the effects above are associations, not isolated causes. Heavy-rain hours (n=3) are too few to judge.*
"""
)

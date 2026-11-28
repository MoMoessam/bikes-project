"""Plotly figure builders for the bike-sharing app.

Each function takes an already-filtered DataFrame and returns a plotly Figure.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEATHER_ORDER = ["Clear", "Mist/Cloudy", "Light rain/snow", "Heavy rain/snow"]
WEEKDAYS = {0: "Sun", 1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat"}

# ---- Palette ----
DAY_TYPE_COLORS = {"Working day": "#E4572E", "Weekend / holiday": "#17BEBB"}
USER_COLORS = {"casual": "#FFC914", "registered": "#7B2CBF"}
YEAR_COLORS = {"2011": "#F28F3B", "2012": "#2E86AB"}
WEATHER_COLORS = {
    "Clear": "#F6AE2D",
    "Mist/Cloudy": "#86BBD8",
    "Light rain/snow": "#33658A",
    "Heavy rain/snow": "#2F4858",
}
TEMP_SCALE = ["#3A86FF", "#8338EC", "#FF006E", "#FB5607", "#FFBE0B"]  # cold -> hot
HEATMAP_SCALE = "Magma"


def _style(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
        title_font_size=16,
    )
    return fig


def hourly_by_day_type(f: pd.DataFrame) -> go.Figure:
    data = f.groupby(["hr", "day_type"], as_index=False).cnt.mean()
    fig = px.line(
        data, x="hr", y="cnt", color="day_type", markers=True,
        color_discrete_map=DAY_TYPE_COLORS,
        title="Q1. When do people ride? Average rentals by hour",
        labels={"hr": "Hour of day", "cnt": "Avg rentals"},
    )
    fig.update_traces(line_width=3)
    return _style(fig)


def users_by_hour(f: pd.DataFrame) -> go.Figure:
    data = f.groupby("hr", as_index=False)[["casual", "registered"]].mean()
    data = data.melt("hr", var_name="user type", value_name="avg rentals")
    fig = px.area(
        data, x="hr", y="avg rentals", color="user type",
        color_discrete_map=USER_COLORS,
        title="Q2. Who rides? Casual vs registered users by hour",
        labels={"hr": "Hour of day"},
    )
    return _style(fig)


def monthly_by_year(f: pd.DataFrame) -> go.Figure:
    data = f.groupby(["year", "mnth", "month"], as_index=False).cnt.sum().sort_values("mnth")
    data["year"] = data["year"].astype(str)
    fig = px.line(
        data, x="month", y="cnt", color="year", markers=True,
        color_discrete_map=YEAR_COLORS,
        category_orders={"month": MONTHS},
        title="Q3. Seasonality & growth: monthly rentals by year",
        labels={"cnt": "Total rentals", "month": ""},
    )
    fig.update_traces(line_width=3)
    return _style(fig)


def weather_box(f: pd.DataFrame) -> go.Figure:
    fig = px.box(
        f, x="weather", y="cnt", color="weather",
        color_discrete_map=WEATHER_COLORS,
        category_orders={"weather": WEATHER_ORDER},
        title="Q4. How does weather affect hourly rentals?",
        labels={"cnt": "Rentals per hour", "weather": ""},
    )
    fig.update_layout(showlegend=False)
    return _style(fig)


def temperature_bars(f: pd.DataFrame) -> go.Figure:
    data = (
        f.assign(temp_bin=(f.temp_c // 5 * 5).astype(int))
        .groupby("temp_bin", as_index=False).cnt.mean()
    )
    fig = px.bar(
        data, x="temp_bin", y="cnt", color="temp_bin",
        color_continuous_scale=TEMP_SCALE,
        title="Q5. Does warmth drive demand? Avg rentals by temperature (5 °C bins)",
        labels={"temp_bin": "Temperature (°C, bin start)", "cnt": "Avg rentals / hour"},
    )
    fig.update_layout(coloraxis_showscale=False)
    return _style(fig)


def weekday_hour_heatmap(f: pd.DataFrame) -> go.Figure:
    heat = f.pivot_table(index="weekday", columns="hr", values="cnt", aggfunc="mean")
    heat = heat.rename(index=WEEKDAYS)
    fig = px.imshow(
        heat, aspect="auto", color_continuous_scale=HEATMAP_SCALE,
        title="Q6. Weekday × hour heatmap (avg rentals)",
        labels={"x": "Hour", "y": "", "color": "Avg rentals"},
    )
    return _style(fig)

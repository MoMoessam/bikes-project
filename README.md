# 🚲 Bike Sharing Demand Explorer

An interactive Streamlit app that analyses hourly Capital Bikeshare rentals in Washington D.C. (2011–2012, 17,379 hours).

**Live app:** https://<your-app>.streamlit.app  *(replace after deploying)*

## What the app shows
- **KPIs:** total rentals, average rentals per hour, peak hour, registered-user share
- **Charts:** rentals by hour (working day vs weekend), casual vs registered users, monthly seasonality and 2011→2012 growth, weather impact, temperature vs demand, weekday × hour heatmap
- **Filters:** year, season, weather, day type, hour range, temperature range. Everything updates together.
- **Conclusion:** the findings in plain words (commuter peaks at 8 am and 5 pm, strong weather and season effects, ~65% growth year over year)

## Project structure
- `app.py`: filters, KPIs, layout and conclusion
- `figures.py`: all chart builders and the colour palette
- `data/hour.csv`: the dataset

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data
UCI Bike Sharing Dataset (`data/hour.csv`), Fanaee-T & Gama (2013), *Progress in Artificial Intelligence*, doi:10.1007/s13748-013-0040-3.
Note: the dataset's Readme labels season 1 as "spring", but it covers Jan–Mar, so the app labels it **Winter**.

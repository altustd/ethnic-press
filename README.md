# Ethnic Press Atlas

Explore where immigrant communities published newspapers in America, 1770–1963.
Built on the [Chronicling America](https://chroniclingamerica.loc.gov/) archive (Library of Congress).

## Features

- Choropleth map — newspaper density by state
- Timeline — active papers per year (WWI/WWII collapses visible)
- Snippet Explorer — full-text search across ethnic press
- Texas German tab — traces the German immigrant press in Central Texas

## Run

```bash
pixi install
pixi run app
```

## CLI

```bash
# List German newspapers in Wisconsin
pixi run cli -- newspapers --language German --state Wisconsin

# Active German papers per year 1870–1920, save to CSV
pixi run cli -- timeline --language German --start 1870 --end 1920 --output german_timeline.csv

# Search Czech papers for "farm" 1880–1920
pixi run cli -- search farm --language Czech --start 1880 --end 1920
```

## Languages supported

German · Czech · Polish · Italian · Swedish · Norwegian · Danish · Hungarian · Yiddish · Spanish · French

## Tech

pixi · Streamlit · Plotly · httpx · joblib

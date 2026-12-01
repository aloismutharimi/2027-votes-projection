import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# --- Page Config ---
st.set_page_config(page_title="Kenya Voter Projection", page_icon="🗳️", layout="wide")

st.title("🗳️ Kenya Voter Projection Dashboard")
st.markdown("""
**Welcome to the Voter Projection Dashboard.** 
This interactive tool maps the registered voters across Kenya's 290 constituencies for 2017, 2022, and the projected numbers for 2027. Use the filters on the left to explore the data.
""")

# --- Load Data ---
@st.cache_data
def load_data():
    df = pd.read_csv("data/voters_master.csv")
    # The GeoJSON uses ALL CAPS, so we must match it.
    df["CONSTITUENCY_NAME"] = df["CONSTITUENCY_NAME"].str.upper().str.strip()
    return df

df = load_data()

# --- Load GeoJSON for Kenya Constituencies ---
@st.cache_data
def load_geojson():
    # Using a public GeoJSON of Kenya's constituencies
    url = "https://raw.githubusercontent.com/mikelmaron/kenya-election-data/master/data/constituencies.geojson"
    response = requests.get(url)
    return response.json()

geojson_data = load_geojson()

# --- Sidebar Filters ---
st.sidebar.header("Filters")

# 1. Year Selector
year_options = {
    "2017 Actuals": "VOTERS_2017",
    "2022 Actuals": "VOTERS_2022",
    "2027 Projections": "PROJECTED_2027"
}
selected_year_label = st.sidebar.radio("Select Metric to Display", list(year_options.keys()))
selected_metric = year_options[selected_year_label]

# 2. County Filter (Optional: to drill down)
counties = ["All Counties"] + sorted(df["COUNTY_NAME"].unique().tolist())
selected_county = st.sidebar.selectbox("Filter by County", counties)

filtered_df = df.copy()
if selected_county != "All Counties":
    filtered_df = filtered_df[filtered_df["COUNTY_NAME"] == selected_county]

# --- The Map ---
st.subheader(f"Map of {selected_year_label}")

fig_map = px.choropleth(
    filtered_df,
    geojson=geojson_data,
    locations="CONSTITUENCY_NAME", 
    featureidkey="properties.CONSTITUEN",
    color=selected_metric,
    color_continuous_scale="YlOrRd",
    hover_name="CONSTITUENCY_NAME",
    hover_data={
        "COUNTY_NAME": True,
        "VOTERS_2017": ":,",       # Show 2017 numbers with commas
        "VOTERS_2022": ":,",       # Show 2022 numbers with commas
        "PROJECTED_2027": ":,"     # Show 2027 numbers with commas
    },
    labels={
        selected_metric: selected_year_label,
        "VOTERS_2017": "2017 Actuals",
        "VOTERS_2022": "2022 Actuals",
        "PROJECTED_2027": "2027 Projections"
    }
)

fig_map.update_geos(fitbounds="locations", visible=False)
fig_map.update_layout(
    margin={"r":0,"t":0,"l":0,"b":0},
    paper_bgcolor='rgba(0,0,0,0)',  # Makes the map background transparent
    plot_bgcolor='rgba(0,0,0,0)',
    geo=dict(
        bgcolor='rgba(0,0,0,0)',
        showland=True,
        landcolor='#1E1E1E', # Dark grey for the land
        showocean=True,
        oceancolor='#0E1117', # Matches the Streamlit dark theme
        showlakes=False,
        showcountries=False
    )
)

st.plotly_chart(fig_map, use_container_width=True)

# --- Top 10 Bar Chart ---
st.subheader(f"Top 10 Constituencies by {selected_year_label}")

top_10 = filtered_df.sort_values(selected_metric, ascending=False).head(10)

fig_bar = px.bar(
    top_10,
    x=selected_metric,
    y="CONSTITUENCY_NAME",
    orientation="h",
    color=selected_metric,
    color_continuous_scale="Blues",
    labels={selected_metric: selected_year_label, "CONSTITUENCY_NAME": "Constituency"}
)
fig_bar.update_layout(yaxis=dict(autorange="reversed")) # Put the highest at the top

st.plotly_chart(fig_bar, use_container_width=True)
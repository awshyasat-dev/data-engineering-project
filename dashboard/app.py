import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# Page setup
# -----------------------------
st.set_page_config(
    page_title="Country Data Dashboard",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Country Data Dashboard")
st.write(
    "Explore country and territory data, population characteristics, "
    "and the existing K-Means clustering results."
)

# -----------------------------
# Load existing dataset
# -----------------------------
@st.cache_data
def load_data():
    data = pd.read_csv("dashboard_data.csv")

    number_columns = [
        "Population", "Area(km2)", "PopulationDensity",
        "NumberOfLanguages", "NumberOfBorders",
        "NumberOfCurrencies", "RegionalPopulationShare", "Cluster"
    ]

    for column in number_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    return data

df_features = load_data()

features = [
    "PopulationDensity",
    "NumberOfLanguages",
    "NumberOfBorders",
    "NumberOfCurrencies",
    "RegionalPopulationShare"
]

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.header("Filters")

regions = sorted(df_features["Region"].dropna().unique())
selected_regions = st.sidebar.multiselect(
    "Region",
    regions,
    default=regions
)

country_search = st.sidebar.text_input("Search country")

clusters = sorted(df_features["Cluster"].dropna().unique())
selected_clusters = st.sidebar.multiselect(
    "K-Means Cluster",
    clusters,
    default=clusters
)

filtered_df = df_features[
    df_features["Region"].isin(selected_regions)
    & df_features["Cluster"].isin(selected_clusters)
]

if country_search:
    filtered_df = filtered_df[
        filtered_df["CountryName"].str.contains(
            country_search, case=False, na=False
        )
    ]

# -----------------------------
# Overview KPIs
# -----------------------------
st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Countries / Territories", f"{len(filtered_df):,}")
col2.metric("Total Population", f"{filtered_df['Population'].sum():,.0f}")
col3.metric("Regions", filtered_df["Region"].nunique())
col4.metric("Clusters", filtered_df["Cluster"].nunique())

st.caption("The overview values respond to the sidebar filters.")

# -----------------------------
# Interactive world map
# -----------------------------
st.subheader("World Map")

map_data = filtered_df.dropna(subset=["CountryName", "Population"])

if not map_data.empty:
    fig_map = px.choropleth(
        map_data,
        locations="CountryName",
        locationmode="country names",
        color="Population",
        hover_name="CountryName",
        hover_data={
            "Region": True,
            "Population": ":,.0f",
            "PopulationDensity": ":.2f",
            "Cluster": True,
            "CountryName": False
        },
        color_continuous_scale="Blues",
        title="Population by Country or Territory"
    )
    fig_map.update_layout(
        height=520,
        margin=dict(l=0, r=0, t=50, b=0)
    )
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.info("No countries match the selected filters.")

st.caption(
    "The map uses country names from the dataset. Some territories or "
    "non-standard names may not be recognized by Plotly's geographic map."
)

# -----------------------------
# Interactive charts
# -----------------------------
st.subheader("Country Data Charts")

left, right = st.columns(2)

with left:
    region_population = (
        filtered_df.groupby("Region", as_index=False)["Population"]
        .sum()
        .sort_values("Population", ascending=False)
    )

    fig_region = px.bar(
        region_population,
        x="Region",
        y="Population",
        title="Total Population by Region",
        labels={"Population": "Population", "Region": "Region"},
        color="Region"
    )
    st.plotly_chart(fig_region, use_container_width=True)

with right:
    top_density = filtered_df.nlargest(10, "PopulationDensity").sort_values(
        "PopulationDensity"
    )

    fig_density = px.bar(
        top_density,
        x="PopulationDensity",
        y="CountryName",
        orientation="h",
        title="Top 10 Countries by Population Density",
        labels={
            "PopulationDensity": "People per km²",
            "CountryName": "Country"
        },
        color="PopulationDensity",
        color_continuous_scale="Teal"
    )
    st.plotly_chart(fig_density, use_container_width=True)

left, right = st.columns(2)

with left:
    top_borders = filtered_df.nlargest(10, "NumberOfBorders").sort_values(
        "NumberOfBorders"
    )

    fig_borders = px.bar(
        top_borders,
        x="NumberOfBorders",
        y="CountryName",
        orientation="h",
        title="Top 10 Countries by Number of Borders",
        labels={
            "NumberOfBorders": "Number of Borders",
            "CountryName": "Country"
        },
        color="NumberOfBorders",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig_borders, use_container_width=True)

with right:
    fig_clusters = px.scatter(
        filtered_df,
        x="PopulationDensity",
        y="RegionalPopulationShare",
        color="Cluster",
        hover_name="CountryName",
        hover_data=[
            "Region",
            "NumberOfLanguages",
            "NumberOfBorders",
            "NumberOfCurrencies"
        ],
        title="Existing K-Means Clusters",
        labels={
            "PopulationDensity": "Population Density (people/km²)",
            "RegionalPopulationShare": "Regional Population Share (%)",
            "Cluster": "Cluster"
        }
    )
    st.plotly_chart(fig_clusters, use_container_width=True)

# -----------------------------
# Machine Learning results
# -----------------------------
st.subheader("Machine Learning Results")

st.write(
    "The dataset contains the existing K-Means results with three clusters. "
    "This dashboard displays the saved results and does not train another model."
)

ml_col1, ml_col2 = st.columns(2)
ml_col1.metric("Number of Clusters", int(df_features["Cluster"].nunique()))
ml_col2.metric("Silhouette Score", "0.6071")

st.markdown("**Average engineered feature values for each cluster**")

cluster_means = (
    df_features.groupby("Cluster")[features]
    .mean()
    .round(3)
)
st.dataframe(cluster_means, use_container_width=True)

st.markdown("**Cluster descriptions**")
st.write(
    "- **Cluster 0:** Highest average regional population share and number "
    "of borders in the saved results."
)
st.write(
    "- **Cluster 1:** Highest average population density and the largest "
    "group of records."
)
st.write(
    "- **Cluster 2:** Highest average number of languages and currencies."
)

st.caption(
    "Descriptions summarize the average feature values in the existing "
    "dataset; they are not labels learned by the model."
)

# -----------------------------
# Filterable country table
# -----------------------------
st.subheader("Country Details")

table_columns = [
    "CountryName",
    "Region",
    "Population",
    "Area(km2)",
    "PopulationDensity",
    "NumberOfLanguages",
    "NumberOfBorders",
    "NumberOfCurrencies",
    "RegionalPopulationShare",
    "Cluster"
]

st.dataframe(
    filtered_df[table_columns].sort_values("CountryName"),
    use_container_width=True,
    hide_index=True
)

st.caption(f"Showing {len(filtered_df):,} of {len(df_features):,} records.")

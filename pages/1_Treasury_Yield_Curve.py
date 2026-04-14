import streamlit as st
import pandas as pd

from utils_1 import (
    prepare_treasury_data,
    create_interactive_spline_plot
)

st.title("🏛 Treasury Yield Curve")


# Controls

ignore_first = st.checkbox(
    "Ignore First Data Point",
    value=True
)


smooth_factor = st.slider(
    "Smoothing Strength",
    min_value=0.1,
    max_value=5.0,
    value=1.0,
    step=0.1
)


# Load dataset

df = pd.read_excel(
    "data/TreasuryBonds_YieldCurve_Dataset.xlsx"
)


# Prepare data

x, y = prepare_treasury_data(df)


# Plot

fig = create_interactive_spline_plot(
    x,
    y,
    smooth_factor
)


st.plotly_chart(
    fig,
    use_container_width=True
)
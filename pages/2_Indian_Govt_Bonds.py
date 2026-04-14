import streamlit as st
import pandas as pd

from utils_2 import (
    prepare_india_data,
    create_india_comparison_plot
)

st.title("🇮🇳 India Government Bond Yield Curve")


smooth_factor = st.slider(
    "Smoothing Strength",
    min_value=0.1,
    max_value=5.0,
    value=1.0,
    step=0.1
)


df = pd.read_excel(
    "data/Indian bonds dataset.xlsx"
)


x, y_calc, y_given = prepare_india_data(df)


fig = create_india_comparison_plot(
    x,
    y_calc,
    y_given,
    smooth_factor
)


st.plotly_chart(
    fig,
    use_container_width=True
)
import streamlit as st
import pandas as pd

from utils_3 import (
    prepare_corporate_short_data,
    create_corporate_short_plot
)

st.title("🏢 Corporate Bond Yield Curve (Short-Term)")


st.markdown("""

This curve uses:

Short-Term Yield Approximation Formula

Used for short maturity corporate bonds.

No smoothing applied.

""")


# Load dataset

df = pd.read_excel(

    "data/Indian_Bonds_Corporate_Dataset.xlsx"

)


# Prepare data

x, y = prepare_corporate_short_data(df)


# Plot

fig = create_corporate_short_plot(x, y)


st.plotly_chart(

    fig,

    use_container_width=True

)
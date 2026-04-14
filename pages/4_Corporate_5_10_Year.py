import streamlit as st
import pandas as pd

from utils_4 import (

    prepare_corporate_5_10_data,
    create_corporate_5_10_plot

)

st.title("🏢 Corporate Bond Yield Curve (5–10 Year)")


st.markdown("""

This curve shows:

• Raw calculated YTM values  
• Smooth joining between maturity points  
• Semiannual bond pricing model  

Yield to Maturity (YTM) is calculated using:

Discounted cash flow method  
Solved numerically using fsolve  

""")


# =========================================
# LOAD DATA
# =========================================

df = pd.read_excel(

    "data/Indian_Corporate_5_10.xlsx"

)


# =========================================
# PREPARE DATA
# =========================================

x, y = prepare_corporate_5_10_data(df)


# =========================================
# CREATE PLOT
# =========================================

fig = create_corporate_5_10_plot(x, y)


st.plotly_chart(

    fig,

    use_container_width=True

)
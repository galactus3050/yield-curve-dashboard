import streamlit as st
import pandas as pd
import numpy as np

import plotly.graph_objects as go


# Import all utilities

from utils_1 import (
    prepare_treasury_data
)

from utils_2 import (
    prepare_india_data
)

from utils_3 import (
    prepare_corporate_short_data
)

from utils_4 import (
    prepare_corporate_5_10_data
)


st.title("📊 All Yield Curves — Combined View")


st.markdown("""

This plot combines:

• Treasury Yield Curve  
• India Government Bonds  
• Corporate Short-Term Bonds  
• Corporate 5–10 Year Bonds  

All curves share identical axis ranges  
for accurate comparison.

""")


# =========================================
# LOAD ALL DATASETS
# =========================================

df_treasury = pd.read_excel(
    "data/TreasuryBonds_YieldCurve_Dataset.xlsx"
)

df_india = pd.read_excel(
    "data/Indian bonds dataset.xlsx"
)

df_corp_short = pd.read_excel(
    "data/Indian_Bonds_Corporate_Dataset.xlsx"
)

df_corp_5_10 = pd.read_excel(
    "data/Indian_Corporate_5_10.xlsx"
)


# =========================================
# PREPARE DATA
# =========================================

# Treasury

x_t, y_t = prepare_treasury_data(df_treasury)

# India Govt

x_i, y_calc_i, y_given_i = prepare_india_data(df_india)

# Corporate Short

x_cs, y_cs = prepare_corporate_short_data(df_corp_short)

# Corporate 5–10Y

x_c5, y_c5 = prepare_corporate_5_10_data(df_corp_5_10)


# =========================================
# FIND GLOBAL AXIS RANGES
# =========================================

all_x = np.concatenate([

    x_t,
    x_i,
    x_cs,
    x_c5

])

all_y = np.concatenate([

    y_t,
    y_calc_i,
    y_given_i,
    y_cs,
    y_c5

])


x_min = all_x.min()
x_max = all_x.max()

y_min = all_y.min()
y_max = all_y.max()


# Padding

x_pad = 0.5
y_pad = 0.5


x_range = [

    x_min - x_pad,
    x_max + x_pad

]

y_range = [

    y_min - y_pad,
    y_max + y_pad

]


# =========================================
# CREATE PLOT
# =========================================

fig = go.Figure()


# -----------------------------------------
# TREASURY
# -----------------------------------------

fig.add_trace(

    go.Scatter(

        x=x_t,
        y=y_t,

        mode="lines+markers",

        name="Treasury",

        line=dict(
            shape="spline",
            width=3
        )

    )

)


# -----------------------------------------
# INDIA GOVT (Calculated)
# -----------------------------------------

fig.add_trace(

    go.Scatter(

        x=x_i,
        y=y_calc_i,

        mode="lines+markers",

        name="India Govt (Calculated)",

        line=dict(
            shape="spline",
            width=3
        )

    )

)


# -----------------------------------------
# INDIA GOVT (Given)
# -----------------------------------------

fig.add_trace(

    go.Scatter(

        x=x_i,
        y=y_given_i,

        mode="lines+markers",

        name="India Govt (Given)",

        line=dict(
            dash="dash",
            shape="spline"
        )

    )

)


# -----------------------------------------
# CORPORATE SHORT
# -----------------------------------------

fig.add_trace(

    go.Scatter(

        x=x_cs,
        y=y_cs,

        mode="lines+markers",

        name="Corporate Short",

        line=dict(
            shape="spline"
        )

    )

)


# -----------------------------------------
# CORPORATE 5–10Y
# -----------------------------------------

fig.add_trace(

    go.Scatter(

        x=x_c5,
        y=y_c5,

        mode="lines+markers",

        name="Corporate 5–10Y",

        line=dict(
            shape="spline"
        )

    )

)


# =========================================
# APPLY GLOBAL AXIS RANGE
# =========================================

fig.update_xaxes(

    range=x_range,

    title="Years to Maturity"

)

fig.update_yaxes(

    range=y_range,

    title="Yield (%)"

)


fig.update_layout(

    title="All Yield Curves — Unified Comparison",

    height=700,

    template="plotly_dark",

    legend=dict(
        orientation="h",
        y=-0.2
    )

)


st.plotly_chart(

    fig,

    use_container_width=True

)
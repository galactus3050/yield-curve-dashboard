# =========================================
# utils_2.py
# INDIA GOVERNMENT BOND UTILITIES
# =========================================

import pandas as pd
import numpy as np

from datetime import datetime

from scipy.optimize import fsolve
from scipy.interpolate import UnivariateSpline

import plotly.graph_objects as go
from plotly.subplots import make_subplots


# =========================================
# YTM FUNCTION
# =========================================

def compute_ytm(price, coupon, periods):

    FACE_VALUE = 100

    def equation(y):

        total = 0

        for t in range(1, periods + 1):

            total += coupon / (
                (1 + y/2) ** t
            )

        total += FACE_VALUE / (
            (1 + y/2) ** periods
        )

        return total - price

    try:

        ytm = fsolve(
            equation,
            0.05
        )[0]

        return ytm * 100

    except:

        return np.nan


# =========================================
# DATA PREPARATION FUNCTION
# =========================================

def prepare_india_data(df):

    df = df.copy()

    # -------------------------------------
    # Clean column names
    # -------------------------------------

    df.columns = df.columns.str.strip()

    # -------------------------------------
    # Detect Yield Column Automatically
    # -------------------------------------

    yield_col = None

    for col in df.columns:

        if "Yield" in col:

            yield_col = col

    if yield_col is None:

        raise ValueError(
            "No Yield column detected in dataset."
        )


    # -------------------------------------
    # Coupon Cleanup
    # -------------------------------------

    df["Coupon"] = pd.to_numeric(
        df["Coupon"],
        errors="coerce"
    )


    # -------------------------------------
    # Price Cleanup
    # -------------------------------------

    df["Price"] = (
        df["Price"]
        .astype(str)
        .str.replace("PCTPAR", "")
        .str.strip()
    )

    df["Price"] = pd.to_numeric(
        df["Price"],
        errors="coerce"
    )


    # -------------------------------------
    # Given Yield Cleanup
    # -------------------------------------

    df[yield_col] = pd.to_numeric(
        df[yield_col],
        errors="coerce"
    )

    df["Given_Yield"] = (
        df[yield_col] * 100
    )


    # -------------------------------------
    # Date Conversion
    # -------------------------------------

    df["Maturity date"] = pd.to_datetime(
        df["Maturity date"],
        errors="coerce"
    )


    # -------------------------------------
    # Drop Missing Values
    # -------------------------------------

    df = df.dropna(
        subset=[
            "Coupon",
            "Price",
            "Maturity date",
            "Given_Yield"
        ]
    )


    # -------------------------------------
    # Years to Maturity
    # -------------------------------------

    today = datetime.today()

    df["Years_to_Maturity"] = (
        df["Maturity date"] - today
    ).dt.days / 365

    df = df[
        df["Years_to_Maturity"] > 0
    ]


    # -------------------------------------
    # Bond Parameters
    # -------------------------------------

    FACE_VALUE = 100
    FREQUENCY = 2

    df["Coupon_Payment"] = (
        df["Coupon"]
        * FACE_VALUE
        / FREQUENCY
    )

    df["Periods"] = (
        df["Years_to_Maturity"]
        * FREQUENCY
    ).round().astype(int)


    # -------------------------------------
    # Calculate YTM
    # -------------------------------------

    df["Calculated_YTM"] = df.apply(

        lambda row: compute_ytm(
            row["Price"],
            row["Coupon_Payment"],
            row["Periods"]
        ),

        axis=1
    )


    df = df.dropna(
        subset=["Calculated_YTM"]
    )


    df = df[
        (df["Calculated_YTM"] > 0) &
        (df["Calculated_YTM"] < 15)
    ]


    # -------------------------------------
    # Sort Data
    # -------------------------------------

    df = df.sort_values(
        "Years_to_Maturity"
    )


    # -------------------------------------
    # Return Arrays
    # -------------------------------------

    return (

        df["Years_to_Maturity"].values,

        df["Calculated_YTM"].values,

        df["Given_Yield"].values

    )


# =========================================
# INTERACTIVE COMPARISON PLOT (2 SUBPLOTS)
# =========================================

def create_india_comparison_plot(

        x,
        y_calc,
        y_given,
        smooth_factor=1

):

    # -------------------------------------
    # Sort Values
    # -------------------------------------

    idx = np.argsort(x)

    x = x[idx]
    y_calc = y_calc[idx]
    y_given = y_given[idx]


    # -------------------------------------
    # Smooth Grid
    # -------------------------------------

    x_smooth = np.linspace(

        x.min(),
        x.max(),
        400

    )


    # -------------------------------------
    # Create Splines
    # -------------------------------------

    spline_calc = UnivariateSpline(

        x,
        y_calc,
        s=smooth_factor

    )

    spline_given = UnivariateSpline(

        x,
        y_given,
        s=smooth_factor

    )


    y_calc_smooth = spline_calc(x_smooth)

    y_given_smooth = spline_given(x_smooth)


    # =====================================
    # CREATE SUBPLOTS
    # =====================================

    fig = make_subplots(

        rows=2,
        cols=1,

        shared_xaxes=True,

        subplot_titles=(

            "Raw Yield Comparison",

            "Smoothed Yield Comparison"

        )

    )


    # =====================================
    # TOP PLOT — RAW DATA
    # =====================================

    fig.add_trace(

        go.Scatter(

            x=x,

            y=y_calc,

            mode="lines+markers",

            name="Calculated YTM (Raw)",

            line=dict(
                color="blue",
                width=1
            ),

            opacity=0.6

        ),

        row=1,
        col=1

    )


    fig.add_trace(

        go.Scatter(

            x=x,

            y=y_given,

            mode="lines+markers",

            name="Given Yield (Raw)",

            line=dict(
                color="gray",
                width=1,
                dash="dash"
            ),

            opacity=0.6

        ),

        row=1,
        col=1

    )


    # =====================================
    # BOTTOM PLOT — SMOOTH DATA
    # =====================================

    fig.add_trace(

        go.Scatter(

            x=x_smooth,

            y=y_calc_smooth,

            mode="lines",

            name="Smoothed Calculated YTM",

            line=dict(
                color="blue",
                width=4
            )

        ),

        row=2,
        col=1

    )


    fig.add_trace(

        go.Scatter(

            x=x_smooth,

            y=y_given_smooth,

            mode="lines",

            name="Smoothed Given Yield",

            line=dict(
                color="red",
                width=4
            )

        ),

        row=2,
        col=1

    )


    # =====================================
    # LAYOUT SETTINGS
    # =====================================

    fig.update_layout(

        title="India Government Bond Yield Curve (Raw vs Smoothed)",

        height=700,

        template="plotly_dark",

        legend=dict(
            orientation="h"
        )

    )


    fig.update_xaxes(
        title_text="Years to Maturity",
        row=2,
        col=1
    )


    fig.update_yaxes(
        title_text="Yield (%)",
        row=1,
        col=1
    )

    fig.update_yaxes(
        title_text="Yield (%)",
        row=2,
        col=1
    )


    return fig
# =========================================
# utils_4.py
# CORPORATE 5–10 YEAR BONDS
# RAW POINTS WITH SMOOTH JOINING
# =========================================

import pandas as pd
import numpy as np

from datetime import datetime
from scipy.optimize import fsolve

import plotly.graph_objects as go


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
            0.08
        )[0]

        return ytm * 100

    except:

        return np.nan


# =========================================
# DATA PREPARATION
# =========================================

def prepare_corporate_5_10_data(df):

    df = df.copy()

    # Clean column names

    df.columns = df.columns.str.strip()

    # -------------------------------------
    # FIX DECIMAL FORMAT
    # -------------------------------------

    df["Price_clean"] = (
        pd.to_numeric(
            df["Price(%)"],
            errors="coerce"
        ) * 100
    )

    df["Coupon_clean"] = (
        pd.to_numeric(
            df["Coupon(%)"],
            errors="coerce"
        ) * 100
    )

    df["Maturity_clean"] = pd.to_datetime(
        df["Maturity Date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Price_clean",
            "Coupon_clean",
            "Maturity_clean"
        ]
    )

    # -------------------------------------
    # YEARS TO MATURITY
    # -------------------------------------

    today = datetime.today()

    df["Years_to_Maturity"] = (
        df["Maturity_clean"] - today
    ).dt.days / 365

    df = df[
        df["Years_to_Maturity"] > 0
    ]

    # -------------------------------------
    # BOND PARAMETERS
    # -------------------------------------

    FACE_VALUE = 100
    FREQUENCY = 2

    df["Coupon_Payment"] = (
        df["Coupon_clean"] / 100
        * FACE_VALUE
        / FREQUENCY
    )

    df["Periods"] = (
        df["Years_to_Maturity"]
        * FREQUENCY
    ).round().astype(int)

    # Ensure minimum period

    df["Periods"] = np.maximum(
        df["Periods"],
        1
    )

    # -------------------------------------
    # CALCULATE YTM
    # -------------------------------------

    df["Calculated_YTM"] = df.apply(
        lambda row: compute_ytm(
            row["Price_clean"],
            row["Coupon_Payment"],
            row["Periods"]
        ),
        axis=1
    )

    df = df.dropna(
        subset=["Calculated_YTM"]
    )

    df = df[
        (df["Calculated_YTM"] > 0)
        &
        (df["Calculated_YTM"] < 25)
    ]

    df = df.sort_values(
        "Years_to_Maturity"
    )

    return (

        df["Years_to_Maturity"].values,

        df["Calculated_YTM"].values

    )


# =========================================
# INTERACTIVE SMOOTH JOINED CURVE
# =========================================

def create_corporate_5_10_plot(x, y):

    # Sort values

    idx = np.argsort(x)

    x = x[idx]
    y = y[idx]


    fig = go.Figure()


    fig.add_trace(

        go.Scatter(

            x=x,
            y=y,

            mode="lines+markers",

            name="Calculated YTM",

            line=dict(

                color="yellow",

                width=3,

                shape="spline",

                smoothing=1.2

            ),

            marker=dict(

                size=8,

                color="yellow"

            )

        )

    )


    fig.update_layout(

        title="Corporate Bond Yield Curve (5–10 Year Maturity)",

        xaxis_title="Years to Maturity",

        yaxis_title="Yield (%)",

        height=600,

        template="plotly_dark"

    )


    return fig
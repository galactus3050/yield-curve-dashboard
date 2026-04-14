# =========================================
# utils_3.py
# CORPORATE SHORT — RAW ONLY
# =========================================

import pandas as pd
import numpy as np

from datetime import datetime

import plotly.graph_objects as go


# =========================================
# DATA PREPARATION
# =========================================

def prepare_corporate_short_data(df):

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
        )

        * 100

    )

    df["Coupon_clean"] = (

        pd.to_numeric(
            df["Coupon(%)"],
            errors="coerce"
        )

        * 100

    )


    # -------------------------------------
    # Convert maturity
    # -------------------------------------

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
    # Years to maturity
    # -------------------------------------

    today = datetime.today()

    df["Years_to_Maturity"] = (

        df["Maturity_clean"] - today

    ).dt.days / 365


    df = df[

        df["Years_to_Maturity"] > 0

    ]


    # =====================================
    # SHORT TERM YTM FORMULA
    # =====================================

    FACE_VALUE = 100


    df["Coupon_Amount"] = (

        df["Coupon_clean"] / 100

        * FACE_VALUE

    )


    df["Calculated_YTM"] = (

        (

            df["Coupon_Amount"]

            +

            (

                FACE_VALUE

                - df["Price_clean"]

            )

            /

            df["Years_to_Maturity"]

        )

        /

        (

            (

                FACE_VALUE

                + df["Price_clean"]

            )

            / 2

        )

    ) * 100


    # Remove unrealistic

    df = df[

        (df["Calculated_YTM"] > 0)

        &

        (df["Calculated_YTM"] < 40)

    ]


    # Sort values

    df = df.sort_values(

        "Years_to_Maturity"

    )


    return (

        df["Years_to_Maturity"].values,

        df["Calculated_YTM"].values

    )


# =========================================
# RAW INTERACTIVE PLOT ONLY
# =========================================

def create_corporate_short_plot(x, y):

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

            name="Corporate YTM",

            marker=dict(
                size=8,
                color="cyan"
            ),

            line=dict(
                color="cyan",
                width=2
            )

        )

    )


    fig.update_layout(

        title="Corporate Bond Yield Curve (Short-Term)",

        xaxis_title="Years to Maturity",

        yaxis_title="Yield (%)",

        height=550,

        template="plotly_dark"

    )


    return fig
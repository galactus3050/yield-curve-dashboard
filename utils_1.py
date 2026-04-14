import pandas as pd
import numpy as np

from datetime import datetime
from scipy.optimize import fsolve
from scipy.interpolate import UnivariateSpline

import plotly.graph_objects as go


# =========================================
# TREASURY DATA + YTM
# =========================================

def prepare_treasury_data(df):

    df = df.copy()

    # Convert maturity date

    df["Maturity Date"] = pd.to_datetime(
        df["Maturity Date"],
        format="%b-%Y"
    )

    today = datetime.today()

    df["Years_to_Maturity"] = (
        df["Maturity Date"] - today
    ).dt.days / 365

    df = df[
        df["Years_to_Maturity"] > 0
    ]

    # Bond parameters

    FACE_VALUE = 100
    FREQUENCY = 2

    df["Coupon_Payment"] = (
        df["Coupon (%)"] / 100
        * FACE_VALUE
        / FREQUENCY
    )

    df["Periods"] = (
        df["Years_to_Maturity"]
        * FREQUENCY
    ).round().astype(int)


    # YTM calculation

    def compute_ytm(price, coupon, periods):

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


    df["YTM"] = df.apply(
        lambda row: compute_ytm(
            row["Last Trade"],
            row["Coupon_Payment"],
            row["Periods"]
        ),
        axis=1
    )

    df = df.dropna(subset=["YTM"])

    df = df[
        (df["YTM"] > 0) &
        (df["YTM"] < 15)
    ]

    df = df.sort_values(
        "Years_to_Maturity"
    )

    df = df.iloc[1:]

    return (
        df["Years_to_Maturity"].values,
        df["YTM"].values
    )


# =========================================
# INTERACTIVE SPLINE PLOT
# =========================================

def create_interactive_spline_plot(
        x,
        y,
        smooth_factor=1
):

    # Sort values

    sorted_indices = np.argsort(x)

    x = x[sorted_indices]
    y = y[sorted_indices]


    # Smooth curve

    x_smooth = np.linspace(
        x.min(),
        x.max(),
        400
    )

    spline = UnivariateSpline(
        x,
        y,
        s=smooth_factor
    )

    y_smooth = spline(x_smooth)


    # Create Plotly figure

    fig = go.Figure()


    # Raw curve (dull)

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers",

            name="Bond YTMs (Raw)",

            line=dict(
                color="gray",
                width=1
            ),

            opacity=0.4
        )
    )


    # Smooth curve (strong)

    fig.add_trace(
        go.Scatter(
            x=x_smooth,
            y=y_smooth,

            mode="lines",

            name="Smoothed Yield Curve",

            line=dict(
                color="blue",
                width=4
            )
        )
    )


    # Layout

    fig.update_layout(

        title="Treasury Yield Curve (Raw + Smoothed)",

        xaxis_title="Maturity (Years)",

        yaxis_title="Yield (%)",

        height=550,

        template="plotly_dark"
    )

    return fig
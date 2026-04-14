import streamlit as st

st.title("📘 General Concepts")

st.markdown("""

# Yield Curve

A yield curve shows:

**Maturity vs Yield**

It represents:

- Time to maturity
- Interest rate

---

# Yield to Maturity

Price equals:

Present value of future cash flows.

---

# Why Smoothing?

Raw data:

- noisy
- irregular

Smoothing:

Creates continuous curve.

---

# Why Ignore First Point?

Short maturity bonds:

Can distort curve shape.

So:

First point can be removed.

""")
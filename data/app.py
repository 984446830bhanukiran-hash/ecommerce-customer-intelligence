import streamlit as st
import pandas as pd
import plotly.express as px

# Dashboard configuration
st.set_page_config(
    page_title="E-commerce Customer Intelligence",
    page_icon="🛒",
    layout="wide"
)

# Dashboard title
st.title("🛒 E-commerce Customer Intelligence Dashboard")

st.write(
    "An interactive dashboard for analyzing "
    "customer behaviour and segmentation."
)
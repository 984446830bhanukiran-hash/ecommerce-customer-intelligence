


import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. DASHBOARD CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="E-commerce Customer Intelligence",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 E-commerce Customer Intelligence Dashboard")

st.write(
    "An interactive dashboard for analyzing "
    "customer behaviour and segmentation."
)


# ==========================================
# 2. LOAD CUSTOMER DATA
# ==========================================

@st.cache_data
def load_data():

    df = pd.read_csv(
        "data/processed/customer_segments.csv"
    )

    transactions = pd.read_csv(
        "data/processed/cleaned_online_retail.csv"
    )

    df["CustomerID"] = pd.to_numeric(
        df["CustomerID"], errors="coerce"
    )

    transactions["CustomerID"] = pd.to_numeric(
        transactions["CustomerID"], errors="coerce"
    )

    # Find each customer's most frequent country
    customer_country = (
        transactions.groupby("CustomerID")["Country"]
        .agg(
            lambda x: (
                x.mode().iloc[0]
                if not x.mode().empty
                else "Unknown"
            )
        )
        .reset_index()
    )

    # Merge country information
    df = df.merge(
        customer_country,
        on="CustomerID",
        how="left"
    )

    return df


customer_df = load_data()

st.success("Customer data loaded successfully!")


# ==========================================
# 3. CUSTOMER FILTERS
# ==========================================

st.sidebar.header("Customer Filters")

segments = ["All Segments"] + sorted(
    customer_df["Segment"].dropna().unique().tolist()
)

selected_segment = st.sidebar.selectbox(
    "Select Customer Segment",
    segments
)

countries = ["All Countries"] + sorted(
    customer_df["Country"].dropna().unique().tolist()
)

selected_country = st.sidebar.selectbox(
    "Select Country",
    countries
)

# Apply filters
filtered_df = customer_df.copy()

if selected_segment != "All Segments":
    filtered_df = filtered_df[
        filtered_df["Segment"] == selected_segment
    ]

if selected_country != "All Countries":
    filtered_df = filtered_df[
        filtered_df["Country"] == selected_country
    ]

st.sidebar.write(
    "Customers displayed:",
    filtered_df["CustomerID"].nunique()
)


# ==========================================
# 4. CUSTOMER OVERVIEW
# ==========================================

st.subheader("Customer Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Customers",
        filtered_df["CustomerID"].nunique()
    )

with col2:
    st.metric(
        "Total Orders",
        int(filtered_df["Frequency"].sum())
    )

with col3:
    average_spending = (
        filtered_df["Monetary"].mean()
        if not filtered_df.empty
        else 0
    )

    st.metric(
        "Average Customer Spending",
        f"£{average_spending:,.2f}"
    )


# ==========================================
# 5. CUSTOMER SEGMENT INSIGHTS
# ==========================================

st.subheader("Customer Segment Insights")

if not filtered_df.empty:

    segment_insights = (
        filtered_df.groupby("Segment")
        .agg(
            Total_Customers=("CustomerID", "nunique"),
            Average_Recency=("Recency", "mean"),
            Average_Frequency=("Frequency", "mean"),
            Average_Spending=("Monetary", "mean")
        )
        .round(2)
        .reset_index()
    )

    st.dataframe(
        segment_insights,
        width="stretch"
    )

else:
    st.info("No customer data available for the selected filters.")


# ==========================================
# 6. BUSINESS RECOMMENDATIONS
# ==========================================

st.subheader("Business Recommendations")

recommendations = {
    "Best Customers": (
        "Offer VIP membership, exclusive discounts, "
        "and early access to new products."
    ),

    "Loyal Customers": (
        "Provide loyalty points, reward programs, "
        "and personalized product offers."
    ),

    "At Risk": (
        "Send re-engagement emails, special discounts, "
        "and personalized offers."
    ),

    "Other Customers": (
        "Use welcome offers, product recommendations, "
        "and promotional campaigns to encourage repeat purchases."
    )
}

if not filtered_df.empty:

    for segment in filtered_df["Segment"].dropna().unique():

        st.markdown(f"**{segment}**")

        st.info(
            recommendations.get(
                segment,
                "Analyze customer purchasing behaviour "
                "and create targeted campaigns."
            )
        )

else:
    st.info("No recommendations available for the selected filters.")


# ==========================================
# 7. CUSTOMER SEGMENT DISTRIBUTION
# ==========================================

st.subheader("Customer Segment Distribution")

if not filtered_df.empty:

    segment_counts = (
        filtered_df["Segment"]
        .value_counts()
        .reset_index()
    )

    segment_counts.columns = [
        "Segment",
        "Customers"
    ]

    fig = px.bar(
        segment_counts,
        x="Segment",
        y="Customers",
        color="Segment",
        title="Number of Customers in Each Segment",
        text="Customers"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# 8. CUSTOMER DATASET
# ==========================================

st.subheader("Customer Segmentation Dataset")

st.dataframe(
    filtered_df.head(10),
    width="stretch"
)

st.write(
    "Total Customers:",
    filtered_df["CustomerID"].nunique()
)

# CSV DOWNLOAD BUTTON
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Customer Segmentation CSV",
    data=csv,
    file_name="customer_segments.csv",
    mime="text/csv"
)


# ==========================================
# 9. TOP 10 CUSTOMERS BY SPENDING
# ==========================================

st.subheader("Top 10 Customers by Spending")

if not filtered_df.empty:

    top_customers = filtered_df.nlargest(
        10,
        "Monetary"
    ).copy()

    top_customers["CustomerID"] = (
        top_customers["CustomerID"].astype(str)
    )

    fig = px.bar(
        top_customers,
        x="CustomerID",
        y="Monetary",
        title="Top 10 Customers by Total Spending",
        labels={
            "CustomerID": "Customer ID",
            "Monetary": "Total Spending (£)"
        },
        text_auto=".2s"
    )

    fig.update_layout(
        xaxis_type="category",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# 10. CUSTOMER CLUSTER DISTRIBUTION
# ==========================================

st.subheader("Customer Cluster Distribution")

if not filtered_df.empty:

    cluster_counts = (
        filtered_df["Cluster"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    cluster_counts.columns = [
        "Cluster",
        "Customers"
    ]

    fig = px.pie(
        cluster_counts,
        names="Cluster",
        values="Customers",
        title="Customer Distribution by K-Means Cluster",
        hole=0.4
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# 11. AVERAGE SPENDING BY CLUSTER
# ==========================================

st.subheader("Average Spending by Customer Cluster")

if not filtered_df.empty:

    cluster_spending = (
        filtered_df.groupby("Cluster")["Monetary"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        cluster_spending,
        x="Cluster",
        y="Monetary",
        title="Average Customer Spending by Cluster",
        labels={
            "Cluster": "Customer Cluster",
            "Monetary": "Average Spending (£)"
        },
        text_auto=".2s"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# 12. PURCHASE FREQUENCY BY CLUSTER
# ==========================================

st.subheader("Purchase Frequency by Customer Cluster")

if not filtered_df.empty:

    cluster_frequency = (
        filtered_df.groupby("Cluster")["Frequency"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        cluster_frequency,
        x="Cluster",
        y="Frequency",
        title="Average Purchase Frequency by Cluster",
        labels={
            "Cluster": "Customer Cluster",
            "Frequency": "Average Number of Orders"
        },
        text_auto=".2f"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# 13. CUSTOMER RECENCY BY CLUSTER
# ==========================================

st.subheader("Customer Recency by Cluster")

if not filtered_df.empty:

    cluster_recency = (
        filtered_df.groupby("Cluster")["Recency"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        cluster_recency,
        x="Cluster",
        y="Recency",
        title="Average Customer Recency by Cluster",
        labels={
            "Cluster": "Customer Cluster",
            "Recency": "Average Days Since Last Purchase"
        },
        text_auto=".2f"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# 14. PROJECT INFORMATION
# ==========================================

st.divider()

st.subheader("About This Project")

st.write(
    """
    This E-commerce Customer Intelligence Dashboard
    analyzes customer purchasing behaviour using the
    UCI Online Retail dataset.

    It uses RFM analysis, K-Means clustering, DBSCAN,
    PCA, and data visualization to understand customer
    groups and support business decisions.
    """
)

st.caption(
    "Developed using Python, Pandas, Streamlit and Plotly."
)

"""Step 3: the dashboard. Run with: streamlit run app.py"""
import streamlit as st
import queries as q

st.set_page_config(page_title="Olist sales and customers", layout="wide")
st.title("Where Olist’s sales come from, and who comes back")

monthly = q.run(q.MONTHLY_REVENUE)
rfm = q.segment(q.run(q.RFM))

a, b, c = st.columns(3)
a.metric("Revenue (R$)", f"{monthly['revenue'].sum():,.0f}")
b.metric("Delivered orders", f"{monthly['orders'].sum():,}")
c.metric("Customers who ordered again", f"{(rfm['frequency'] > 1).mean():.1%}")

st.subheader("Monthly revenue")
st.line_chart(monthly, x="month", y="revenue")

st.subheader("Top 10 categories by revenue")
st.bar_chart(q.run(q.TOP_CATEGORIES), x="category", y="revenue", horizontal=True)

st.subheader("Customer segments")
st.dataframe(
    rfm.groupby("segment").agg(customers=("customer", "count"), revenue=("monetary", "sum"))
)

st.subheader("Review score by delivery timing")
st.dataframe(q.run(q.DELIVERY_REVIEWS), hide_index=True)
st.caption("This shows an association, not proof that lateness causes low scores.")

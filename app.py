import streamlit as st
import pandas as pd
from data_processor import get_live_market_data

# Set up webpage configuration
st.set_page_config(page_title="Live Market Analytics Dashboard", layout="wide")

st.title("📈 Automated Market Analytics & Portfolio Dashboard")
st.markdown("This dashboard automatically scrapes live exchange profiles, runs a cleaning pipeline, and computes metrics.")

# Trigger pipeline
with st.spinner("Executing scraper pipeline and parsing HTML..."):
    df = get_live_market_data()

if df is not None:
    # 1. High-level metric highlights
    total_companies = len(df)
    positive_movers = len(df[df['Daily_Change_Percent'] > 0])
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Tracked Entities", f"{total_companies} Stocks")
    col2.metric("Positive Market Movers", f"{positive_movers}")
    col3.metric("Data Pipeline Status", "Active / Clean")
    
    st.divider()
    
    # 2. Interactive Charting
    st.subheader("📊 Performance Vector (Calculated Daily Change %)")
    st.bar_chart(data=df, x='Symbol', y='Daily_Change_Percent')
    
    # 3. Searchable Clean Raw Data Table View
    st.subheader("📋 Scraped & Processed Dataset")
    search_query = st.text_input("Filter companies by name or industry:")
    
    if search_query:
        filtered_df = df[df['Company'].str.contains(search_query, case=False) | df['Company'].str.contains(search_query, case=False)]
    else:
        filtered_df = df
        
    # ✨ FIX: Updated use_container_width=True to the new width='stretch' syntax
    st.dataframe(filtered_df, width='stretch')
    
else:
    st.error("Could not run the data pipeline. Verify network access or target HTML structure.")
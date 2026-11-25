#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 19:33:35 2026

@author: dina.deifallah
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data Ingestion
DATA = Path(__file__).parent.parent / "world_happiness_2023.csv"
df = pd.read_csv(DATA)

df.columns = ['Country','Region','Score','GDP','Social_Support',
              'Life_Expectancy','Freedom','Generosity','Corruption']

# Side bar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)
    

# filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row 
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean()-df['Score'].mean():+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1,'Score')['Country'].values[0])

st.divider()

# create top bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white', title=f'Happiest {top_n} Countries in 2023 - {selected_region}')

fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))


st.plotly_chart(fig, width='stretch', height=600) 

st.divider()

# GDP deviation bar chart with a diverging scale centered on the global median
gdp_median = df['GDP'].median()
chart_df = filtered.copy()
chart_df['GDP deviation'] = chart_df['GDP'] - gdp_median
chart_df = chart_df.sort_values('GDP deviation')
deviation_limit = chart_df['GDP deviation'].abs().max()

deviation_fig = px.bar(
    chart_df,
    x='GDP deviation',
    y='Country',
    orientation='h',
    color='GDP deviation',
    hover_name='Country',
    color_continuous_scale='RdBu',
    color_continuous_midpoint=0,
    range_color=[-deviation_limit, deviation_limit],
    labels={
        'GDP deviation': 'GDP deviation from median'
    },
    title=f'GDP Compared with Global Median - {selected_region}'
)

deviation_fig.add_vline(
    x=0,
    line_dash='dash',
    line_color='grey',
    opacity=0.7
)
deviation_fig.add_annotation(
    x=0,
    y=1,
    xref='x',
    yref='paper',
    text=f'Global median GDP: {gdp_median:.3f}',
    showarrow=True,
    arrowhead=2,
    arrowsize=1,
    arrowcolor='grey',
    ax=50,
    ay=-40,
    bgcolor='white',
    bordercolor='grey'
)
deviation_fig.update_layout(
    template='plotly_white',
    title_font=dict(family='Arial', size=13, color='slategrey')
)

st.plotly_chart(deviation_fig, width='stretch', height=600)

st.divider()
st.caption("Built with Streamlit + Plotly")
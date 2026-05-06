# Heat Transfer Simulator Web App

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from matplotlib.animation import FuncAnimation
import streamlit.components.v1 as components

# Materials and cooling constants
materials = {
    "Copper": 0.25,
    "Aluminum": 0.20,
    "Iron": 0.15,
    "Wood": 0.08,
    "Water": 0.05,
    "Air": 0.02
}

# Page setup
st.set_page_config(page_title="Heat Transfer Simulator", layout="wide")

st.title("🔥 Heat Transfer Simulator")
st.write("Simulate cooling behavior of different materials using Newton’s Law of Cooling.")

# Sidebar inputs
st.sidebar.header("Simulation Controls")

selected = st.sidebar.multiselect(
    "Select Materials",
    options=list(materials.keys()),
    default=["Copper", "Wood"]
)

T0 = st.sidebar.number_input(
    "Initial Temperature (°C)",
    value=100.0
)

Ts = st.sidebar.number_input(
    "Surrounding Temperature (°C)",
    value=25.0
)

time_max = st.sidebar.slider(
    "Simulation Time (seconds)",
    min_value=1,
    max_value=200,
    value=20
)

# Simulation
t = np.linspace(0, time_max, 200)
data = {}

for material in selected:
    k = materials[material]
    T = Ts + (T0 - Ts) * np.exp(-k * t)
    data[material] = T

# DataFrame
df_plot = pd.DataFrame({'Time': t})

for material, temp_curve in data.items():
    df_plot[material] = temp_curve

df_melted = df_plot.melt(
    id_vars=['Time'],
    var_name='Material',
    value_name='Temperature'
)

# Show raw data
st.subheader("Simulation Data")
st.dataframe(df_plot)

# Plotly Interactive Chart
st.subheader("Interactive Cooling Curve")

fig_plotly = px.line(
    df_melted,
    x='Time',
    y='Temperature',
    color='Material',
    title='Cooling Curve Comparison'
)

st.plotly_chart(fig_plotly, use_container_width=True)

# Seaborn Enhanced Plot
st.subheader("Temperature Decay Analysis")

fig1, ax1 = plt.subplots(figsize=(12, 6))
sns.set_style("darkgrid")

sns.lineplot(
    data=df_melted,
    x='Time',
    y='Temperature',
    hue='Material',
    palette='viridis',
    linewidth=2.5,
    ax=ax1
)

ax1.set_title("Temperature Decay Analysis")

st.pyplot(fig1)

# Heatmap
st.subheader("Thermal Gradient Heatmap")

pivot = df_melted.pivot_table(
    index='Time',
    columns='Material',
    values='Temperature'
)

fig2, ax2 = plt.subplots(figsize=(10, 6))

sns.heatmap(
    pivot,
    cmap='coolwarm',
    yticklabels=False,
    ax=ax2
)

ax2.set_title("Thermal Gradient Heatmap")

st.pyplot(fig2)

# Animation
st.subheader("Cooling Animation")

fig_anim, ax_anim = plt.subplots(figsize=(8, 5))
lines = {
    m: ax_anim.plot([], [], label=m)[0]
    for m in selected
}

ax_anim.set_xlim(0, time_max)
ax_anim.set_ylim(
    min(Ts, T0) - 5,
    max(T0, Ts) + 5
)

ax_anim.legend()
ax_anim.set_xlabel("Time")
ax_anim.set_ylabel("Temperature")

def update(frame):
    for m in selected:
        lines[m].set_data(
            t[:frame],
            data[m][:frame]
        )
    return list(lines.values())

anim = FuncAnimation(
    fig_anim,
    update,
    frames=len(t),
    interval=30,
    repeat=False
)

html_anim = anim.to_jshtml()
components.html(html_anim, height=500)

st.success("Simulation Complete ✅")
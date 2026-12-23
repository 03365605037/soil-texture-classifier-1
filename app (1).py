import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from datetime import datetime
import csv
import os

st.set_page_config(page_title="USDA Soil Texture Classifier", page_icon="🌱")

def classify_soil(sand, silt, clay):
    """Educational rule-based USDA textural class classifier."""
    total = sand + silt + clay
    if min(sand, silt, clay) < 0 or max(sand, silt, clay) > 100:
        raise ValueError("Each percentage must be between 0 and 100.")
    if abs(total - 100) > 0.01:
        raise ValueError("Sand, silt, and clay must add up to 100%.")

    if sand >= 85 and (silt + 1.5 * clay) < 15:
        return "Sand"
    if sand >= 70 and sand < 90 and (silt + 1.5 * clay) >= 15 and (silt + 2 * clay) < 30:
        return "Loamy sand"
    if clay >= 40:
        if silt >= 40:
            return "Silty clay"
        if sand >= 45:
            return "Sandy clay"
        return "Clay"
    if clay >= 27:
        if silt >= 40:
            return "Silty clay loam"
        if sand >= 45:
            return "Sandy clay loam"
        return "Clay loam"
    if silt >= 80 and clay < 12:
        return "Silt"
    if silt >= 50 and clay < 27:
        return "Silt loam"
    if clay >= 20 and sand >= 45:
        return "Sandy clay loam"
    if clay >= 7 and sand >= 52:
        return "Sandy loam"
    if clay >= 7 and silt >= 28:
        return "Loam"
    if sand >= 43 and clay < 20:
        return "Sandy loam"
    if sand >= 70 and clay < 15:
        return "Loamy sand"
    if silt >= 50:
        return "Silt loam"
    return "Loam"

def draw_triangle(sand, silt, clay):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.add_patch(Polygon([(0, 0), (100, 0), (50, 86.6)], closed=True,
                         fill=False, linewidth=2))
    for p in range(10, 100, 10):
        y = 0.866 * p
        half = (100-p)/2
        ax.plot([50-half, 50+half], [y, y], color="#cccccc", lw=0.5)
        ax.plot([p, 50+p/2], [0, y], color="#cccccc", lw=0.5)
        ax.plot([100-p, 50+(100-p)/2], [0, y], color="#cccccc", lw=0.5)
    x, y = silt + 0.5*clay, 0.866*clay
    ax.scatter(x, y, s=100, color="crimson", edgecolor="black", zorder=5)
    ax.annotate("Sample", (x, y), xytext=(7, 7), textcoords="offset points")
    ax.text(0, -5, "100% Sand", ha="center")
    ax.text(100, -5, "100% Silt", ha="center")
    ax.text(50, 91, "100% Clay", ha="center")
    ax.set_xlim(-8,108); ax.set_ylim(-10,98); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Sample position on a ternary triangle")
    fig.tight_layout()
    return fig

st.title("🌱 USDA Soil Texture Classification System")
st.write("Enter the sand, silt, and clay percentages from a soil particle-size analysis.")
st.info("The three percentages must add up to 100%. This is an educational rule-based implementation.")

with st.form("soil_form"):
    a, b, c = st.columns(3)
    sand = a.number_input("Sand (%)", 0.0, 100.0, 40.0, 0.5)
    silt = b.number_input("Silt (%)", 0.0, 100.0, 40.0, 0.5)
    clay = c.number_input("Clay (%)", 0.0, 100.0, 20.0, 0.5)
    submitted = st.form_submit_button("Classify soil")

if submitted:
    st.write(f"Total percentage: {sand+silt+clay:.2f}%")
    try:
        result = classify_soil(sand, silt, clay)
        st.success(f"USDA textural class: {result}")
        st.pyplot(draw_triangle(sand, silt, clay))
        if st.button("Save result to CSV"):
            record = [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), sand, silt, clay, result]
            exists = os.path.exists("soil_texture_results.csv")
            with open("soil_texture_results.csv", "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if not exists:
                    writer.writerow(["Date/time", "Sand %", "Silt %", "Clay %", "Texture class"])
                writer.writerow(record)
            st.success("Saved to soil_texture_results.csv")
    except ValueError as e:
        st.error(str(e))

st.subheader("Example samples")
st.table([
    {"Sample":"A","Sand %":40,"Silt %":40,"Clay %":20},
    {"Sample":"B","Sand %":20,"Silt %":20,"Clay %":60},
    {"Sample":"C","Sand %":10,"Silt %":85,"Clay %":5},
    {"Sample":"D","Sand %":90,"Silt %":5,"Clay %":5},
])
st.caption("For boundary cases, verify the result with the official USDA-NRCS calculator.")
st.markdown("[Official USDA-NRCS Soil Texture Calculator](https://www.nrcs.usda.gov/resources/education-and-teaching-materials/soil-texture-calculator)")

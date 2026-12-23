import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from datetime import datetime
import csv
import os

st.set_page_config(
    page_title="Soil Texture Classification System",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Original classification logic ----------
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


# ---------- Soil texture triangle ----------
def draw_triangle(sand, silt, clay):
    """Draw a labelled USDA-style soil texture triangle and plot the entered sample."""
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    vertices = [(0, 0), (100, 0), (50, 86.6)]
    ax.add_patch(Polygon(vertices, closed=True, fill=False,
                         edgecolor="#174b32", linewidth=2.4, zorder=3))

    # 10-percent reference grid.
    for p in range(10, 100, 10):
        y = 0.866 * p
        half = (100 - p) / 2
        ax.plot([50-half, 50+half], [y, y], color="#cbd5cf", lw=0.75, zorder=1)
        ax.plot([p, 50+p/2], [0, y], color="#cbd5cf", lw=0.75, zorder=1)
        ax.plot([100-p, 50+(100-p)/2], [0, y], color="#cbd5cf", lw=0.75, zorder=1)

    # The 12 standard USDA texture-class labels.
    # The marker uses exact ternary coordinates; the class labels are visual guides.
    class_labels = [
        ("Sand", 7, 7), ("Loamy\\nsand", 20, 12),
        ("Sandy\\nloam", 30, 23), ("Loam", 50, 29),
        ("Silt loam", 72, 22), ("Silt", 94, 7),
        ("Sandy clay\\nloam", 32, 43), ("Clay loam", 50, 49),
        ("Silty clay\\nloam", 69, 45), ("Sandy clay", 29, 65),
        ("Clay", 50, 72), ("Silty clay", 72, 65),
    ]
    for label, x_label, y_label in class_labels:
        ax.text(x_label, y_label, label, ha="center", va="center",
                fontsize=8.2, color="#234b35", weight="semibold",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white",
                          edgecolor="none", alpha=0.78), zorder=2)

    # Ternary coordinates: x = silt + clay/2; y = clay * sqrt(3)/2.
    x = silt + 0.5 * clay
    y = 0.866 * clay
    ax.scatter(x, y, s=165, color="#e11d48", edgecolor="white",
               linewidth=1.8, zorder=6)
    ax.annotate(
        f"Your sample\\nSand {sand:g}% | Silt {silt:g}% | Clay {clay:g}%",
        (x, y), xytext=(9, 10), textcoords="offset points",
        fontsize=8, color="#881337", weight="bold",
        bbox=dict(boxstyle="round,pad=0.35", fc="#fff1f2",
                  ec="#fda4af", alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#e11d48", lw=1.1),
        zorder=7
    )

    ax.text(50, -12, "SAND (%) — 100% at left, 0% at right",
            ha="center", va="top", fontsize=9, color="#334155", weight="bold")
    ax.text(-9, 43, "CLAY (%)", rotation=60, ha="center", va="center",
            fontsize=9, color="#334155", weight="bold")
    ax.text(109, 43, "SILT (%)", rotation=-60, ha="center", va="center",
            fontsize=9, color="#334155", weight="bold")
    ax.text(0, -3.5, "100", ha="center", va="top", fontsize=7, color="#475569")
    ax.text(100, -3.5, "0", ha="center", va="top", fontsize=7, color="#475569")
    ax.text(50, 90, "100% CLAY", ha="center", va="bottom",
            fontsize=8, color="#334155", weight="bold")

    ax.set_xlim(-14, 114)
    ax.set_ylim(-16, 98)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("USDA Soil Textural Triangle — 12 Texture Classes",
                 fontsize=13, color="#14532d", pad=15, weight="bold")
    fig.tight_layout()
    return fig


# ---------- Custom interface styling ----------
st.markdown("""
<style>
    .stApp { background: #f5f8f4; }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1450px; }
    .hero {
        background: linear-gradient(115deg, #064e3b 0%, #15803d 65%, #65a30d 100%);
        padding: 1.7rem 2rem; border-radius: 18px; color: white;
        margin-bottom: 1.2rem; box-shadow: 0 5px 18px rgba(20,83,45,.15);
    }
    .hero h1 { color: white; margin: 0; font-size: clamp(1.7rem, 3vw, 2.55rem); }
    .hero p { color: #e6f4e8; margin: .45rem 0 0 0; font-size: 1.03rem; }
    .section-card {
        background: white; border: 1px solid #dce8dc; border-radius: 15px;
        padding: 1.1rem 1.2rem; box-shadow: 0 2px 10px rgba(15, 60, 30, .05);
        min-height: 100%;
    }
    .section-title { color: #14532d; font-size: 1.22rem; font-weight: 750; margin-bottom: .65rem; }
    .result-card {
        background: linear-gradient(135deg, #ecfdf3, #f7fee7);
        border: 1px solid #bbdfc2; border-radius: 15px; padding: 1.25rem;
        text-align: center; margin: .5rem 0 1rem 0;
    }
    .result-label { color: #3f6247; font-size: .95rem; font-weight: 650; }
    .result-value { color: #14532d; font-size: clamp(2rem, 4vw, 2.8rem); font-weight: 850; }
    .muted { color: #64748b; font-size: .9rem; }
    div.stButton > button, div.stFormSubmitButton > button {
        background: #15803d; color: white; border: 0; border-radius: 10px;
        min-height: 2.8rem; font-weight: 700; width: 100%;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background: #166534; color: white; border: 0;
    }
    [data-testid="stSidebar"] { background: #073b2b; }
    [data-testid="stSidebar"] * { color: #f0fdf4; }
    .footer {
        background: #073b2b; color: #e8f5e9; padding: 1.15rem;
        border-radius: 14px; text-align: center; margin-top: 1.6rem;
    }
    .footer small { color: #d1e7d5; }
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🌿 Soil Analyzer")
    st.caption("Agricultural Engineering Project")
    page = st.radio("Navigation", ["🏠 Home", "📘 About the Project", "🧪 Sample Inputs"])
    st.divider()
    st.markdown("**Developed by**")
    st.markdown("Khizar Abbas")
    st.caption("Reg. No. 25PWAGR0954")
    st.caption("UET Peshawar · Third Semester")

# ---------- Header ----------
st.markdown("""
<div class="hero">
    <h1>🌱 Soil Texture Classification System</h1>
    <p>Smart soil analysis for better agricultural decisions</p>
</div>
""", unsafe_allow_html=True)

if page == "📘 About the Project":
    st.markdown("## About this application")
    st.write(
        "This educational application accepts the percentages of sand, silt and clay "
        "and displays a soil-texture class using the rule-based function included in "
        "the original project code."
    )
    st.info(
        "The application does not measure soil. Enter values obtained from a soil "
        "particle-size analysis. Its classification rules are an educational "
        "implementation and should be checked against the official USDA-NRCS "
        "calculator, especially for samples near class boundaries."
    )
    st.markdown("### How it works")
    st.markdown("1. Enter sand, silt and clay percentages.\n2. Confirm that the total is 100%.\n3. Select **Classify Soil Texture**.\n4. Review the class and the sample position on the triangle.")
    st.markdown("[USDA-NRCS Soil Texture Calculator](https://www.nrcs.usda.gov/resources/education-and-teaching-materials/soil-texture-calculator)")

elif page == "🧪 Sample Inputs":
    st.markdown("## Example soil samples")
    st.write("These are demonstration values. Select Home to enter your own sample.")
    st.dataframe([
        {"Sample": "A", "Sand (%)": 40, "Silt (%)": 40, "Clay (%)": 20},
        {"Sample": "B", "Sand (%)": 20, "Silt (%)": 20, "Clay (%)": 60},
        {"Sample": "C", "Sand (%)": 10, "Silt (%)": 85, "Clay (%)": 5},
        {"Sample": "D", "Sand (%)": 90, "Silt (%)": 5, "Clay (%)": 5},
    ], use_container_width=True, hide_index=True)

else:
    st.markdown("### Analyze your soil sample")
    st.markdown(
        '<p class="muted">Enter the three particle-size percentages from your soil analysis. '
        'The total must equal 100%.</p>', unsafe_allow_html=True
    )

    left, middle, right = st.columns([1.05, 1.05, 1.15], gap="large")

    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">✍️ Soil Composition</div>', unsafe_allow_html=True)
        with st.form("soil_form"):
            sand = st.number_input("Sand Percentage (%)", min_value=0.0, max_value=100.0, value=40.0, step=0.5)
            silt = st.number_input("Silt Percentage (%)", min_value=0.0, max_value=100.0, value=40.0, step=0.5)
            clay = st.number_input("Clay Percentage (%)", min_value=0.0, max_value=100.0, value=20.0, step=0.5)
            total = sand + silt + clay
            st.caption(f"Total composition: **{total:.1f}%**")
            submitted = st.form_submit_button("🌱 Classify Soil Texture")
        st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        try:
            result = classify_soil(sand, silt, clay)
            st.session_state["last_result"] = {
                "sand": sand, "silt": silt, "clay": clay,
                "total": total, "class": result
            }
        except ValueError as error:
            st.session_state["last_error"] = str(error)
            st.session_state.pop("last_result", None)
        else:
            st.session_state.pop("last_error", None)

    with middle:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">✅ Classification Result</div>', unsafe_allow_html=True)
        if st.session_state.get("last_error"):
            st.error(st.session_state["last_error"])
            st.markdown("**Check:** each value must be between 0 and 100, and the total must equal 100%.")
        elif st.session_state.get("last_result"):
            data = st.session_state["last_result"]
            st.markdown(
                f'<div class="result-card"><div class="result-label">SOIL TEXTURE CLASS</div>'
                f'<div class="result-value">{data["class"]}</div>'
                f'<div class="muted">Total: {data["total"]:.1f}%</div></div>',
                unsafe_allow_html=True
            )
            st.markdown("**Entered composition**")
            st.progress(data["sand"] / 100, text=f'Sand — {data["sand"]:.1f}%')
            st.progress(data["silt"] / 100, text=f'Silt — {data["silt"]:.1f}%')
            st.progress(data["clay"] / 100, text=f'Clay — {data["clay"]:.1f}%')
            if st.button("💾 Save Result to CSV"):
                record = [
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    data["sand"], data["silt"], data["clay"], data["class"]
                ]
                exists = os.path.exists("soil_texture_results.csv")
                with open("soil_texture_results.csv", "a", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    if not exists:
                        writer.writerow(["Date/time", "Sand %", "Silt %", "Clay %", "Texture class"])
                    writer.writerow(record)
                st.success("Result saved to soil_texture_results.csv")
        else:
            st.info("Your soil texture result will appear here after classification.")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 Soil Texture Triangle</div>', unsafe_allow_html=True)
        if st.session_state.get("last_result"):
            data = st.session_state["last_result"]
            fig = draw_triangle(data["sand"], data["silt"], data["clay"])
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        else:
            st.markdown(
                '<div style="padding:2rem 0;text-align:center;color:#64748b;">'
                'The sample position will be plotted here after you classify your soil.</div>',
                unsafe_allow_html=True
            )
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("### Why soil texture matters")
    a, b, c = st.columns(3)
    a.info("🌱 **Crop planning**\n\nTexture is one factor that influences soil suitability.")
    b.info("💧 **Water management**\n\nTexture affects infiltration and water-holding behaviour.")
    c.info("🚜 **Soil management**\n\nTexture helps describe soil workability and management needs.")

st.markdown("""
<div class="footer">
    <b>Developed by Khizar Abbas</b> &nbsp;|&nbsp; Reg. No. 25PWAGR0954<br>
    <small>Agricultural Engineering · Third Semester · UET Peshawar<br>
    Teacher: Engr. Nazia Arfeen</small>
</div>
""", unsafe_allow_html=True)

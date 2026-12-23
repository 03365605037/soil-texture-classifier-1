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
    """Draw a polished ternary soil-texture chart and mark the entered sample."""
    fig, ax = plt.subplots(figsize=(9, 7.5), facecolor="#f7faf7")
    ax.set_facecolor("#f7faf7")
    left, right, apex = (0, 0), (100, 0), (50, 86.6)

    triangle = Polygon([left, right, apex], closed=True,
                       facecolor="#e8eaff", edgecolor="#3730a3",
                       linewidth=2.8, joinstyle="round", zorder=1)
    ax.add_patch(triangle)

    # Soft colour bands clipped to the triangular plotting area.
    band_colors = ["#dbeafe", "#c7d2fe", "#ddd6fe", "#e9d5ff", "#f3e8ff"]
    for i, color in enumerate(band_colors):
        band = Polygon([(0, i*17.32), (100, i*17.32),
                        (100, (i+1)*17.32), (0, (i+1)*17.32)],
                       closed=True, facecolor=color, edgecolor="none",
                       alpha=0.48, zorder=1.2)
        band.set_clip_path(triangle)
        ax.add_patch(band)

    # Correct ternary grid: clay lines horizontal; sand/silt lines parallel to sides.
    for v in range(10, 100, 10):
        y = 0.866 * v
        half = (100 - v) / 2
        ax.plot([50-half, 50+half], [y, y], color="white",
                lw=1.05, alpha=0.98, zorder=2)

        # Constant sand = v: bottom point (100-v, 0) to left-side point.
        x_left = 50 - v/2
        y_left = 0.866 * (100-v)
        ax.plot([100-v, x_left], [0, y_left], color="white",
                lw=1.0, alpha=0.95, zorder=2)

        # Constant silt = v: bottom point (v, 0) to right-side point.
        x_right = 50 + v/2
        y_right = 0.866 * (100-v)
        ax.plot([v, x_right], [0, y_right], color="white",
                lw=1.0, alpha=0.95, zorder=2)

    # All 12 class names, positioned as a clear visual key inside the triangle.
    class_labels = [
        ("SAND", 7, 5), ("LOAMY\nSAND", 22, 8),
        ("SANDY\nLOAM", 38, 12), ("LOAM", 56, 12),
        ("SILT\nLOAM", 78, 9), ("SILT", 94, 5),
        ("SANDY CLAY\nLOAM", 30, 37), ("CLAY LOAM", 52, 41),
        ("SILTY CLAY\nLOAM", 73, 36), ("SANDY\nCLAY", 32, 59),
        ("CLAY", 51, 70), ("SILTY\nCLAY", 75, 59),
    ]
    for label, x, y in class_labels:
        ax.text(x, y, label, ha="center", va="center",
                fontsize=7.5, fontweight="bold", color="#312e81",
                bbox=dict(boxstyle="round,pad=0.26", facecolor="#ffffff",
                          edgecolor="#a5b4fc", linewidth=0.8, alpha=0.96),
                zorder=5)

    # Sample point: x = silt + 0.5*clay; y = 0.866*clay.
    sample_x = silt + 0.5 * clay
    sample_y = 0.866 * clay
    ax.scatter(sample_x, sample_y, s=210, color="#df514b",
               edgecolor="white", linewidth=2.5, zorder=8)
    ax.annotate(
        f"YOUR SAMPLE\nSand {sand:g}%  |  Silt {silt:g}%  |  Clay {clay:g}%",
        xy=(sample_x, sample_y), xytext=(14, 17), textcoords="offset points",
        fontsize=8.2, fontweight="bold", color="#7f2525",
        bbox=dict(boxstyle="round,pad=0.45", fc="#fff7f5",
                  ec="#e5a29a", linewidth=1.0),
        arrowprops=dict(arrowstyle="-|>", color="#d94b45", lw=1.3),
        zorder=9
    )

    # Axis captions and base scale.
    ax.text(50, -13, "SAND  (%)", ha="center", va="top",
            fontsize=10, fontweight="bold", color="#3730a3")
    ax.text(-13, 43, "CLAY  (%)", rotation=60, ha="center", va="center",
            fontsize=10, fontweight="bold", color="#3730a3")
    ax.text(113, 43, "SILT  (%)", rotation=-60, ha="center", va="center",
            fontsize=10, fontweight="bold", color="#3730a3")
    ax.text(0, -5, "100% SAND", ha="left", va="top",
            fontsize=8.5, fontweight="bold", color="#4338ca")
    ax.text(100, -5, "100% SILT", ha="right", va="top",
            fontsize=8.5, fontweight="bold", color="#6d28d9")
    ax.text(50, 90, "100% CLAY", ha="center", va="bottom",
            fontsize=8.5, fontweight="bold", color="#5b21b6")
    for v in range(10, 100, 10):
        ax.text(100-v, -2.3, str(v), ha="center", va="top",
                fontsize=6.8, color="#6366a8")

    ax.set_xlim(-18, 118)
    ax.set_ylim(-18, 100)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("SOIL TEXTURE TRIANGLE", fontsize=17,
                 fontweight="bold", color="#3730a3", pad=18)
    fig.text(0.5, 0.035, "12 TEXTURAL CLASSES  •  LIVE SAMPLE POSITION",
             ha="center", fontsize=8.5, fontweight="bold", color="#6366a8")
    fig.tight_layout(rect=[0.02, 0.07, 0.98, 0.96])
    return fig


# ---------- Custom interface styling ----------
st.markdown("""
<style>
    :root { --forest:#14532d; --leaf:#16a34a; --mint:#dcfce7; --ink:#163323; }
    .stApp { background: linear-gradient(180deg, #f4fbf5 0%, #ffffff 58%, #f6fbf7 100%); }
    [data-testid="stHeader"] { background: rgba(255,255,255,.72); }
    .block-container { padding-top: 1.25rem; padding-bottom: 2rem; max-width: 1480px; }
    .hero {
        position:relative; overflow:hidden;
        background: linear-gradient(118deg, #064e3b 0%, #15803d 58%, #65a30d 100%);
        padding: 1.8rem 2rem; border-radius: 22px; color: white;
        margin-bottom: 1.25rem; box-shadow: 0 12px 30px rgba(20,83,45,.16);
        animation: riseIn .65s ease-out both;
    }
    .hero:after { content:"🌿"; position:absolute; right:5%; top:-22px; font-size:8rem; opacity:.13; transform:rotate(-18deg); }
    .hero h1 { color: white; margin: 0; font-size: clamp(1.65rem, 3vw, 2.55rem); letter-spacing:-.035em; }
    .hero p { color: #e6f4e8; margin: .5rem 0 0 0; font-size: 1.03rem; }
    .section-card {
        background: rgba(255,255,255,.96); border: 1px solid #dcefe0; border-radius: 18px;
        padding: 1.1rem 1.2rem; box-shadow: 0 5px 18px rgba(15,60,30,.055);
        min-height: 100%; animation: riseIn .7s ease-out both;
        transition: transform .22s ease, box-shadow .22s ease;
    }
    .section-card:hover { transform: translateY(-3px); box-shadow: 0 11px 25px rgba(15,60,30,.10); }
    .section-title { color: #14532d; font-size: 1.22rem; font-weight: 780; margin-bottom: .65rem; }
    .result-card {
        background: linear-gradient(135deg, #ecfdf3, #f7fee7);
        border: 1px solid #bbdfc2; border-radius: 16px; padding: 1.3rem;
        text-align: center; margin: .5rem 0 1rem 0; animation: resultPop .45s ease-out both;
    }
    .result-label { color: #3f6247; font-size: .95rem; font-weight: 700; letter-spacing:.06em; }
    .result-value { color: #14532d; font-size: clamp(2rem, 4vw, 2.8rem); font-weight: 850; }
    .muted { color: #64748b; font-size: .9rem; }
    div.stButton > button, div.stFormSubmitButton > button {
        background: linear-gradient(110deg, #15803d, #22a34a); color: white; border: 0; border-radius: 12px;
        min-height: 2.9rem; font-weight: 750; width: 100%; transition: transform .18s ease, box-shadow .18s ease;
        box-shadow: 0 4px 12px rgba(21,128,61,.17);
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background: linear-gradient(110deg, #166534, #15803d); color: white; border: 0;
        transform: translateY(-2px); box-shadow: 0 7px 16px rgba(21,128,61,.22);
    }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #073b2b, #14532d); }
    [data-testid="stSidebar"] * { color: #f0fdf4; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label { padding:.25rem 0; }
    .footer {
        background: linear-gradient(110deg, #073b2b, #14532d); color: #e8f5e9; padding: 1.2rem;
        border-radius: 16px; text-align: center; margin-top: 1.6rem;
    }
    .footer small { color: #d1e7d5; }
    @keyframes riseIn { from { opacity:0; transform:translateY(12px); } to { opacity:1; transform:translateY(0); } }
    @keyframes resultPop { 0% { opacity:0; transform:scale(.975); } 100% { opacity:1; transform:scale(1); } }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation-duration:.01ms !important; transition-duration:.01ms !important; }
    }
    @media (max-width: 700px) {
        .block-container { padding-left: .8rem; padding-right: .8rem; }
        .hero { padding: 1.35rem 1.1rem; border-radius: 16px; }
        .hero:after { font-size:5rem; right:2%; top:0; }
        .section-card { padding: .9rem; }
    }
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
    <p style="font-size:.78rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin:0 0 .45rem 0;">AGRI-TECH • SOIL ANALYTICS</p>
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

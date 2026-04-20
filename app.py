import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.io as pio
import boto3
import psutil
import uuid
import tempfile
import os
import time
import numpy as np
from reportlab.platypus import Image
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import io
from config import DB_CONFIG, AWS_ACCESS_KEY, AWS_SECRET_KEY, AWS_REGION, S3_BUCKET

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(page_title="AdVision Cricket AI", layout="wide")

st.markdown(
"""
<style>

/* =========================
   🌄 GLOBAL BACKGROUND (KEEP IMAGE BUT SAFE DARK OVERLAY)
========================= */
.stApp {
    background: url("https://images.unsplash.com/photo-1540747913346-19e32dc3e97e")
    no-repeat center center fixed;
    background-size: cover;
}

.stApp::before {
    content: "";
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;

    /* lighter overlay so text is visible */
    background: rgba(0, 0, 0, 0.35);

    z-index: 0;
}

/* keep content above overlay */
.main, .block-container {
    position: relative;
    z-index: 1;
}

/* =========================
   ✨ GLOBAL TEXT FIX (IMPORTANT)
========================= */
html, body, .stApp {
    color: #f8fafc !important;
}

/* Streamlit default text fix */
p, span, label, div {
    color: #f1f5f9 !important;
}

/* headings */
h1, h2, h3, h4 {
    color: #00ffc8 !important;
    text-shadow: 0 0 8px rgba(0,255,200,0.4);
}

/* =========================
   📊 SIDEBAR FIX (WHITE PANEL)
========================= */
section[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.95) !important;
}

/* sidebar text readable */
section[data-testid="stSidebar"] * {
    color: #111827 !important;
}

/* =========================
   ✨ GLOWING BOXES (VISIBLE)
========================= */
section[data-testid="stSidebar"] .card {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 10px;

    box-shadow: 0 0 10px rgba(0,255,200,0.15);
}

/* =========================
   🟢 LED COLORS
========================= */
.led {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    display: inline-block;
}

.green {
    background: #22c55e;
    box-shadow: 0 0 8px #22c55e;
}

.red {
    background: #ef4444;
    box-shadow: 0 0 8px #ef4444;
}

/* =========================
   📊 PLOTLY FIX (IMPORTANT)
========================= */
.js-plotly-plot, .plotly {
    background: transparent !important;
}

</style>
""",
unsafe_allow_html=True
)

st.markdown("""
<style>

@keyframes neonGlow {
    0% { text-shadow: 0 0 5px #00ffc8, 0 0 10px #00ffc8; }
    50% { text-shadow: 0 0 20px #00ffc8, 0 0 40px #00ffc8; }
    100% { text-shadow: 0 0 5px #00ffc8, 0 0 10px #00ffc8; }
}

@keyframes slideIn {
    from { transform: translateY(-40px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

@keyframes pulse {
    0% { transform: scale(1); opacity: 0.8; }
    50% { transform: scale(1.1); opacity: 1; }
    100% { transform: scale(1); opacity: 0.8; }
}

.icon-center svg {
    animation: pulse 2s infinite;
}

.glow-title {
    font-size: 42px;
    font-weight: bold;
    text-align: center;
    color: #00ffc8;
    animation: neonGlow 2s infinite, slideIn 1s ease-out;
}

.subtitle {
    text-align: center;
    color: #cbd5e1;
    font-size: 14px;
    animation: fadeIn 2s ease-in;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.glow-title {
    font-size: 40px;
    font-weight: bold;
    color: white;
    text-align: center;
    text-shadow: 0 0 10px #00ffcc, 0 0 20px #00ffcc;
}

.subtitle {
    font-size: 18px;
    color: #ccc;
    text-align: center;
    margin-bottom: 20px;
}
            

.icon-center {
    display: flex;
    justify-content: center;
    margin-bottom: 10px;
}
</style>
            


<div class="glow-title">🏏 AdVision AI Control Room</div>
<div class="subtitle">Live IPL Ad Intelligence • Real-Time Insights</div>

""", unsafe_allow_html=True)

# =====================================================
# DB CONNECTION
# =====================================================
@st.cache_resource
def get_conn():
    return psycopg2.connect(**DB_CONFIG)

conn = get_conn()

@st.cache_data
def load_data():
    return pd.read_sql("SELECT * FROM brand_detections", conn)

df = load_data()

def debug_db(conn):
    cursor = conn.cursor()

    cursor.execute("SELECT current_database(), current_user;")
    print("DB INFO:", cursor.fetchone())

    cursor.execute("""
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_name = 'brand_detections'
    """)
    print("TABLE LOCATION:", cursor.fetchall())

# =====================================================
# S3
# =====================================================
s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

def get_video_url(key):
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": S3_BUCKET, "Key": key},
        ExpiresIn=3600
    )

# =====================================================
# SIDEBAR CONTROL ROOM
# =====================================================
import psutil
import plotly.graph_objects as go

# =====================================================
# 🧭 PREMIUM WHITE SaaS SIDEBAR
# =====================================================

st.markdown("""
<style>

/* 🎬 Sidebar animation */
section[data-testid="stSidebar"] label {
    font-weight: bold;
}

section[data-testid="stSidebar"] .stRadio > div {
    gap: 8px;
}

section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label {
    background: #f1f5f9;
    padding: 10px;
    border-radius: 10px;
    transition: all 0.3s ease;
    cursor: pointer;
}

/* hover animation */
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label:hover {
    background: #00ffc8;
    color: black !important;
    transform: translateX(5px);
}

/* selected animation */
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label[data-checked="true"] {
    background: #00ffc8;
    color: black !important;
    box-shadow: 0 0 10px #00ffc8;
}

</style>
""", unsafe_allow_html=True)

def get_gpu_usage():
    try:
        import pynvml

        pynvml.nvmlInit()
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)

        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
        mem = pynvml.nvmlDeviceGetMemoryInfo(handle)

        gpu_util = util.gpu
        gpu_mem_used = mem.used / mem.total * 100

        return gpu_util, gpu_mem_used

    except:
        return None, None

st.sidebar.title("⚙️ CONTROL PANEL")

# =====================================================
# 🟢 STATUS LED INDICATORS
# =====================================================

menu = st.sidebar.radio(
    "📌 Navigation",
    ["🏠 Home", "📊 Dashboard", "📤 Upload", "📋 Detection Data", "🎬 Smart Replay", "🤖 AI Chat"]
)

st.sidebar.markdown("### 🟢 SYSTEM STATUS")

st.sidebar.markdown("""
<div class="card">
<span class="led green"></span> Engine Online
<br>
<span class="led green"></span> Database Connected
<br>
<span class="led green"></span> S3 Storage Active
</div>
""", unsafe_allow_html=True)

# =====================================================
# 🖥️ CPU / RAM
# =====================================================
cpu = psutil.cpu_percent(interval=0.5)
ram = psutil.virtual_memory().percent

st.sidebar.markdown("### 📊 SYSTEM LOAD")

st.sidebar.progress(cpu / 100)
st.sidebar.caption(f"CPU Usage: {cpu}%")

st.sidebar.progress(ram / 100)
st.sidebar.caption(f"RAM Usage: {ram}%")

gpu_util, gpu_mem = get_gpu_usage()

st.sidebar.markdown("### 🎮 GPU STATUS")

if gpu_util is not None:

    st.sidebar.markdown(f"""
    <div class="card">
        <span class="led green"></span> GPU Active
        <br><br>
        <b>Compute Load:</b> {gpu_util}%
        <br>
        <b>Memory Load:</b> {gpu_mem:.1f}%
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.progress(gpu_util / 100)

else:
    st.sidebar.markdown(f"""
    <div class="card">
        <span class="led red"></span> GPU Not Detected
        <br>
        Running on CPU Mode
    </div>
    """, unsafe_allow_html=True)


st.sidebar.markdown("---")
st.sidebar.caption("🚀 Premium SaaS Control Panel")

# =====================================================
# DASHBOARD
# =====================================================



if menu == "🏠 Home":
        st.markdown("## 🏏 Welcome to AdVision AI")

# =========================
# ✨ KPI STYLE
# =========================
        st.markdown("""
<style>

@keyframes pulseGlow {
    0% { box-shadow: 0 0 5px #00ffc8; }
    50% { box-shadow: 0 0 25px #00ffc8; }
    100% { box-shadow: 0 0 5px #00ffc8; }
}

.kpi-card {
    background: rgba(0,0,0,0.6);
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    color: white;
    border: 1px solid #00ffc8;
    animation: pulseGlow 2s infinite;
    transition: 0.3s;
}

.kpi-card:hover {
    transform: scale(1.05);
}

.kpi-title {
    font-size: 14px;
    color: #94a3b8;
}

.kpi-value {
    font-size: 30px;
    font-weight: bold;
    color: #00ffc8;
}

</style>
""", unsafe_allow_html=True)

# =========================
# 📊 KPI CALCULATION
# =========================
        total_ads = len(df)
        total_brands = df["brand_name"].nunique()
        total_duration = round(df["duration_sec"].sum(), 2)

        top_brand = df["brand_name"].value_counts().idxmax() if not df.empty else "N/A"

# =========================
# 📊 KPI DISPLAY
# =========================
        c1, c2, c3, c4 = st.columns(4)

        c1.markdown(f"""
<div class="kpi-card">
    <div class="kpi-title">📺 Total Ads</div>
    <div class="kpi-value">{total_ads}</div>
</div>
""", unsafe_allow_html=True)

        c2.markdown(f"""
<div class="kpi-card">
    <div class="kpi-title">🏢 Brands</div>
    <div class="kpi-value">{total_brands}</div>
</div>
""", unsafe_allow_html=True)

        c3.markdown(f"""
<div class="kpi-card">
    <div class="kpi-title">⏱ Duration</div>
    <div class="kpi-value">{total_duration}s</div>
</div>
""", unsafe_allow_html=True)

        c4.markdown(f"""
<div class="kpi-card">
    <div class="kpi-title">🏆 Top Brand</div>
    <div class="kpi-value">{top_brand}</div>
</div>
""", unsafe_allow_html=True)

# =========================
# 🎬 HERO SECTION
# =========================
        st.markdown("### 🎯 What You Can Do")

        st.markdown("""
- 📤 Upload match videos  
- 🎯 Detect brands automatically  
- 📊 Analyze ad performance  
- 🤖 Ask AI for insights  
""")

        st.markdown("### 🚀 Get Started")

        if st.button("👉 Upload Your First Video"):
            st.success("Go to Upload tab from sidebar 🚀")


elif menu == "📤 Upload":

    st.subheader("📤 Upload & Auto Process Video")

    import requests

    option = st.radio(
        "Choose Input Method",
        ["Upload File", "From URL"]
    )

    video_bytes = None
    file_name = None

    # =====================================================
    # 📁 FILE UPLOAD
    # =====================================================
    if option == "Upload File":

        uploaded_file = st.file_uploader(
            "Upload video",
            type=["mp4", "mov", "avi"]
        )

        if uploaded_file:
            video_bytes = uploaded_file.read()
            file_name = uploaded_file.name

            st.video(video_bytes)

    # =====================================================
    # 🌐 URL INPUT
    # =====================================================
    else:

        url = st.text_input("Enter Direct Video URL")

        if url:
            try:
                with st.spinner("⬇ Downloading video..."):
                    res = requests.get(url, stream=True)

                    if res.status_code != 200:
                        st.error("❌ Download failed")
                        st.stop()

                    video_bytes = res.content
                    file_name = url.split("/")[-1]

                st.success("✅ Video Ready")
                st.video(video_bytes)

            except Exception as e:
                st.error(f"Error: {e}")
                st.stop()

    # =====================================================
    # 🚀 AUTO PROCESS (NO BUTTON NEEDED)
    # =====================================================
    if video_bytes is not None:

        st.info("⚡ Auto Processing Started...")

        # -------------------------
        # SAVE TEMP FILE
        # -------------------------
        temp_path = os.path.join(tempfile.gettempdir(), file_name)

        with open(temp_path, "wb") as f:
            f.write(video_bytes)

        # -------------------------
        # UPLOAD TO S3
        # -------------------------
        try:
            s3_key = f"raw-videos/{file_name}"

            s3.upload_file(temp_path, S3_BUCKET, s3_key)

            st.success(f"☁ Uploaded to S3 → {s3_key}")

        except Exception as e:
            st.error(f"S3 Upload failed: {e}")
            st.stop()

# =====================================================
# 🚀 RUN DETECTION (CLEAN FIXED VERSION)
# =====================================================

        from detection_placement import  classify_placement
        import cv2

        import random

        def detect_brands(frame):
            """
            TEMP MOCK DETECTOR (replace with YOLO later)
            """

            h, w, _ = frame.shape

            return [
            {
            "x_center": random.randint(0, w),
            "y_center": random.randint(0, h),
            "box_area": random.randint(1000, 8000),
            "width": random.randint(50, 200),
            "height": random.randint(50, 200),
            "brand_name": random.choice(["PAYTM", "TATA", "Jio","Gulf","Dream11","VIVO", "BYJU'S", "CRED", "MRF", "CEAT", "AMAZON", "Flipkart", "Swiggy", "Zomato", "Ola", "Uber", "Redmi", "Realme", "Boat", "Lenskart" ])
            }
        ]

# -------------------------
# INIT UI PROGRESS FIRST
# -------------------------
        progress = st.progress(0)
        status = st.empty()

        status.write("🎬 Loading video frame...")

# -------------------------
# READ FRAME
# -------------------------
        cap = cv2.VideoCapture(temp_path)
        success, frame = cap.read()

        if not success:
            st.error("❌ Could not read video")
            st.stop()

        progress.progress(20)

# -------------------------
# DETECTION
# -------------------------
        status.write("🔍 Detecting brands...")
        boxes = detect_brands(frame)

        progress.progress(50)

# -------------------------
# CLASSIFICATION
# -------------------------
        status.write("🧠 Classifying placements...")

        detections = []

        for box in boxes:

            result = classify_placement(
        box["x_center"],
        box["y_center"],
        box["box_area"],
        box["width"],
        box["height"]
    )

            detections.append(result)

        progress.progress(80)

        st.success(f"🎯 {len(detections)} ads detected")
        # -------------------------
        # QUICK PREVIEW
        # -------------------------
        st.markdown("### 🎬 Quick Preview")

        for det in detections[:3]:

            try:
                video_url = get_video_url(s3_key)  # use uploaded raw video
                st.video(video_url)
            except:
                st.warning("Preview not available")


elif menu == "📊 Dashboard":

    def transparent_fig(fig):
        fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",   # inside chart
        paper_bgcolor="rgba(0,0,0,0)",  # outside chart
        font=dict(color="#f1f5f9")
    )

        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(showgrid=False)

        return fig

    st.subheader("📊 Advanced Brand Analytics")


    brand_filter = st.multiselect("Select Brand", df["brand_name"].unique())
    if brand_filter:
        df = df[df["brand_name"].isin(brand_filter)]

    if df.empty:
        st.warning("No data available")
    else:

        # =====================================================
        # 🧠 KPI ROW (TOP)
        # =====================================================
        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Ads", len(df))
        c2.metric("Brands", df["brand_name"].nunique())
        c3.metric("Avg Duration", round(df["duration_sec"].mean(), 2))
        c4.metric("Max Duration", round(df["duration_sec"].max(), 2))

        # =====================================================
        # 📊 ROW 1 — BAR + PIE
        # =====================================================
        col1, col2 = st.columns(2)
        col3, col4 = st.columns(2)
        col5, col6 = st.columns(2)


    with col1:
        st.markdown("### 🏆 Brand Leaderboard")

        brand_counts = df["brand_name"].value_counts().reset_index()
        brand_counts.columns = ["Brand", "Ads"]

        fig = px.bar(brand_counts, x="Brand", y="Ads", text="Ads")
        st.plotly_chart(transparent_fig(fig), use_container_width=True)


    with col2:
        st.markdown("### 📍 Placement Distribution")

        placement = df["placement"].value_counts().reset_index()
        placement.columns = ["Placement", "Count"]

        fig2 = px.pie(
        placement,
        names="Placement",
        values="Count",
        hole=0.4
    )
        st.plotly_chart(transparent_fig(fig2), use_container_width=True)


# =====================================================
# 📈 ROW 2 — TIME SERIES
# =====================================================
    with col3:
        st.markdown("### ⏱ Ads Over Match Timeline")

        timeline = df.copy()

# try convert safely
        timeline["match_moment"] = pd.to_numeric(
        timeline["match_moment"], errors="coerce"
)

# fallback if everything becomes NaN    
        if timeline["match_moment"].isna().all():
            timeline = timeline.reset_index()
            x_axis = "index"
        else:
            x_axis = "match_moment"

        fig3 = px.line(
    timeline.sort_values(x_axis),
    x=x_axis,
    y="duration_sec",
    color="brand_name",
    markers=True
)

        st.plotly_chart(transparent_fig(fig3), use_container_width=True)


# =====================================================
# 🔥 ROW 3 — HEATMAP
# =====================================================
    with col4:
        st.markdown("### 🔥 Brand vs Placement Heatmap")

        heatmap = df.groupby(["brand_name", "placement"]).size().reset_index(name="count")

        fig4 = px.density_heatmap(
        heatmap,
    x="brand_name",
    y="placement",
    z="count",
    text_auto=True
)

        st.plotly_chart(transparent_fig(fig4), use_container_width=True)


# =====================================================
# 📊 ROW 4 — DURATION DISTRIBUTION
# =====================================================
    with col5:
        st.markdown("### ⏳ Ad Duration Distribution")

        fig5 = px.histogram(df, x="duration_sec", nbins=20)

        st.plotly_chart(transparent_fig(fig5), use_container_width=True)


# =====================================================
# 🎯 ROW 5 — TOP PLACEMENT BY BRAND
# =====================================================
    with col6:
        st.markdown("### 🎯 Top Placement per Brand")

        top_place = df.groupby(["brand_name", "placement"]).size().reset_index(name="count")

        fig6 = px.bar(
        top_place,
    x="brand_name",
    y="count",
    color="placement",
    barmode="group"
)

        st.plotly_chart(transparent_fig(fig6), use_container_width=True)


# =====================================================
# CLIPS
# =====================================================
elif menu == "🎬 Smart Replay":

    st.subheader("🎬 Smart Ad Replay with AI Insights")

    # -------------------------
    # 🔹 BRAND SELECT
    # -------------------------
    brands = df["brand_name"].dropna().unique()
    selected_brand = st.selectbox("Select Brand", brands)

    brand_df = df[df["brand_name"] == selected_brand]

    if brand_df.empty:
        st.warning("No data for this brand")
        st.stop()

    # -------------------------
    # 📊 INSIGHTS
    # -------------------------
    st.markdown("### 📊 Brand Insights")

    avg_conf = brand_df["confidence"].mean()
    total_time = brand_df["duration_sec"].sum()

    c1, c2 = st.columns(2)
    c1.metric("Avg Confidence", round(avg_conf, 2))
    c2.metric("Total Ad Time", round(total_time, 2))

    st.markdown(f"### 🎯 Showing Ads for: {selected_brand}")

    # Remove duplicate clips
    brand_df = brand_df.drop_duplicates(subset=["chunk_s3key"])

    # -------------------------
    # 🔥 SMART S3 VIDEO FETCH
    # -------------------------
    def get_video_url_safe(row):
        key = row["chunk_s3key"]

    # 1️⃣ Try direct key
        try:
            return get_video_url(key)
        except:
            pass

    # 2️⃣ Smart fallback search
        try:
            prefix = f"ad_clips/{row['brand_name'].replace(' ', '_')}/"

            response = s3.list_objects_v2(
            Bucket=S3_BUCKET,
            Prefix=prefix
        )

            if "Contents" not in response:
                return None

            best_key = None
            min_diff = 9999

            for obj in response["Contents"]:
                s3_key = obj["Key"]

                try:
                    name = s3_key.split("/")[-1].replace(".mp4", "")
                    parts = name.split("_")

                    s, e = int(parts[-2]), int(parts[-1])

                    diff = abs(s - int(row["start_time_sec"])) + abs(e - int(row["end_time_sec"]))

                    if diff < min_diff:
                        min_diff = diff
                        best_key = s3_key

                except:
                    continue

            if best_key:
                return get_video_url(best_key)

        except Exception as e:
            print("Fallback error:", e)

        return None

    # -------------------------
    # 🎥 VIDEO DISPLAY
    # -------------------------
    brand_df = brand_df.sort_values("confidence", ascending=False).head(10)

    for _, row in brand_df.iterrows():

        with st.container():

            col1, col2 = st.columns([2, 1])

            # 🎥 VIDEO
            with col1:
                video_url = get_video_url_safe(row)

            if video_url:
                st.video(video_url)
                st.markdown(f"[▶ Open Video]({video_url})")
            else:
                st.error("❌ Video not found in S3")

            # 📊 DETAILS
            with col2:
                st.markdown(f"""
                **📌 Placement:** {row['placement']}  
                **⏱ Duration:** {round(row['duration_sec'],2)} sec  
                **🎯 Confidence:** {round(row['confidence'],2)}  
                """)

                st.progress(min(float(row["confidence"]), 1.0))

    # -------------------------
    # 📈 EXTRA ANALYTICS
    # -------------------------
    st.markdown("### 📈 Placement Breakdown")

    placement_counts = brand_df["placement"].value_counts().reset_index()
    placement_counts.columns = ["Placement", "Count"]

    fig = px.pie(
        placement_counts,
        names="Placement",
        values="Count",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)


elif menu == "📋 Detection Data":

    st.subheader("📋 Brand Detection Dataset Explorer")


   
    def generate_pdf(df):

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer)

        elements = []
        styles = getSampleStyleSheet()

    # =====================================================
    # 🏟️ WATERMARK STYLE HEADER
    # =====================================================

        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib import colors

        title_style = ParagraphStyle(
    name="CenteredTitle",
    fontSize=22,
    textColor=colors.HexColor("#00AEEF"),
    alignment=TA_CENTER,   # ✅ THIS CENTERS IT
    spaceAfter=10
)

        subtitle_style = ParagraphStyle(
    name="CenteredSubtitle",
    fontSize=12,
    textColor=colors.grey,
    alignment=TA_CENTER,   # ✅ CENTER SUBTITLE TOO
)

        title = Paragraph("🏏 IPL BROADCAST ANALYTICS REPORT", title_style)
        subtitle = Paragraph("Jio Hotstar AdVision | Live Match Intelligence Feed", subtitle_style)

        elements.append(title)
        elements.append(subtitle)
        elements.append(Spacer(1, 15))

    # =====================================================
    # 🏆 PLAYER OF THE MATCH BRAND
    # =====================================================
        potm = df["brand_name"].value_counts().idxmax()

        potm_box = Paragraph(
        f"🏆 Player of the Match Brand: <b>{potm}</b>",
        styles["Heading2"]
    )

        elements.append(potm_box)
        elements.append(Spacer(1, 15))

    # =====================================================
    # 📊 KPI SCORECARD
    # =====================================================
        kpi = [
        ["Metric", "Value"],
        ["Total Ads", len(df)],
        ["Brands", df["brand_name"].nunique()],
        ["Total Duration", round(df["duration_sec"].sum(), 2)]
    ]

        kpi_table = Table(kpi)
        kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#111827")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#E0F2FE")),
    ]))

        elements.append(kpi_table)
        elements.append(Spacer(1, 15))

    # =====================================================
    # 📊 HEATMAP DATA (AD INTENSITY)
    # =====================================================
        heatmap = df.groupby(["brand_name", "placement"]).size().reset_index(name="count")

        elements.append(Paragraph("📊 Ad Intensity Heatmap (Brand vs Placement)", styles["Heading2"]))
        elements.append(Spacer(1, 10))

        heatmap_data = [["Brand", "Placement", "Intensity"]] + heatmap.values.tolist()

        heat_table = Table(heatmap_data)

        heat_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#EF4444")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#FFF7ED")),
    ]))

        elements.append(heat_table)
        elements.append(Spacer(1, 15))

    # =====================================================
    # 🏆 TOP 10 BRANDS (LEADERBOARD)
    # =====================================================
        top = df["brand_name"].value_counts().head(10).reset_index()
        top.columns = ["Brand", "Ads"]

        elements.append(Paragraph("🏆 IPL 10 BRANDS Leaderboard", styles["Heading2"]))
        elements.append(Spacer(1, 10))

        table = Table([top.columns.tolist()] + top.values.tolist())
        table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2563EB")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#F1F5F9")),
    ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

    # =====================================================
    # 📺 BROADCAST STYLE SUMMARY
    # =====================================================
        summary = Paragraph(
        """
        📺 BROADCAST INSIGHT:<br/>
        • Match shows strong dominance of top brands<br/>
        • Mid-tier brands struggle for visibility<br/>
        • Placement strategy heavily impacts ad reach<br/>
        """,
        styles["Normal"]
    )

        elements.append(summary)

    # =====================================================
    # BUILD PDF
    # =====================================================
        doc.build(elements)
        buffer.seek(0)

        return buffer
    # =============================
    # FILTERS
    # =============================
    col1, col2 = st.columns(2)

    with col1:
        brand_filter = st.selectbox(
            "Select by Brand",
            ["All"] + list(df["brand_name"].dropna().unique())
        )

    with col2:
        placement_filter = st.selectbox(
            "Select by Placement",
            ["All"] + list(df["placement"].dropna().unique())
        )

    filtered_df = df.copy()

    if brand_filter != "All":
        filtered_df = filtered_df[filtered_df["brand_name"] == brand_filter]

    if placement_filter != "All":
        filtered_df = filtered_df[filtered_df["placement"] == placement_filter]

    # =============================
    # SUMMARY METRICS
    # =============================
    # =====================================================
# ⚡ LIVE INSIGHTS (BLINKING IPL STYLE)
# =====================================================
    st.markdown("### ⚡ Live Match Insights")

    total_ads = len(filtered_df)
    total_brands = filtered_df["brand_name"].nunique()
    total_duration = round(filtered_df["duration_sec"].sum(), 2)

    top_brand = (
        filtered_df["brand_name"].value_counts().idxmax()
        if not filtered_df.empty else "N/A"
)

# 🔥 CSS for blinking glow cards
    st.markdown("""
<style>

@keyframes blinkGlow {
    0% { box-shadow: 0 0 5px #00ffc8; }
    50% { box-shadow: 0 0 20px #00ffc8; }
    100% { box-shadow: 0 0 5px #00ffc8; }
}

.insight-box {
    background: rgba(0,0,0,0.6);
    border-radius: 12px;
    padding: 18px;
    text-align: center;
    color: #ffffff;
    animation: blinkGlow 1.5s infinite;
    border: 1px solid #00ffc8;
}

.insight-title {
    font-size: 13px;
    color: #94a3b8;
}

.insight-value {
    font-size: 26px;
    font-weight: bold;
    color: #00ffc8;
}

</style>
""", unsafe_allow_html=True)

# 📊 Layout
    c1, c2, c3, c4 = st.columns(4)

    c1.markdown(f"""
<div class="insight-box">
    <div class="insight-title">📺 Total Ads</div>
    <div class="insight-value">{total_ads}</div>
</div>
""", unsafe_allow_html=True)

    c2.markdown(f"""
<div class="insight-box">
    <div class="insight-title">🏢 Brands</div>
    <div class="insight-value">{total_brands}</div>
</div>
""", unsafe_allow_html=True)

    c3.markdown(f"""
<div class="insight-box">
    <div class="insight-title">⏱ Duration</div>
    <div class="insight-value">{total_duration}s</div>
</div>
""", unsafe_allow_html=True)

    c4.markdown(f"""
<div class="insight-box">
    <div class="insight-title">🏆 Top Brand</div>
    <div class="insight-value">{top_brand}</div>
</div>
""", unsafe_allow_html=True)
    # =============================
    # TABLE VIEW
    # =============================
    st.markdown("### 📋 Detection Records")

    st.dataframe(
        filtered_df.sort_values("match_moment", ascending=False),
        use_container_width=True
    )

    # =============================
    # DOWNLOAD OPTION
    # =============================

    st.markdown("### ⬇️ Download Dataset")

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    col1, col2 = st.columns(2)

# ============================
# CSV DOWNLOAD
# ============================
    with col1:
        st.download_button(
        label="📥 Download CSV",
        data=csv_data,
        file_name="brand_detection_data.csv",
        mime="text/csv"
    )

# ============================
# PDF DOWNLOAD
# ============================
    with col2:
        pdf_buffer = generate_pdf(filtered_df)

        st.download_button(
        label="📄 Download PDF Report",
        data=pdf_buffer,
        file_name="brand_detection_report.pdf",
        mime="application/pdf"
    )

# =====================================================
# AI CHAT
# =====================================================
else:

    st.subheader("🤖 AI Query & Insights")

    q = st.text_input("Ask")

    if st.button("Ask") and q:
        from rag_sql import answer_query
        st.success(answer_query(q, conn))



st.markdown('<div style="text-align:center;color:#aaa;margin-top:20px;">© 2026 AdVision Analytics | Built with Streamlit & AI</div>', unsafe_allow_html=True)
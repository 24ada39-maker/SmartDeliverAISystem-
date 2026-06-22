import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import os

# ── Configuration & CSS ──────────────────────────────────────────────────
st.set_page_config(page_title="Location-Based Recommendations", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
/* Base Theme: Modern Dark/Sleek */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #0f172a;
    background-image: radial-gradient(circle at top right, rgba(56, 189, 248, 0.05), transparent 40%),
                      radial-gradient(circle at bottom left, rgba(99, 102, 241, 0.05), transparent 40%);
    color: #e2e8f0;
    font-family: 'Inter', sans-serif;
}

/* Typography & Headers */
h1, h2, h3, h4 { color: #f8fafc !important; font-weight: 800 !important; letter-spacing: -0.5px; }
.section-header { 
    font-size: 1.7rem; font-weight: 700; color: #f8fafc; 
    border-bottom: 1px solid rgba(255, 255, 255, 0.08); 
    padding-bottom: 10px; margin-bottom: 30px; margin-top: 10px;
    display: flex; align-items: center; gap: 10px;
}
.section-header span { color: #38bdf8; }

/* Premium Glassmorphism Cards */
.glass-card {
    background: #1e293b;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 16px;
    padding: 30px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2), 0 2px 4px -2px rgba(0, 0, 0, 0.2);
    transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
    margin-bottom: 25px;
}
.glass-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
    border-color: rgba(56, 189, 248, 0.3);
}

/* ── 1. Centered Step Indicator ── */
.step-wrapper { display: flex; justify-content: center; width: 100%; margin-bottom: 50px; }
.step-indicator {
    display: inline-flex; align-items: center; gap: 15px; background: rgba(15, 23, 42, 0.5);
    padding: 15px 30px; border-radius: 50px; border: 1px solid rgba(255,255,255,0.05);
    box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
}
.step-dot {
    width: 32px; height: 32px; border-radius: 50%; background: #0f172a; border: 2px solid #334155;
    display: flex; align-items: center; justify-content: center; font-weight: 700; color: #64748b; font-size: 0.95rem;
    transition: all 0.4s ease;
}
.step-label { color: #64748b; font-size: 0.9rem; font-weight: 600; margin-left: 8px; white-space: nowrap; }
.step-item { display: flex; align-items: center; }
.step-item.active .step-dot { 
    background: linear-gradient(135deg, #38bdf8, #2563eb); border-color: transparent; color: white; 
    box-shadow: 0 0 15px rgba(56, 189, 248, 0.4); transform: scale(1.15); 
}
.step-item.active .step-label { color: #f8fafc; font-weight: 700; }
.step-item.completed .step-dot { background: #10b981; border-color: transparent; color: white; }
.step-item.completed .step-label { color: #34d399; }
.step-line { height: 2px; width: 25px; background: #334155; margin: 0 5px; }
.step-line.completed { background: #10b981; }

/* ── 2. Input Box Styling ── */
div[data-baseweb="input"] > div {
    background-color: #F3F6FA !important; border-radius: 12px !important;
    border: 1px solid #e2e8f0 !important; padding: 2px 8px !important; transition: all 0.3s ease;
}
div[data-baseweb="input"] > div:focus-within {
    border-color: #38bdf8 !important; box-shadow: 0 0 0 4px rgba(56, 189, 248, 0.1) !important;
}
input[type="text"] { color: #0f172a !important; font-weight: 500 !important; font-size: 1.05rem !important; }
input[type="text"]::placeholder { color: #94a3b8 !important; }
.stTextInput label { color: #cbd5e1 !important; font-weight: 600 !important; font-size: 0.95rem !important; margin-bottom: 5px !important; }

/* ── 3. Navigation Button Styling ── */
button[kind="primary"] {
    background: linear-gradient(135deg, #2563eb, #38bdf8) !important; color: white !important;
    border: none !important; border-radius: 12px !important; padding: 12px 24px !important;
    font-size: 1.1rem !important; font-weight: 700 !important; box-shadow: 0 4px 14px 0 rgba(56, 189, 248, 0.39) !important;
    transition: all 0.3s ease !important; width: 100% !important;
}
button[kind="primary"]:hover { transform: translateY(-2px) !important; box-shadow: 0 6px 20px rgba(56, 189, 248, 0.5) !important; }

button[kind="secondary"] {
    background: rgba(255, 255, 255, 0.03) !important; color: #94a3b8 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important; border-radius: 12px !important;
    padding: 12px 24px !important; font-size: 1.05rem !important; font-weight: 600 !important;
    transition: all 0.3s ease !important; width: 100% !important;
}
button[kind="secondary"]:hover { background: rgba(255, 255, 255, 0.08) !important; color: #f8fafc !important; border-color: rgba(255, 255, 255, 0.2) !important; }

/* ── Status Alerts & Misc ── */
.alert-box { padding: 18px 24px; border-radius: 12px; margin-bottom: 25px; font-weight: 700; font-size: 1.15rem; display: flex; align-items: center; gap: 12px; }
.alert-error { background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.2); color: #fca5a5; }

.prod-title { font-size: 1.1rem; font-weight: 700; color: #f8fafc; margin-bottom: 10px; line-height: 1.4; }
.prod-price { font-size: 1.5rem; color: #10b981; font-weight: 800; margin-bottom: 10px; }
.prod-rating { color: #fbbf24; font-size: 1.05rem; font-weight: 700; }
.badge { background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.2); color: #34d399; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 700; }

.progress-container { width: 100%; background: rgba(0,0,0,0.3); border-radius: 10px; margin: 10px 0; overflow: hidden; }
.progress-bar { height: 6px; background: linear-gradient(90deg, #38bdf8, #818cf8); border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# ── State Management ─────────────────────────────────────────────────────
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'product' not in st.session_state:
    st.session_state.product = "Samsung Washing Machine 8kg"
if 'pincode' not in st.session_state:
    st.session_state.pincode = "636007"

def next_step():
    if st.session_state.step < 5:
        st.session_state.step += 1

def prev_step():
    if st.session_state.step > 1:
        st.session_state.step -= 1

# ── Wizard Step Indicator ────────────────────────────────────────────────
def render_step_indicator(current):
    steps = ["Search", "Deliverability", "Recommendations", "Nearby", "Analytics"]
    html = '<div class="step-wrapper"><div class="step-indicator">'
    for i, label in enumerate(steps, 1):
        status = "completed" if i < current else ("active" if i == current else "")
        html += f'<div class="step-item {status}"><div class="step-dot">{i}</div><div class="step-label">{label}</div></div>'
        if i < 5:
            line_cls = "completed" if i < current else ""
            html += f'<div class="step-line {line_cls}"></div>'
    html += '</div></div>'
    st.markdown(html, unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center; margin-top: 20px; margin-bottom: 20px; font-size: 2.8rem; background: linear-gradient(90deg, #f8fafc, #94a3b8); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>Intelligent Recommender</h1>", unsafe_allow_html=True)
render_step_indicator(st.session_state.step)

# ── Helper for Navigation Buttons ────────────────────────────────────────
def render_navigation(show_back=True):
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col_space, col2 = st.columns([1, 4, 1.5])
    with col1:
        if show_back:
            st.button("⬅️ Previous", on_click=prev_step, type="secondary", use_container_width=True)
    with col2:
        if st.session_state.step < 5:
            st.button("Next Step ➡️", on_click=next_step, type="primary", use_container_width=True)
        else:
            st.button("Start Over 🔄", on_click=lambda: st.session_state.update(step=1), type="primary", use_container_width=True)

# ── PAGE 1: Search ───────────────────────────────────────────────────────
if st.session_state.step == 1:
    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        # Replaced the broken HTML wrapper with native styling layout
        st.markdown("<h2 style='text-align: center; margin-top:0; font-size: 2.2rem;'>🏠 Product Search</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #94a3b8; font-size: 1.1rem; margin-bottom: 40px;'>Enter a product and your location to analyze local availability.</p>", unsafe_allow_html=True)
        
        st.session_state.product = st.text_input("🔍 Product Name", st.session_state.product)
        st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)
        st.session_state.pincode = st.text_input("📍 Delivery Pincode", st.session_state.pincode)
        
        st.markdown("<div style='margin-top: 40px;'></div>", unsafe_allow_html=True)
        st.button("🚀 Analyze Availability", on_click=next_step, type="primary", use_container_width=True)

# ── PAGE 2: Deliverability Result ────────────────────────────────────────
elif st.session_state.step == 2:
    st.markdown('<div class="section-header"><span>🚚</span> Deliverability Analysis</div>', unsafe_allow_html=True)
    
    col_result, col_ai = st.columns([1.5, 1], gap="large")
    with col_result:
        st.markdown('<div class="alert-box alert-error">❌ Product Not Deliverable to your Location</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="glass-card">
            <h3 style="margin-top: 0; color: #f8fafc; font-size: 1.5rem;">{st.session_state.product}</h3>
            <div style="font-size: 1.1rem; color: #94a3b8; margin-bottom: 20px;">📍 <b>Destination:</b> Pincode {st.session_state.pincode}</div>
            <div style="color: #fca5a5; font-size: 1.05rem; padding: 20px; background: rgba(239, 68, 68, 0.05); border-radius: 12px; border: 1px solid rgba(239, 68, 68, 0.2);">
                ⚠️ <b>Failure Reason:</b> The nearest fulfillment center is out of stock, and cross-zonal shipping exceeds maximum allowed SLA.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_ai:
        st.markdown(f"""
        <div class="glass-card" style="text-align: center; display: flex; flex-direction: column; justify-content: center;">
            <h4 style='margin-top: 0; margin-bottom: 10px; color: #94a3b8;'>AI Confidence Score</h4>
        </div>
        """, unsafe_allow_html=True)
        # Note: Render Plotly chart separately to avoid nesting in unclosed HTML
        fig = go.Figure(data=[go.Pie(
            labels=['Fail', 'Success'], values=[88, 12], hole=.75, marker_colors=['#ef4444', '#10b981'], textinfo='none'
        )])
        fig.update_layout(
            showlegend=False, margin=dict(t=10, b=10, l=10, r=10), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            height=220, annotations=[dict(text='88%<br><span style="font-size:14px; color:#94a3b8;">Failure Prob.</span>', x=0.5, y=0.5, font_size=28, font_family="Inter", font_weight="bold", showarrow=False, font_color="white")]
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    render_navigation(show_back=True)

# ── PAGE 3: Live Recommendations ─────────────────────────────────────────
elif st.session_state.step == 3:
    st.markdown('<div class="section-header"><span>🤖</span> Smart Alternatives</div>', unsafe_allow_html=True)
    
    with st.spinner("Scraping live data from Flipkart..."):
        try:
            from core.flipkart_scraper import search_flipkart
            live_recs = search_flipkart(st.session_state.product, limit=3)
        except Exception:
            live_recs = []

    if not live_recs:
        st.warning("Could not connect to Flipkart. Please skip to the next step.")
    else:
        rcols = st.columns(3, gap="large")
        for i, rec in enumerate(live_recs):
            with rcols[i]:
                sim_score = 94 - (i * 2) 
                st.markdown(f"""
                <div class="glass-card" style="display: flex; flex-direction: column; height: 100%;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px;">
                        <span class="badge">✅ In Stock</span>
                        <span style="color: #38bdf8; font-weight: 800; font-size: 1.1rem; background: rgba(56, 189, 248, 0.1); padding: 4px 10px; border-radius: 8px;">{sim_score}% Match</span>
                    </div>
                    <div style="text-align: center; margin-bottom: 25px; height: 160px; display: flex; align-items: center; justify-content: center;">
                        <img src="{rec['image']}" style="max-height: 150px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.3);">
                    </div>
                    <div class="prod-title" style="flex-grow: 1;">{rec['name'][:55]}...</div>
                    <div class="prod-price">{rec['price']}</div>
                    <div class="prod-rating" style="margin-bottom: 20px;">⭐ {rec['rating']}</div>
                    <div style="margin-top: 10px; width: 100%;">
                        <div style="display: flex; justify-content: space-between; font-size: 0.85rem; color: #94a3b8; margin-bottom: 8px; font-weight: 600;">
                            <span>Intent Score</span>
                            <span>{sim_score}%</span>
                        </div>
                        <div class="progress-container" style="margin: 0; height: 6px;">
                            <div class="progress-bar" style="width: {sim_score}%; height: 6px;"></div>
                        </div>
                    </div>
                    <a href="{rec['link']}" target="_blank" style="text-decoration: none; margin-top: 25px; display: block;">
                        <div style="background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); color: #f59e0b; text-align: center; padding: 12px; border-radius: 12px; font-weight: 700; transition: all 0.3s ease;">
                            🛒 View on Flipkart
                        </div>
                    </a>
                </div>
                """, unsafe_allow_html=True)
                
    render_navigation(show_back=True)

# ── PAGE 4: Interactive Map ──────────────────────────────────────────────
elif st.session_state.step == 4:
    st.markdown('<div class="section-header"><span>📍</span> Nearby Fulfillment Centers</div>', unsafe_allow_html=True)
    st.markdown(f"<p style='color: #94a3b8; font-size: 1.1rem; margin-bottom: 30px;'>Physical locations currently stocking: <b><span style='color: #f8fafc;'>{st.session_state.product}</span></b></p>", unsafe_allow_html=True)
    
    col_list, col_map = st.columns([1, 1.8], gap="large")
    with col_list:
        # Complete string for list to avoid unclosed HTML tags
        html_list = '<div class="glass-card" style="height: 100%;"><h4 style="margin-top:0; color:#f8fafc; margin-bottom: 20px;">Available Locations</h4>'
        locs = [
            {"name": "Coimbatore Hub", "dist": 142, "stock": 12},
            {"name": "Bangalore Central", "dist": 205, "stock": 18},
            {"name": "Chennai Port", "dist": 326, "stock": 9}
        ]
        for loc in locs:
            html_list += f'<div style="padding: 20px 0; border-bottom: 1px solid rgba(255,255,255,0.05);">'
            html_list += f'<div style="font-weight: 700; font-size: 1.15rem; color: #f8fafc; margin-bottom: 8px;">🏢 {loc["name"]}</div>'
            html_list += f'<div style="display: flex; justify-content: space-between; align-items: center;">'
            html_list += f'<span style="color: #94a3b8; font-size: 0.95rem;">📏 {loc["dist"]} km route</span>'
            html_list += f'<span style="color: #10b981; font-weight: 800; background: rgba(16, 185, 129, 0.1); padding: 4px 10px; border-radius: 8px;">📦 {loc["stock"]} Units</span>'
            html_list += f'</div></div>'
        html_list += "</div>"
        st.markdown(html_list, unsafe_allow_html=True)
        
    with col_map:
        st.markdown("<div style='margin-bottom: 10px; font-weight: bold; color: #f8fafc;'>Route Visualization</div>", unsafe_allow_html=True)
        m = folium.Map(location=[12.0, 78.0], zoom_start=7, tiles="CartoDB dark_matter")
        folium.Marker([11.6643, 78.1460], popup="Salem (You)", icon=folium.Icon(color="blue", icon="user")).add_to(m)
        folium.Marker([11.0168, 76.9558], popup="Coimbatore (142km)", icon=folium.Icon(color="green")).add_to(m)
        folium.Marker([12.9716, 77.5946], popup="Bangalore (205km)", icon=folium.Icon(color="green")).add_to(m)
        folium.Marker([13.0827, 80.2707], popup="Chennai (326km)", icon=folium.Icon(color="green")).add_to(m)
        folium.PolyLine([[11.6643, 78.1460], [11.0168, 76.9558]], color="#38bdf8", dash_array="5").add_to(m)
        folium.PolyLine([[11.6643, 78.1460], [12.9716, 77.5946]], color="#38bdf8", dash_array="5").add_to(m)
        folium.PolyLine([[11.6643, 78.1460], [13.0827, 80.2707]], color="#38bdf8", dash_array="5").add_to(m)
        st_folium(m, height=450, use_container_width=True, returned_objects=[])

    render_navigation(show_back=True)

# ── PAGE 5: Analytics & Reset ────────────────────────────────────────────
elif st.session_state.step == 5:
    st.markdown('<div class="section-header"><span>📊</span> Analytics Dashboard</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <style>
    .metric-box { background: #1e293b; padding: 40px 20px; border-radius: 20px; text-align: center; border: 1px solid rgba(255,255,255,0.05); box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2); transition: transform 0.3s; }
    .metric-box:hover { transform: translateY(-5px); box-shadow: 0 10px 25px -5px rgba(0,0,0,0.3); border-color: rgba(56, 189, 248, 0.2); }
    .metric-val { font-size: 4rem; font-weight: 800; line-height: 1; margin-bottom: 15px; background: linear-gradient(135deg, #38bdf8, #2563eb); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .metric-title { font-size: 1.1rem; color: #94a3b8; font-weight: 700; text-transform: uppercase; letter-spacing: 1.5px; }
    </style>
    """, unsafe_allow_html=True)
    
    c1, c2, c3, c4 = st.columns(4, gap="large")
    with c1: st.markdown('<div class="metric-box"><div class="metric-val">1000</div><div class="metric-title">Products</div></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="metric-box"><div class="metric-val" style="background: linear-gradient(135deg, #34d399, #059669); -webkit-background-clip: text;">488</div><div class="metric-title">Deliverable</div></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="metric-box"><div class="metric-val" style="background: linear-gradient(135deg, #fb7185, #e11d48); -webkit-background-clip: text;">512</div><div class="metric-title">Failing SLA</div></div>', unsafe_allow_html=True)
    with c4: st.markdown('<div class="metric-box"><div class="metric-val" style="background: linear-gradient(135deg, #818cf8, #4f46e5); -webkit-background-clip: text;">15</div><div class="metric-title">Hubs</div></div>', unsafe_allow_html=True)
    
    st.markdown("<div style='margin-top: 50px;'></div>", unsafe_allow_html=True)
    
    st.markdown('<div class="glass-card"><h4 style="margin-top:0; margin-bottom:20px;">Regional Capacity Overview</h4></div>', unsafe_allow_html=True)
    wh_data = pd.DataFrame({'Warehouse': ['Coimbatore Hub', 'Bangalore Central', 'Chennai Port'], 'Stock': [12, 18, 9]})
    fig_bar = px.bar(wh_data, x='Stock', y='Warehouse', orientation='h', color='Stock', color_continuous_scale="Blues")
    fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white', family='Inter'), margin=dict(t=10, b=10, l=10, r=10), height=300)
    st.plotly_chart(fig_bar, use_container_width=True)
    
    render_navigation(show_back=True)

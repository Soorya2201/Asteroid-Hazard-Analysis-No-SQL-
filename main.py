import streamlit as st
import pandas as pd
import json
import pickle
import os

# Try to import custom modules, if they fail, show error
try:
    from custom_parser import custom_json_load, extract_neo_data, extract_secondary_data
    from operations import NeoOperations, load_pickle_data
except ImportError as e:
    st.error(f"Missing module: {e}")
    st.stop()

# Page config
st.set_page_config(
    page_title="Asteroid Analytics",
    page_icon="✨",
    layout="wide"
)

# Dark theme with starfield background

st.markdown("""
<style>
@keyframes twinkle {
    0%, 100% { opacity: 0.4; }
    50% { opacity: 1; }
}

@keyframes comet1 {
    0% { opacity: 0; transform: translate(-100px, 50px); }
    10% { opacity: 0.8; }
    100% { opacity: 0; transform: translate(150vw, -50px); }
}

@keyframes comet2 {
    0% { opacity: 0; transform: translate(-50px, 100px); }
    15% { opacity: 0.6; }
    100% { opacity: 0; transform: translate(120vw, -80px); }
}

@keyframes shooting-star {
    0% { opacity: 0; transform: translateX(0) translateY(0); }
    5% { opacity: 1; }
    100% { opacity: 0; transform: translateX(300px) translateY(-300px); }
}

body {
    background-color: #020814;
    color: #e0f4ff;
}

.stApp {
    background-color: #020814;
}

[data-testid="stAppViewContainer"] {
    background: 
        url('https://images.unsplash.com/photo-1419242902214-272b3f66ee7a?w=1920&q=80') center/cover fixed,
        linear-gradient(180deg, rgba(2, 8, 20, 0.85) 0%, rgba(10, 22, 40, 0.85) 50%, rgba(2, 8, 20, 0.85) 100%);
    background-blend-mode: overlay;
}

.main {
    background-color: transparent;
    position: relative;
}

/* Dense starfield layer */
.main::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image: 
        /* Bright twinkling stars */
        radial-gradient(2px 2px at 8% 15%, white, transparent),
        radial-gradient(1.5px 1.5px at 15% 8%, #e0f4ff, transparent),
        radial-gradient(2px 2px at 22% 25%, white, transparent),
        radial-gradient(1.5px 1.5px at 28% 12%, #c9d6ff, transparent),
        radial-gradient(2px 2px at 35% 30%, white, transparent),
        radial-gradient(1.5px 1.5px at 42% 18%, #e0f4ff, transparent),
        radial-gradient(2px 2px at 48% 35%, white, transparent),
        radial-gradient(1.5px 1.5px at 55% 22%, #d4e4ff, transparent),
        radial-gradient(2px 2px at 62% 40%, white, transparent),
        radial-gradient(1.5px 1.5px at 68% 28%, #e0f4ff, transparent),
        radial-gradient(2px 2px at 75% 45%, white, transparent),
        radial-gradient(1.5px 1.5px at 82% 32%, #c9d6ff, transparent),
        radial-gradient(2px 2px at 88% 50%, white, transparent),
        radial-gradient(1.5px 1.5px at 92% 38%, #e0f4ff, transparent),
        
        /* Medium stars */
        radial-gradient(1.2px 1.2px at 5% 55%, #c9d6ff, transparent),
        radial-gradient(1.2px 1.2px at 12% 48%, white, transparent),
        radial-gradient(1.2px 1.2px at 18% 62%, #e0f4ff, transparent),
        radial-gradient(1.2px 1.2px at 25% 58%, #d4e4ff, transparent),
        radial-gradient(1.2px 1.2px at 32% 68%, white, transparent),
        radial-gradient(1.2px 1.2px at 38% 65%, #c9d6ff, transparent),
        radial-gradient(1.2px 1.2px at 45% 72%, #e0f4ff, transparent),
        radial-gradient(1.2px 1.2px at 52% 78%, white, transparent),
        radial-gradient(1.2px 1.2px at 58% 85%, #d4e4ff, transparent),
        radial-gradient(1.2px 1.2px at 65% 75%, #c9d6ff, transparent),
        radial-gradient(1.2px 1.2px at 72% 88%, white, transparent),
        radial-gradient(1.2px 1.2px at 78% 82%, #e0f4ff, transparent),
        radial-gradient(1.2px 1.2px at 85% 92%, #d4e4ff, transparent),
        radial-gradient(1.2px 1.2px at 92% 95%, white, transparent),
        
        /* Small scattered stars */
        radial-gradient(0.8px 0.8px at 10% 70%, white, transparent),
        radial-gradient(0.8px 0.8px at 20% 65%, #e0f4ff, transparent),
        radial-gradient(0.8px 0.8px at 30% 75%, #c9d6ff, transparent),
        radial-gradient(0.8px 0.8px at 40% 80%, white, transparent),
        radial-gradient(0.8px 0.8px at 50% 85%, #d4e4ff, transparent),
        radial-gradient(0.8px 0.8px at 60% 90%, #e0f4ff, transparent),
        radial-gradient(0.8px 0.8px at 70% 95%, white, transparent),
        radial-gradient(0.8px 0.8px at 80% 88%, #c9d6ff, transparent),
        radial-gradient(0.8px 0.8px at 90% 78%, #e0f4ff, transparent),
        
        /* Tiny depth stars */
        radial-gradient(0.5px 0.5px at 7% 42%, rgba(255, 255, 255, 0.6), transparent),
        radial-gradient(0.5px 0.5px at 17% 52%, rgba(224, 244, 255, 0.5), transparent),
        radial-gradient(0.5px 0.5px at 27% 47%, rgba(201, 214, 255, 0.6), transparent),
        radial-gradient(0.5px 0.5px at 37% 57%, rgba(255, 255, 255, 0.5), transparent),
        radial-gradient(0.5px 0.5px at 47% 63%, rgba(212, 228, 255, 0.6), transparent),
        radial-gradient(0.5px 0.5px at 57% 53%, rgba(224, 244, 255, 0.5), transparent),
        radial-gradient(0.5px 0.5px at 67% 43%, rgba(255, 255, 255, 0.6), transparent),
        radial-gradient(0.5px 0.5px at 77% 67%, rgba(201, 214, 255, 0.5), transparent),
        radial-gradient(0.5px 0.5px at 87% 73%, rgba(224, 244, 255, 0.6), transparent);
    background-repeat: repeat;
    background-size: 600px 600px;
    background-attachment: fixed;
    pointer-events: none;
    z-index: 0;
    animation: twinkle 3s ease-in-out infinite;
}

/* Constellation patterns */
.main::after {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image: 
        /* Big Dipper constellation */
        linear-gradient(48deg, transparent 18%, rgba(100, 180, 255, 0.3) 18.5%, rgba(100, 180, 255, 0.3) 19%, transparent 19.5%),
        linear-gradient(-25deg, transparent 19%, rgba(100, 180, 255, 0.25) 19.4%, rgba(100, 180, 255, 0.25) 19.8%, transparent 20.2%),
        
        /* Orion Belt */
        linear-gradient(90deg, transparent 48%, rgba(150, 200, 255, 0.25) 48.3%, rgba(150, 200, 255, 0.25) 48.7%, transparent 49%),
        linear-gradient(85deg, transparent 50%, rgba(150, 200, 255, 0.2) 50.3%, rgba(150, 200, 255, 0.2) 50.6%, transparent 51%),
        
        /* Cassiopeia W shape */
        linear-gradient(125deg, transparent 70%, rgba(120, 190, 255, 0.22) 70.3%, rgba(120, 190, 255, 0.22) 70.6%, transparent 71%),
        linear-gradient(55deg, transparent 72%, rgba(120, 190, 255, 0.2) 72.3%, rgba(120, 190, 255, 0.2) 72.5%, transparent 73%),
        
        /* Random connecting lines */
        linear-gradient(35deg, transparent 32%, rgba(100, 200, 255, 0.15) 32.3%, rgba(100, 200, 255, 0.15) 32.5%, transparent 33%),
        linear-gradient(145deg, transparent 58%, rgba(130, 190, 255, 0.18) 58.2%, rgba(130, 190, 255, 0.18) 58.5%, transparent 59%),
        
        /* Nebula clouds - subtle */
        radial-gradient(ellipse 400px 300px at 25% 30%, rgba(80, 120, 200, 0.08), transparent 70%),
        radial-gradient(ellipse 350px 250px at 70% 65%, rgba(100, 80, 180, 0.06), transparent 65%),
        radial-gradient(ellipse 300px 200px at 85% 20%, rgba(60, 140, 220, 0.07), transparent 70%),
        radial-gradient(ellipse 280px 220px at 15% 80%, rgba(90, 110, 200, 0.05), transparent 65%);
    background-repeat: repeat;
    background-size: 800px 800px;
    background-attachment: fixed;
    pointer-events: none;
    z-index: 0;
    opacity: 0.7;
}

/* Comet 1 */
.stApp::before {
    content: '✦';
    position: fixed;
    top: 10%;
    left: -100px;
    font-size: 16px;
    color: rgba(255, 220, 150, 0.8);
    text-shadow: 0 0 10px rgba(255, 220, 150, 0.6), -10px 5px 20px rgba(255, 220, 150, 0.3);
    animation: comet1 15s ease-in infinite;
    pointer-events: none;
    z-index: 1;
}

/* Comet 6 */
[data-testid="stSidebar"]::before {
    content: '✵';
    position: fixed;
    top: 50%;
    left: -70px;
    font-size: 13px;
    color: rgba(255, 210, 180, 0.72);
    text-shadow: 0 0 10px rgba(255, 210, 180, 0.5), -10px 5px 15px rgba(255, 210, 180, 0.28);
    animation: comet6 19s ease-in infinite 6s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 7 */
[data-testid="stSidebar"]::after {
    content: '✦';
    position: fixed;
    top: 15%;
    left: -90px;
    font-size: 17px;
    color: rgba(190, 220, 255, 0.76);
    text-shadow: 0 0 11px rgba(190, 220, 255, 0.55), -11px 6px 17px rgba(190, 220, 255, 0.3);
    animation: comet7 21s ease-in infinite 10s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 8 */
[data-testid="stToolbar"]::before {
    content: '✧';
    position: fixed;
    top: 35%;
    left: -55px;
    font-size: 14px;
    color: rgba(200, 180, 255, 0.74);
    text-shadow: 0 0 9px rgba(200, 180, 255, 0.52), -9px 5px 14px rgba(200, 180, 255, 0.29);
    animation: comet8 16s ease-in infinite 4s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 9 */
[data-testid="stToolbar"]::after {
    content: '✺';
    position: fixed;
    top: 80%;
    left: -75px;
    font-size: 16px;
    color: rgba(220, 240, 255, 0.7);
    text-shadow: 0 0 10px rgba(220, 240, 255, 0.5), -10px 5px 16px rgba(220, 240, 255, 0.27);
    animation: comet9 23s ease-in infinite 14s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 10 */
[data-testid="stVerticalBlock"]::before {
    content: '★';
    position: fixed;
    top: 45%;
    left: -65px;
    font-size: 13px;
    color: rgba(255, 225, 200, 0.73);
    text-shadow: 0 0 9px rgba(255, 225, 200, 0.51), -9px 5px 14px rgba(255, 225, 200, 0.28);
    animation: comet10 20s ease-in infinite 7s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 2 */
.stApp::after {
    content: '★';
    position: fixed;
    top: 40%;
    left: -50px;
    font-size: 14px;
    color: rgba(200, 230, 255, 0.7);
    text-shadow: 0 0 8px rgba(200, 230, 255, 0.5), -8px 4px 15px rgba(200, 230, 255, 0.25);
    animation: comet2 20s ease-in infinite 5s;
    pointer-events: none;
    z-index: 1;
}
/* Comet 2 */
.stApp::after {
    content: '★';
    position: fixed;
    top: 40%;
    left: -50px;
    font-size: 14px;
    color: rgba(200, 230, 255, 0.7);
    text-shadow: 0 0 8px rgba(200, 230, 255, 0.5), -8px 4px 15px rgba(200, 230, 255, 0.25);
    animation: comet2 20s ease-in infinite 5s;
    pointer-events: none;
    z-index: 1;
}

/* ADD THESE NEW COMETS BELOW: */

/* Comet 3 */
[data-testid="stHeader"]::before {
    content: '✺';
    position: fixed;
    top: 60%;
    left: -80px;
    font-size: 18px;
    color: rgba(180, 220, 255, 0.75);
    text-shadow: 0 0 12px rgba(180, 220, 255, 0.6), -12px 6px 18px rgba(180, 220, 255, 0.3);
    animation: comet3 18s ease-in infinite 8s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 4 */
[data-testid="stHeader"]::after {
    content: '✦';
    position: fixed;
    top: 25%;
    left: -60px;
    font-size: 12px;
    color: rgba(255, 200, 180, 0.8);
    text-shadow: 0 0 10px rgba(255, 200, 180, 0.5), -10px 5px 16px rgba(255, 200, 180, 0.25);
    animation: comet4 22s ease-in infinite 12s;
    pointer-events: none;
    z-index: 1;
}

/* Comet 5 */
[data-testid="stAppViewContainer"]::before {
    content: '✧';
    position: fixed;
    top: 75%;
    left: -40px;
    font-size: 15px;
    color: rgba(220, 200, 255, 0.7);
    text-shadow: 0 0 9px rgba(220, 200, 255, 0.5), -9px 5px 14px rgba(220, 200, 255, 0.3);
    animation: comet5 17s ease-in infinite 3s;
    pointer-events: none;
    z-index: 1;
}

/* ADD THESE ANIMATION KEYFRAMES AT THE TOP with other @keyframes: */

@keyframes comet3 {
    0% { opacity: 0; transform: translate(-80px, 120px); }
    12% { opacity: 0.7; }
    100% { opacity: 0; transform: translate(130vw, -90px); }
}

@keyframes comet4 {
    0% { opacity: 0; transform: translate(-60px, 80px); }
    10% { opacity: 0.8; }
    100% { opacity: 0; transform: translate(140vw, -70px); }
}

@keyframes comet5 {
    0% { opacity: 0; transform: translate(-40px, 100px); }
    15% { opacity: 0.65; }
    100% { opacity: 0; transform: translate(125vw, -85px); }
}

@keyframes comet6 {
    0% { opacity: 0; transform: translate(-70px, 90px); }
    8% { opacity: 0.75; }
    100% { opacity: 0; transform: translate(145vw, -75px); }
}

@keyframes comet7 {
    0% { opacity: 0; transform: translate(-90px, 110px); }
    12% { opacity: 0.7; }
    100% { opacity: 0; transform: translate(135vw, -95px); }
}

@keyframes comet8 {
    0% { opacity: 0; transform: translate(-55px, 70px); }
    10% { opacity: 0.8; }
    100% { opacity: 0; transform: translate(150vw, -60px); }
}

@keyframes comet9 {
    0% { opacity: 0; transform: translate(-75px, 95px); }
    14% { opacity: 0.65; }
    100% { opacity: 0; transform: translate(128vw, -82px); }
}

@keyframes comet10 {
    0% { opacity: 0; transform: translate(-65px, 85px); }
    11% { opacity: 0.78; }
    100% { opacity: 0; transform: translate(142vw, -78px); }
}
/* Shooting stars */
@keyframes shooting-star-1 {
    0% { opacity: 0; transform: translate(0, 0); }
    3% { opacity: 1; }
    100% { opacity: 0; transform: translate(400px, -400px); }
}

@keyframes shooting-star-2 {
    0% { opacity: 0; transform: translate(0, 0); }
    3% { opacity: 1; }
    100% { opacity: 0; transform: translate(350px, -350px); }
}
            
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data' not in st.session_state:
    st.session_state.data = None
if 'ops' not in st.session_state:
    st.session_state.ops = None

# HEADER

st.title("Asteroid Analytics")
st.markdown(" Asteroid Hazard Intelligence Platform")
st.divider()

# SIDEBAR

with st.sidebar:
    st.header("LOAD DATA")
    
    # JSON upload
    json_file = st.file_uploader("JSON File", type=["json"])
    if json_file:
        try:
            filepath = json_file.name
            parsed_data = custom_json_load(filepath)
            if parsed_data:
                clean_data = extract_neo_data(parsed_data)
                st.session_state.data = clean_data
                st.session_state.ops = NeoOperations(clean_data)
                st.success(f"✅ Loaded {len(clean_data)} records")
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    # Pickle upload
    pkl_file = st.file_uploader("Pickle File", type=["pkl"])
    if pkl_file:
        try:
            filepath = pkl_file.name
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
            st.session_state.data = data
            st.session_state.ops = NeoOperations(data)
            st.success(f"✅ Loaded {len(data)} records")
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    # Sample data
    if st.button("⭐ USE SAMPLE DATA", use_container_width=True):
        if os.path.exists("asteroids.pkl"):
            data = load_pickle_data("asteroids.pkl")
            if data:
                st.session_state.data = data
                st.session_state.ops = NeoOperations(data)
                st.success(f"✅ Loaded {len(data)} records")
        else:
            st.warning("Sample file not found")
    
    st.divider()

    st.subheader("Secondary Dataset (For Join)")
    secondary_json = st.file_uploader("Secondary JSON File", type=["json"], key="secondary_json")
    if secondary_json:
        try:
            json_content = secondary_json.read()
            parsed_data = json.loads(json_content)
            clean_data = extract_secondary_data(parsed_data)
            st.session_state.secondary_data = clean_data
            st.success(f"✅ Loaded {len(clean_data)} secondary records")
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    st.divider()
    
    if st.session_state.data:
        st.info(f"📊 {len(st.session_state.data)} records loaded")
    else:
        st.warning("⚠️ No data loaded")

    if st.session_state.get('secondary_data'):
        st.info(f"📋 {len(st.session_state.secondary_data)} secondary records loaded")


# MAIN TABS

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Visualizations",
    "🔍 Filter",
    "📋 Project",
    "📈 Aggregate",
    "🔄 Sort & Distinct",
    "🔗 Join",
    "📑 Dataset"
])


# TAB 1: VISUALIZATIONS

with tab1:
    st.header("Interactive Analytics Dashboard")
    
    if st.session_state.data:
        data = st.session_state.data
        
        # Metrics
        hazardous_count = len([a for a in data if a.get('is_potentially_hazardous_asteroid')])
        safe_count = len(data) - hazardous_count
        sizes = [a.get('min_estimated_diameter_km', 0) for a in data if a.get('min_estimated_diameter_km') is not None]
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total", len(data))
        col2.metric("Hazardous", hazardous_count)
        col3.metric("Safe", safe_count)
        
        st.divider()
        
        # Pie chart
        try:
            import plotly.graph_objects as go
            import plotly.express as px
            
            # 1. Pie chart
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Hazardous', 'Safe'],
                values=[hazardous_count, safe_count],
                marker=dict(colors=['#FF6B9D', '#00D9FF'])
            )])
            fig_pie.update_layout(
                title="🛰️ Hazard Classification",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0f4ff')
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
            st.divider()
            
            # 2. Size Distribution Histogram
            fig_hist = go.Figure(data=[go.Histogram(
                x=sizes,
                nbinsx=25,
                marker=dict(color="#BDB73E", line=dict(color="#CAC6C7", width=1))
            )])
            fig_hist.update_layout(
                title="📊 Asteroid Size Distribution (Min Diameter)",
                xaxis_title="Min Diameter (km)",
                yaxis_title="Frequency",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0f4ff'),
                showlegend=False
            )
            st.plotly_chart(fig_hist, use_container_width=True)
            
            st.divider()
            
            # 3. Scatter Plot: Diameter vs Magnitude
            col1, col2 = st.columns(2)
            
            with col1:
                diameters = [a.get('min_estimated_diameter_km', 0) for a in data]
                magnitudes = [a.get('absolute_magnitude_h', 0) for a in data]
                hazard_status = [a.get('is_potentially_hazardous_asteroid', False) for a in data]
                
                fig_scatter = go.Figure(data=[go.Scatter(
                    x=diameters,
                    y=magnitudes,
                    mode='markers',
                    marker=dict(
                        size=8,
                        color=["#E45A92" if h else "#E9E3DF" for h in hazard_status],
                        opacity=0.7,
                        line=dict(width=1, color='white')
                    ),
                    text=[f"Hazardous: {h}" for h in hazard_status],
                    hovertemplate='<b>Diameter:</b> %{x:.4f} km<br><b>Magnitude:</b> %{y:.2f}<br>%{text}<extra></extra>'
                )])
                fig_scatter.update_layout(
                    title="📍 Diameter vs Magnitude",
                    xaxis_title="Min Diameter (km)",
                    yaxis_title="Absolute Magnitude",
                    height=400,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#e0f4ff'),
                    showlegend=False
                )
                st.plotly_chart(fig_scatter, use_container_width=True)
            
            with col2:
                # 4. Bar chart: Count by orbiting body
                orbiting_bodies = [a.get('orbiting_body', 'Unknown') for a in data]
                body_counts = pd.Series(orbiting_bodies).value_counts()
                
                fig_bar = go.Figure(data=[go.Bar(
                    x=body_counts.index,
                    y=body_counts.values,
                    marker=dict(color='#FF6B9D', line=dict(color='#4b5563', width=1))
                )])
                fig_bar.update_layout(
                    title="🌍 Asteroids by Orbiting Body",
                    xaxis_title="Orbiting Body",
                    yaxis_title="Count",
                    height=400,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#e0f4ff'),
                    showlegend=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            
            st.divider()
            
            # 5. Box plot for magnitude distribution
            fig_box = go.Figure(data=[go.Box(
                y=magnitudes,
                name="Magnitude",
                marker=dict(color='#FF6B9D')
            )])
            fig_box.update_layout(
                title="📦 Magnitude Distribution (Box Plot)",
                yaxis_title="Absolute Magnitude",
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0f4ff'),
                showlegend=False
            )
            st.plotly_chart(fig_box, use_container_width=True)
            
        except Exception as e:
            st.error(f"Visualization error: {e}")
        
        st.divider()
        st.markdown("### 📈 Statistics")
        col1, col2, col3, col4 = st.columns(4)
        if sizes:
            col1.metric("Avg Diameter", f"{sum(sizes)/len(sizes):.4f} km")
            col2.metric("Max", f"{max(sizes):.4f} km")
            col3.metric("Min", f"{min(sizes):.4f} km")
            unique_bodies = len(set([a.get('orbiting_body', 'Unknown') for a in data]))
            col4.metric("Unique Bodies", unique_bodies)
    else:
        st.warning("⚠️ Load data first")


# TAB 2: FILTER

with tab2:
    st.header("🎯 Filter Data")
    
    if st.session_state.data:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            field = st.selectbox("Field", ["Hazardous Status", "Min Diameter", "Magnitude"])
        with col2:
            value = st.text_input("Value")
        with col3:
            operation = st.selectbox("Op", ["Greater than", "Less than", "Equals"])
        
        if st.button("Apply Filter", use_container_width=True):
            try:
                ops = st.session_state.ops
                if field == "Hazardous Status":
                    filtered = ops.filter_data(lambda x: x.get('is_potentially_hazardous_asteroid') == (value == "Yes"))
                elif field == "Min Diameter":
                    threshold = float(value)
                    if operation == "Greater than":
                        filtered = ops.filter_data(lambda x: x.get('min_estimated_diameter_km', 0) > threshold)
                    else:
                        filtered = ops.filter_data(lambda x: x.get('min_estimated_diameter_km', 0) < threshold)
                else:
                    threshold = float(value)
                    if operation == "Greater than":
                        filtered = ops.filter_data(lambda x: x.get('absolute_magnitude_h', 0) > threshold)
                    else:
                        filtered = ops.filter_data(lambda x: x.get('absolute_magnitude_h', 0) < threshold)
                
                st.success(f"✅ {len(filtered)} records found")
                st.dataframe(pd.DataFrame(filtered), use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("⚠️ Load data first")


# TAB 3: PROJECT

with tab3:
    st.header("📋 Project Fields")
    
    if st.session_state.data:
        st.info("Available: _id, name, is_potentially_hazardous_asteroid, close_approach_date, absolute_magnitude_h, min_estimated_diameter_km, max_estimated_diameter_km, orbiting_body")
        
        fields_input = st.text_area("Fields (comma-separated)", "name, min_estimated_diameter_km, is_potentially_hazardous_asteroid")
        
        if st.button("Apply Projection", use_container_width=True):
            try:
                fields = [f.strip() for f in fields_input.split(',')]
                ops = st.session_state.ops
                projected = ops.project_data(fields)
                st.success(f"✅ {len(projected)} records")
                st.dataframe(pd.DataFrame(projected), use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("⚠️ Load data first")


# TAB 4: AGGREGATE

with tab4:
    st.header("📈 Group By & Aggregate")
    
    if st.session_state.data:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            group_field = st.selectbox("Group By", ["orbiting_body", "is_potentially_hazardous_asteroid", "name"])
        with col2:
            agg_field = st.selectbox("Field", ["absolute_magnitude_h", "min_estimated_diameter_km", "max_estimated_diameter_km"])
        with col3:
            agg_op = st.selectbox("Operation", ["count", "sum", "avg", "min", "max"])
        
        if st.button("Run Aggregation", use_container_width=True):
            try:
                ops = st.session_state.ops
                grouped = ops.group_by(group_field)
                results = ops.aggregate(grouped, agg_field, agg_op)
                result_df = pd.DataFrame(list(results.items()), columns=[group_field, f"{agg_op}({agg_field})"])
                st.success(f"✅ {len(results)} groups")
                st.dataframe(result_df, use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("⚠️ Load data first")


# TAB 5: SORT & DISTINCT

with tab5:
    st.header("🔄 Sort & Distinct")
    
    if st.session_state.data:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sort Data")
            sort_field = st.text_input("Field", "min_estimated_diameter_km")
            sort_desc = st.checkbox("Descending", value=True)
            
            if st.button("Sort", use_container_width=True, key="sort_btn"):
                try:
                    ops = st.session_state.ops
                    sorted_data = ops.sort_data(sort_field, descending=sort_desc)
                    st.success(f"✅ {len(sorted_data)} records")
                    st.dataframe(pd.DataFrame(sorted_data), use_container_width=True)
                except Exception as e:
                    st.error(f"Error: {e}")
        
        with col2:
            st.subheader("Get Distinct")
            distinct_field = st.text_input("Field", "orbiting_body")
            
            if st.button("Distinct", use_container_width=True, key="distinct_btn"):
                try:
                    ops = st.session_state.ops
                    vals = ops.get_distinct(distinct_field)
                    st.success(f"✅ {len(vals)} unique values")
                    st.dataframe(pd.DataFrame({distinct_field: vals}), use_container_width=True)
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        st.warning("⚠️ Load data first")


# TAB 6: JOIN OPERATIONS (NEW)
with tab6:
    st.header("🔗 Join Operations")
    
    if st.session_state.data and st.session_state.get('secondary_data'):
        st.info("💡 Join primary dataset with secondary dataset on matching keys")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Primary Dataset Key")
            primary_key = st.selectbox(
                "Select key from primary dataset",
                ["_id", "name", "asteroid_id"],
                key="primary_key"
            )
        
        with col2:
            st.subheader("Secondary Dataset Key")
            secondary_key = st.selectbox(
                "Select key from secondary dataset",
                ["asteroid_id", "asteroid_ref", "name", "_id"],
                key="secondary_key"
            )
        
        if st.button("🔗 Perform Join", use_container_width=True):
            try:
                joined_data = st.session_state.ops.join_data(st.session_state.secondary_data, local_key=primary_key, foreign_key=secondary_key)
                st.success(f"✅ {len(joined_data)} records matched and joined")
                
                if joined_data:
                    st.dataframe(pd.DataFrame(joined_data), use_container_width=True)
                    with st.expander("🔍 View Sample Joined Record"):
                        st.json(joined_data[0])
                else:
                    st.warning("⚠️ No matching records found")
            except Exception as e:
                st.error(f"Error: {e}")

                if joined_data:
                    st.dataframe(pd.DataFrame(joined_data), use_container_width=True)
                    
                    # Show sample of joined record
                    with st.expander("🔍 View Sample Joined Record"):
                        st.json(joined_data[0])
                else:
                    st.warning("⚠️ No matching records found")
                    
            except Exception as e:
                st.error(f"Error: {e}")
    
    elif not st.session_state.data:
        st.warning("⚠️ Load primary data first")
    elif not st.session_state.secondary_data:
        st.warning("⚠️ Load secondary data to perform join operations")
    else:
        st.warning("⚠️ Load both primary and secondary datasets")

# TAB 7: FULL DATA (Updated to show both datasets)
with tab7:
    st.header("📑 Dataset View")
    
    tab_primary, tab_secondary = st.tabs(["Primary Dataset", "Secondary Dataset"])
    
    with tab_primary:
        if st.session_state.data:
            df = pd.DataFrame(st.session_state.data)
            st.success(f"✅ All {len(st.session_state.data)} primary records")
            st.dataframe(df, use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Records", len(st.session_state.data))
            col2.metric("Columns", len(df.columns))
            col3.metric("Size", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB")
        else:
            st.warning("⚠️ Load primary data first")
    
    with tab_secondary:
        if st.session_state.get('secondary_data'):
            df = pd.DataFrame(st.session_state.secondary_data)
            st.success(f"✅ All {len(st.session_state.secondary_data)} secondary records")
            st.dataframe(df, use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Records", len(st.session_state.secondary_data))
            col2.metric("Columns", len(df.columns))
            col3.metric("Size", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB")
        else:
            st.warning("⚠️ Load secondary data first")

# Footer
st.divider()
st.markdown("<p style='text-align: center; color: #a8c5dd;'>Created by Soorya Narayanan</p>", unsafe_allow_html=True)
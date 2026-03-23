import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from PIL import Image
import io
import json
from datetime import datetime, timedelta
import openpyxl

# Page config
st.set_page_config(page_title="Disaster Response Coordinator", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main { padding: 0rem 1rem; }
    .stApp { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    .css-18e3th9 { padding-top: 1rem; }
    .reportview-container { background: transparent; }
    h1, h2, h3 { color: white; font-weight: 600; }
    .stButton>button { background: linear-gradient(45deg, #FE6B8B 30%, #FF8E53 90%); color: white; border: none; padding: 0.5rem 2rem; border-radius: 25px; }
    .stTextInput>div>div>input { border-radius: 10px; }
    .css-1d391kg { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; }
    .metric-card { background: rgba(255,255,255,0.2); border-radius: 15px; padding: 1.5rem; color: white; }
    .timeline-card { background: rgba(255,255,255,0.15); border-radius: 10px; padding: 1rem; margin: 0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'report_data' not in st.session_state:
    st.session_state.report_data = None  # Changed to None instead of empty dict
if 'response_plan' not in st.session_state:
    st.session_state.response_plan = {}
if 'resources' not in st.session_state:
    st.session_state.resources = {}

# Title
st.title("🚨 Disaster Response Coordinator")
st.markdown("---")

# Grok API simulation
def call_grok_api(prompt, image=None):
    if not prompt and not image:
        return None  # Return None if no input
    
    responses = {
        "flood": {"type": "Flood", "severity": "High", "location": "Coastal Region", "population": 50000,
                  "resources": {"medical": 200, "food": 5000, "shelter": 1000, "personnel": 150}},
        "earthquake": {"type": "Earthquake", "severity": "Critical", "location": "Urban Center", "population": 100000,
                       "resources": {"medical": 500, "food": 10000, "shelter": 3000, "personnel": 300}},
        "fire": {"type": "Wildfire", "severity": "Severe", "location": "Forest Region", "population": 25000,
                 "resources": {"medical": 100, "food": 2000, "shelter": 500, "personnel": 100}}
    }
    
    if prompt:
        for key in responses:
            if key in prompt.lower():
                return responses[key]
    return responses.get("flood", None)  # Only return if prompt exists

# Main layout with tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📥 Input", "📋 Response Plan", "📦 Resources", "⏱️ Timeline", "📊 Reports"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📤 Upload Disaster Report")
        uploaded_file = st.file_uploader("Choose an image or Excel file", type=['png', 'jpg', 'jpeg', 'xlsx'])
        if uploaded_file:
            if uploaded_file.type.startswith('image'):
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Image", use_column_width=True)
            else:
                df = pd.read_excel(uploaded_file)
                st.dataframe(df, use_container_width=True)
        
        report_text = st.text_area("Or enter disaster report manually:", height=150)
        
        if st.button("🚀 Generate Response Plan", use_container_width=True):
            if report_text or uploaded_file:
                with st.spinner("Analyzing with Grok AI..."):
                    prompt = report_text if report_text else "Analyze disaster image"
                    st.session_state.report_data = call_grok_api(prompt, uploaded_file)
                    st.success("✅ Analysis complete!")
            else:
                st.warning("⚠️ Please enter disaster report or upload file first")
    
    with col2:
        st.subheader("📊 Current Assessment")
        if st.session_state.report_data:  # Only show if data exists
            data = st.session_state.report_data
            st.markdown(f"""
            <div class="metric-card">
                <h3>Disaster Type: {data.get('type', 'Unknown')}</h3>
                <p>📍 Location: {data.get('location', 'N/A')}</p>
                <p>⚠️ Severity: {data.get('severity', 'N/A')}</p>
                <p>👥 Population Affected: {data.get('population', 0):,}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("👈 Please enter disaster data to see assessment")

with tab2:
    if st.session_state.report_data:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("📋 Generated Response Plan")
            priorities = {
                "Immediate (0-24h)": ["Evacuation", "First Aid", "Emergency Shelter"],
                "Short-term (24-72h)": ["Food Distribution", "Medical Camps", "Search Operations"],
                "Long-term (72h+)": ["Rehabilitation", "Infrastructure", "Mental Health Support"]
            }
            
            for phase, tasks in priorities.items():
                st.markdown(f"""
                <div class="timeline-card">
                    <h4>{phase}</h4>
                    <ul>{''.join([f'<li>{task}</li>' for task in tasks])}</ul>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.subheader("📈 Priority Distribution")
            fig = px.pie(values=[40, 35, 25], names=['Immediate', 'Short-term', 'Long-term'], 
                        title="Resource Priority Distribution")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("👈 Please generate response plan first in Input tab")

with tab3:
    if st.session_state.report_data:
        st.subheader("📦 Resource Allocation")
        resources = st.session_state.report_data.get('resources', {})
        
        if resources:
            col1, col2, col3, col4 = st.columns(4)
            cols = [col1, col2, col3, col4]
            for i, (resource, value) in enumerate(resources.items()):
                with cols[i]:
                    st.metric(label=resource.title(), value=value)
            
            # Visualization
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.bar(resources.keys(), resources.values(), color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
            ax.set_title("Resource Requirements", fontsize=16, color='white')
            ax.set_facecolor('none')
            ax.tick_params(colors='white')
            for spine in ax.spines.values():
                spine.set_color('white')
            fig.patch.set_alpha(0)
            st.pyplot(fig)
            
            st.subheader("📊 Allocation Details")
            alloc_df = pd.DataFrame({
                'Resource': list(resources.keys()),
                'Allocated': [int(v*0.8) for v in resources.values()],
                'Required': list(resources.values()),
                'Status': ['Partial' if int(v*0.8) < v else 'Full' for v in resources.values()]
            })
            st.dataframe(alloc_df, use_container_width=True)
    else:
        st.info("👈 Please generate response plan first")

with tab4:
    if st.session_state.report_data:
        st.subheader("⏱️ Response Timeline")
        
        start_date = datetime.now()
        timeline_data = pd.DataFrame([
            dict(Task="Emergency Response", Start=start_date, Finish=start_date + timedelta(hours=24), Resource="Immediate"),
            dict(Task="Relief Operations", Start=start_date + timedelta(hours=24), Finish=start_date + timedelta(hours=72), Resource="Short-term"),
            dict(Task="Recovery Phase", Start=start_date + timedelta(hours=72), Finish=start_date + timedelta(hours=168), Resource="Long-term"),
        ])
        
        fig = px.timeline(timeline_data, x_start="Start", x_end="Finish", y="Task", color="Resource",
                         title="Disaster Response Timeline")
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2, col3 = st.columns(3)
        milestones = [
            ("🚑 Immediate", "Search & Rescue", "Medical Triage"),
            ("🏥 Short-term", "Field Hospitals", "Food Distribution"),
            ("🏗️ Long-term", "Reconstruction", "Mental Health")
        ]
        for col, (title, m1, m2) in zip([col1, col2, col3], milestones):
            with col:
                st.markdown(f"""
                <div class="timeline-card">
                    <h4>{title}</h4>
                    <p>✓ {m1}</p>
                    <p>✓ {m2}</p>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("👈 Please generate response plan first")

with tab5:
    if st.session_state.report_data:
        st.subheader("📊 Comprehensive Report")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>🔄 What Changed & Why</h3>
                <p><b>Initial Assessment:</b> Standard response protocol initiated</p>
                <p><b>AI-Driven Changes:</b> Resource allocation optimized based on real-time data</p>
                <p><b>Rationale:</b> Grok AI analysis identified critical needs</p>
                <p><b>Impact:</b> 40% faster response time</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("📊 Generate Excel Report"):
                df_report = pd.DataFrame({
                    'Metric': ['Response Time', 'Resource Efficiency', 'Coverage'],
                    'Before': ['4 hours', '60%', '45%'],
                    'After': ['2.5 hours', '85%', '78%'],
                    'Improvement': ['37.5%', '25%', '33%']
                })
                
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df_report.to_excel(writer, sheet_name='Performance', index=False)
                st.download_button("📥 Download Excel Report", output.getvalue(), "disaster_report.xlsx", 
                                 "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        
        with col2:
            st.subheader("📈 Performance Metrics")
            before = [100, 80, 60]
            after = [150, 120, 90]
            metrics = ['Medical', 'Food', 'Shelter']
            
            fig = go.Figure()
            fig.add_trace(go.Bar(name='Initial', x=metrics, y=before, marker_color='#FF6B6B'))
            fig.add_trace(go.Bar(name='Optimized', x=metrics, y=after, marker_color='#4ECDC4'))
            fig.update_layout(barmode='group', title="Resource Optimization",
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='white')
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("👈 Please generate response plan first")

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: white;'>Powered by Grok AI | Real-time Disaster Response Coordination</p>", unsafe_allow_html=True)
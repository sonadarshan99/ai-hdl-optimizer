import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import plotly.graph_objects as go
import json
import re

# -----------------------------
# LOAD ENVIRONMENT
# -----------------------------
load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="AI-Powered HDL Design Assistant",
    page_icon="⚡",
    layout="wide"
)

# -----------------------------
# TITLE
# -----------------------------
st.title("⚡ AI-Powered HDL Design Assistant")

st.markdown("""
Analyze Verilog Designs, Generate Testbenches,
and Get FPGA Optimization Suggestions.
""")

# -----------------------------
# SESSION STATE INITIALIZATION
# -----------------------------
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "testbench" not in st.session_state:
    st.session_state.testbench = None
if "optimization" not in st.session_state:
    st.session_state.optimization = None
if "hierarchy" not in st.session_state:
    st.session_state.hierarchy = []
if "file_scores" not in st.session_state:
    st.session_state.file_scores = {}
if "overall_score" not in st.session_state:
    st.session_state.overall_score = 0

# -----------------------------
# MULTI FILE UPLOAD
# -----------------------------
uploaded_files = st.file_uploader(
    "Upload Verilog Files",
    type=["v"],
    accept_multiple_files=True
)

# -----------------------------
# MAIN LOGIC
# -----------------------------
if uploaded_files:

    st.success(
        f"{len(uploaded_files)} file(s) uploaded successfully."
    )

    all_code = ""
    file_names = []

    st.subheader("Uploaded Verilog Files")

    for file in uploaded_files:
        code = file.read().decode()
        st.markdown(f"### 📄 {file.name}")
        st.code(code, language="verilog")
        
        all_code += f"\n\n// FILE: {file.name}\n"
        all_code += code
        file_names.append(file.name)

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    analyze_btn = col1.button("🔍 Analyze Design", use_container_width=True)
    visualize_btn = col2.button("🏗️ Map Architecture", use_container_width=True)
    tb_btn = col3.button("🧪 Generate Testbench", use_container_width=True)
    optimize_btn = col4.button("⚡ Optimize for FPGA", use_container_width=True)

    # ====================================
    # DESIGN ANALYSIS (DYNAMIC & COMPREHENSIVE)
    # ====================================

    if analyze_btn:

        with st.spinner("Analyzing all uploaded files and scoring..."):

            prompt = f"""
You are a Senior FPGA Design Engineer and RTL Verification Architect.
Analyze the uploaded multi-file Verilog project.

IMPORTANT:
- Only describe signals that exist.
- Do not assume or hallucinate reset or clock signals.
- Be technically accurate and rigorous.

Provide your output in TWO distinct parts separated exactly by the delimiter '===JSON_DATA==='.

PART 1: Text Markdown Analysis
Provide a deeply technical, comprehensive review structured exactly under these 10 distinct headers:
1. HDL Quality Score (Explain the unified project health)
2. Project Overview
3. Module Summary
4. Module Interactions (Detail how the uploaded files connect or run independently)
5. Inputs and Outputs (List explicit top-level and sub-module pinouts)
6. Potential Bugs (Identify latches, race conditions, combinational loops, or logical structural vulnerabilities)
7. FPGA Optimization Suggestions
8. Resource Utilization Concerns (DSP, LUT, and Register usage predictions)
9. Coding Style Improvements
10. Suggested Test Cases

PART 2: A strictly valid JSON block.
For EVERY single filename listed below, provide individual quality scores out of 10. Do not append any text or markdown formatting around this JSON block.

List of files to score: {file_names}

Expected Format for PART 2:
===JSON_DATA===
{{
    "overall_project_score": 8,
    "modules": {{
        "adder.v": {{ "correctness": 9, "readability": 8, "optimization": 7, "fpga_ready": 8 }},
        "alu.v": {{ "correctness": 8, "readability": 7, "optimization": 6, "fpga_ready": 7 }}
    }}
}}

Verilog Files Context:
{all_code}
"""

            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2
                )

                raw_content = response.choices[0].message.content

                if "===JSON_DATA===" in raw_content:
                    parts = raw_content.split("===JSON_DATA===")
                    st.session_state.analysis = parts[0].strip()
                    
                    json_match = re.search(r"\{.*\}", parts[1], re.DOTALL)
                    if json_match:
                        parsed_metrics = json.loads(json_match.group(0))
                        st.session_state.overall_score = parsed_metrics.get("overall_project_score", 5)
                        st.session_state.file_scores = parsed_metrics.get("modules", {})
                else:
                    st.session_state.analysis = raw_content
                    st.session_state.file_scores = {}
                    
            except Exception as e:
                st.error(f"Error parsing dynamic module breakdown metrics: {e}")

    # ====================================
    # ARCHITECTURE VISUALIZER
    # ====================================

    if visualize_btn:

        with st.spinner("Mapping RTL Structural Hierarchy..."):

            map_prompt = f"""
You are an expert Senior RTL Architect. Analyze the following Verilog source files.
Identify which modules instantiate other modules (Parent -> Child relations).
If modules are flat/independent, link them to a parent called "Project Top".

Return ONLY a valid JSON object matching the format below. No markdown text, no conversational text.

Expected Output Format:
{{
    "connections": [
        {{"parent": "TopModule", "child": "ExecutionUnit"}},
        {{"parent": "Project Top", "child": "adder"}}
    ]
}}

Verilog Files:
{all_code}
"""

            try:
                map_response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": map_prompt}],
                    temperature=0.1
                )

                raw_map = map_response.choices[0].message.content
                json_match = re.search(r"\{.*\}", raw_map, re.DOTALL)
                
                if json_match:
                    parsed_map = json.loads(json_match.group(0))
                    st.session_state.hierarchy = parsed_map.get("connections", [])
                else:
                    st.error("Could not locate clean architectural metadata layout structures.")
            except Exception as e:
                st.error(f"Failed to trace layout links: {e}")

    # ====================================
    # TESTBENCH GENERATOR
    # ====================================

    if tb_btn:

        with st.spinner("Generating Testbench..."):

            tb_prompt = f"""
You are an FPGA Verification Engineer. Generate complete Verilog testbenches for the uploaded modules.
Requirements: DUT Instantiation, Signal Declarations, Clock Generation, Input Stimulus, Display Statements, Proper Delays.
Return only Verilog code.

Modules:
{all_code}
"""

            tb_response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": tb_prompt}]
            )

            st.session_state.testbench = tb_response.choices[0].message.content

    # ====================================
    # FPGA OPTIMIZATION
    # ====================================

    if optimize_btn:

        with st.spinner("Generating FPGA Optimization Report..."):

            optimize_prompt = f"""
You are a Senior FPGA Architect. Analyze this Verilog project and provide deep optimization rules for timing, pipelining, LUT/Register reductions, and platform deployment targets.

Verilog Project:
{all_code}
"""

            optimize_response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": optimize_prompt}]
            )

            st.session_state.optimization = optimize_response.choices[0].message.content


    # ====================================
    # RENDER PERSISTED OUTPUT VIEWS
    # ====================================

    # 1. Show Dynamic Per-File Metric Dashboard
    if st.session_state.analysis:
        st.divider()
        st.subheader("📊 Multi-File Quality Dashboard")

        left_col, right_col = st.columns([1, 2])

        with left_col:
            fig = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=st.session_state.overall_score,
                    title={"text": "Overall Project Score"},
                    gauge={'axis': {'range': [None, 10]}, 'bar': {'color': "#FF4B4B"}}
                )
            )
            st.plotly_chart(fig, use_container_width=True)

        with right_col:
            st.markdown("### 📂 Module Breakdown Evaluation")
            if st.session_state.file_scores:
                for fname, metrics in st.session_state.file_scores.items():
                    with st.expander(f"🛠️ File: {fname}", expanded=True):
                        c1, c2, c3, c4 = st.columns(4)
                        c1.metric("Correctness", f"{metrics.get('correctness', 5)}/10")
                        c2.metric("Readability", f"{metrics.get('readability', 5)}/10")
                        c3.metric("Optimization", f"{metrics.get('optimization', 5)}/10")
                        c4.metric("FPGA Ready", f"{metrics.get('fpga_ready', 5)}/10")
            else:
                st.info("Individual file metrics could not be parsed uniquely. Review text report below.")

        st.subheader("📋 Engineering Design Analysis Report")
        st.markdown(st.session_state.analysis)

        st.download_button(
            "⬇ Download Analysis Report",
            st.session_state.analysis,
            file_name="hdl_analysis_report.txt",
            mime="text/plain"
        )

    # 2. Show Architecture Map 
    if st.session_state.hierarchy:
        st.divider()
        st.subheader("🏗️ Module Hierarchy & Architecture Schematic")
        
        try:
            import graphviz
            dot = graphviz.Digraph(comment='HDL Structural Graph')
            dot.attr(bgcolor='transparent', rankdir='TB')
            dot.attr('node', shape='box', style='filled, rounded', color='#1E88E5', 
                     fontcolor='white', fillcolor='#0D47A1', fontname='Helvetica', penwidth='2')
            dot.attr('edge', color='#BBDEFB', arrowhead='vee', arrowsize='1')
            
            for edge in st.session_state.hierarchy:
                dot.edge(edge['parent'], edge['child'])
                
            st.graphviz_chart(dot)
            
        except Exception as e:
            st.info("Displaying structured tree notation:")
            for edge in st.session_state.hierarchy:
                st.markdown(f"**{edge['parent']}** ──▶ ` {edge['child']} `")

    # 3. Show Testbench
    if st.session_state.testbench:
        st.divider()
        st.subheader("🧪 Generated Testbench")
        st.code(st.session_state.testbench, language="verilog")
        st.download_button("⬇ Download Testbench", st.session_state.testbench, file_name="generated_tb.v")

    # 4. Show Optimizations
    if st.session_state.optimization:
        st.divider()
        st.subheader("⚡ FPGA Optimization Report")
        st.markdown(st.session_state.optimization)
        st.download_button("⬇ Download Optimization Report", st.session_state.optimization, file_name="fpga_optimization_report.txt")
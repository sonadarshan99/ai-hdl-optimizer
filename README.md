# ⚡ AI-Powered HDL Design Assistant

An intelligent, multi-file RTL analysis and optimization platform built for digital logic and FPGA engineering workflows. This tool processes multi-module Verilog projects to extract architectural intent, isolate critical hardware bugs before simulation, and dynamically map microarchitectural boundaries.

## 🔗 Live Application
👉 **[Launch the Live Dashboard Demo](https://sonadarshan99-ai-hdl-optimizer-app-yq3hjo.streamlit.app)**

## 📝 Project Overview

As digital designs scale in complexity, tracking structural module hierarchies and catching deep architectural flaws early in the RTL design cycle becomes incredibly time-consuming. I developed this assistant to bridge the gap between software tool automation and hardware optimization. 

The application is built on top of the **Streamlit web framework**, chosen for its lightweight capability to handle asynchronous data streams and multi-file uploads. Under the hood, the engine orchestrates context windows across the **Llama-3.3-70B model via Groq’s low-latency API infrastructure**. To prevent the web application from losing state during standard user clicks, I designed a multi-layer **Streamlit Session State lifecycle structure** that compiles raw source code strings together while cleanly tracking layout variables in the background.

## 🚀 Key Features

* **Multi-File Verilog Upload:** Seamlessly maps and aggregates context across multiple code modules simultaneously.
* **Dynamic Quality Assessment Dashboard:** Reviews and displays distinct, automated metric scores (*Correctness, Readability, Optimization, and FPGA Ready*) file-by-file using responsive Plotly gauges.
* **Structural Architecture Mapping:** Leverages a custom JSON compilation layer to parse microarchitectural module boundaries and dynamically draw top-down tree schematics via Graphviz.
* **RTL Bug and Risk Isolation:** Automatically scans for silent but destructive hardware execution bugs like unintended latch generation, combinatorial timing loops, and width mismatches.
* **Automated Verification Pipelines:** Automatically builds syntactically accurate Verilog testbenches complete with DUT instantiations, clock generators, and input stimulus blocks.
* **Target-Specific FPGA Optimizations:** Delivers custom pipelining, parallelization, and logic element reduction suggestions (LUTs, registers, DSP blocks) tailored to major hardware targets.

## 🛠️ Tech Stack

* **Core Engine UI:** Python, Streamlit
* **Orchestration & LLM Interfacing:** Groq API, Llama-3.3-70B
* **Visualizations:** Plotly (Metrics Charting), Graphviz (Microarchitecture Layout Structures)

## 📸 Project Demonstration

### ⚡ 1. Main Interface & Upload Overview
This initial view lets developers drag and drop multiple standalone or nested Verilog code blocks simultaneously into the pipeline.
![Overview Page](overview.png)

### 📊 2. Dynamic Performance & Quality Dashboard
Once analyzed, the core parsing compiler evaluates the code to output distinct metrics and a composite health score using responsive vector charting engines.
![Dashboard View](dashboard.png)

### 🏗️ 3. Automatically Extracted Hardware Topology Map
By running deep logical structural parsing, the background layout engine identifies top-down module dependencies and instantly renders clear hardware schematic trees.
![Architecture Schematic](architecture.png)

## ⚙️ Local Deployment Setup

Follow these steps to clone the repository and launch the application locally on your workstation:

1. **Clone the repository:**
   Open your terminal or command prompt and run the following commands:
   ```bash
   git clone [https://github.com/sonadarshan99/ai-hdl-optimizer.git](https://github.com/sonadarshan99/ai-hdl-optimizer.git)
   cd ai-hdl-optimizer

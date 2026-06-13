import streamlit as st
import os
from openai import OpenAI
from vesper_engine import generate_context_packet

st.set_page_config(page_title="Vesper Context Engine", layout="wide")

# Sidebar Configuration
st.sidebar.title("Optional LLM Integration")
st.sidebar.markdown("Generate insights using an LLM (OpenAI or Local via Ollama/LM Studio).")
llm_enabled = st.sidebar.checkbox("Enable LLM Generation", value=False)

api_key = st.sidebar.text_input("API Key", type="password", help="Leave blank if using a local model without auth.")
base_url = st.sidebar.text_input("Base URL", placeholder="e.g., http://localhost:11434/v1", help="Default is OpenAI. Override for local models like Ollama.")
model_name = st.sidebar.text_input("Model Name", value="gpt-4o-mini", help="The name of the model to query (e.g., gpt-4o-mini or llama3).")

# UI
st.title("Vesper: Context-Engineered Local Knowledge Base")
st.markdown("Scan local Markdown folders and extract mathematically dense Context Packets for your LLM prompts.")

import tkinter as tk
from tkinter import filedialog

def select_folder():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    folder_path = filedialog.askdirectory(master=root)
    root.destroy()
    return folder_path

if 'target_dir' not in st.session_state:
    st.session_state.target_dir = ""

col1, col2 = st.columns([2, 1])

with col1:
    dir_col1, dir_col2 = st.columns([4, 1])
    with dir_col1:
        target_dir = st.text_input("Target Directory Path", value=st.session_state.target_dir, placeholder=r"e.g., C:\Users\name\Documents\ObsidianVault")
    with dir_col2:
        st.markdown("<div style='margin-top: 27px;'></div>", unsafe_allow_html=True)
        if st.button("📁 Browse"):
            folder = select_folder()
            if folder:
                st.session_state.target_dir = folder
                st.rerun()
                
    query = st.text_input("Search Query", placeholder="e.g., 'Character rules' or 'Market metrics'")
    
    if llm_enabled:
        instruction = st.text_area("Custom Instruction", placeholder="e.g., 'Summarize this context into a bulleted list.'", height=100)

with col2:
    top_k = st.slider("Number of Blocks to Extract", min_value=1, max_value=20, value=5)

if st.button("Generate Context Packet"):
    if not target_dir or not query:
        st.warning("Please provide both a target directory and a search query.")
    else:
        with st.spinner("Parsing directory and calculating TF-IDF..."):
            
            # Delegate to the decoupled Vesper Engine
            packet_xml, results_meta, error_msg = generate_context_packet(target_dir, query, top_k)
            
            if error_msg:
                if "No relevant context" in error_msg:
                    st.info(error_msg)
                else:
                    st.error(error_msg)
            else:
                st.subheader("Extracted Context Blocks")
                
                for meta in results_meta:
                    st.markdown(f"**📄 {meta['file']}** | Words: {meta['word_count']} | Economy Metric: {meta['economy_metric']:.2f}")
                    st.info(meta['text'])
                    
                st.subheader("Final XML Payload")
                st.code(packet_xml, language="xml")
                
                # LLM Generation Step
                if llm_enabled and instruction:
                    st.subheader("LLM Generation")
                    try:
                        # Initialize OpenAI client (handles both OpenAI and local URLs)
                        client_kwargs = {}
                        if api_key:
                            client_kwargs["api_key"] = api_key
                        else:
                            # Provide a dummy key for local endpoints that require it format-wise
                            client_kwargs["api_key"] = "local-key"
                            
                        if base_url:
                            client_kwargs["base_url"] = base_url
                            
                        client = OpenAI(**client_kwargs)
                        
                        system_prompt = "You are an analytical assistant. Answer the user's prompt using ONLY the provided XML context. If the context does not contain the answer, explicitly state that you cannot answer based on the context."
                        user_prompt = f"{instruction}\n\n{packet_xml}"
                        
                        with st.spinner("Generating insights..."):
                            stream = client.chat.completions.create(
                                model=model_name,
                                messages=[
                                    {"role": "system", "content": system_prompt},
                                    {"role": "user", "content": user_prompt}
                                ],
                                stream=True,
                            )
                            st.write_stream(stream)
                            
                    except Exception as e:
                        st.error(f"Error connecting to LLM: {e}")
                        st.info("Check your API key, base URL, and ensure your local model server (e.g., Ollama) is running.")

import streamlit as st

def apply_custom_styles():
    st.markdown("""
        <style>
            /* Custom CSS for VisualTutor AI */
            .main {
                background-color: #0e1117;
                color: #fafafa;
            }
            .stSidebar {
                background-color: #262730;
            }
            /* Style for download button */
            .stDownloadButton > button {
                width: 100%;
                border-radius: 5px;
                border: 1px solid #4CAF50;
                color: #4CAF50;
                background-color: transparent;
            }
            .stDownloadButton > button:hover {
                background-color: #4CAF50;
                color: white;
            }
            /* Improve image preview container */
            .image-preview {
                border: 2px dashed #4a4a4a;
                border-radius: 10px;
                padding: 10px;
                margin-bottom: 20px;
            }
            /* Suggested questions styling */
            .suggestion-btn > button {
                width: 100%;
                margin-bottom: 5px;
                text-align: left;
                padding-left: 10px;
            }
        </style>
    """, unsafe_allow_html=True)

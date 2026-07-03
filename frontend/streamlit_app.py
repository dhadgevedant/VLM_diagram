import streamlit as st
import requests
import json
import io
from PIL import Image

from components.ui import apply_custom_styles

API_URL = "http://backend:8000/api" # Inside docker
# Fallback for local testing if needed
# API_URL = "http://localhost:8000/api"

st.set_page_config(page_title="VisualTutor AI", layout="wide", page_icon="🧠")
apply_custom_styles()

st.title("🧠 VisualTutor AI")
st.markdown("**Diagram Explainer and Visual Question Answering System**")

# Session state initialization
if "messages" not in st.session_state:
    st.session_state.messages = []
if "image_path" not in st.session_state:
    st.session_state.image_path = None
if "current_image" not in st.session_state:
    st.session_state.current_image = None
if "selected_suggestion" not in st.session_state:
    st.session_state.selected_suggestion = None

def fetch_history():
    try:
        response = requests.get(f"{API_URL}/history")
        if response.status_code == 200:
            return response.json().get("history", [])
    except:
        pass
    return []

# --- SIDEBAR ---
with st.sidebar:
    st.header("🗂️ Chat History")
    history = fetch_history()
    if history:
        for item in history[:10]: # show latest 10
            with st.expander(f"{item['timestamp'][:16]} - {item['question'][:30]}..."):
                st.write(f"**Q:** {item['question']}")
                st.write(f"**A:** {item['answer'][:100]}...")
    else:
        st.write("No history found.")
        
    st.divider()
    
    # Download conversation as TXT
    if st.session_state.messages:
        conversation_txt = "VisualTutor AI Conversation\n\n"
        for msg in st.session_state.messages:
            conversation_txt += f"[{msg['role'].upper()}]: {msg['content']}\n\n"
        
        st.download_button(
            label="📥 Download Conversation",
            data=conversation_txt,
            file_name="conversation.txt",
            mime="text/plain"
        )

# --- MAIN AREA ---
col1, col2 = st.columns([1, 2])

with col1:
    st.header("Upload Diagram")
    uploaded_file = st.file_uploader("Choose an image (PNG, JPG)...", type=["png", "jpg", "jpeg"])
    
    if uploaded_file is not None:
        # Show preview
        image = Image.open(uploaded_file)
        st.session_state.current_image = image
        st.image(image, caption="Uploaded Diagram", use_container_width=True)
        
        # Upload to backend if not already uploaded
        if st.button("Upload to Server"):
            with st.spinner("Uploading..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post(f"{API_URL}/upload", files=files)
                if response.status_code == 200:
                    st.session_state.image_path = response.json().get("image_path")
                    st.success("Image uploaded successfully!")
                else:
                    st.error("Failed to upload image.")
                    
    # Actions
    if st.session_state.image_path:
        st.divider()
        st.subheader("Quick Actions")
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("📝 Generate Summary"):
                with st.spinner("Generating summary..."):
                    payload = {"image_path": st.session_state.image_path}
                    resp = requests.post(f"{API_URL}/summary", json=payload)
                    if resp.status_code == 200:
                        ans = resp.json().get("answer")
                        st.session_state.messages.append({"role": "user", "content": "Generate diagram summary."})
                        st.session_state.messages.append({"role": "assistant", "content": ans})
        
        with col_btn2:
            if st.button("❓ Generate Quiz"):
                with st.spinner("Generating quiz..."):
                    payload = {"image_path": st.session_state.image_path}
                    resp = requests.post(f"{API_URL}/quiz", json=payload)
                    if resp.status_code == 200:
                        ans = resp.json().get("answer")
                        st.session_state.messages.append({"role": "user", "content": "Generate quiz."})
                        st.session_state.messages.append({"role": "assistant", "content": ans})

        st.subheader("Suggested Questions")
        suggestions = [
            "Explain this diagram.",
            "What is the purpose of this component?",
            "Explain the workflow.",
            "What algorithm is shown here?"
        ]
        
        for sug in suggestions:
            if st.button(sug, key=sug):
                st.session_state.selected_suggestion = sug

with col2:
    st.header("Chat")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
    # Input
    user_input = st.chat_input("Ask a question about the diagram...")
    
    # Handle suggestion click OR manual input
    prompt = user_input
    if st.session_state.selected_suggestion:
        prompt = st.session_state.selected_suggestion
        st.session_state.selected_suggestion = None # reset
        
    if prompt:
        if not st.session_state.image_path:
            st.warning("Please upload and submit an image first.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
                
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    payload = {
                        "image_path": st.session_state.image_path,
                        "question": prompt
                    }
                    response = requests.post(f"{API_URL}/ask", json=payload)
                    if response.status_code == 200:
                        answer = response.json().get("answer")
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    else:
                        st.error(f"Error: {response.text}")

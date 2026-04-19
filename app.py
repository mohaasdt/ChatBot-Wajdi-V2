import streamlit as st
import json
import os
from datetime import datetime
from gemini_client import ask_gemini
from auth import authenticate, register_user, user_exists
from chat_history import (
    save_conversation,
    get_conversation,
    list_conversations,
    delete_conversation,
    clear_all_conversations,
)

# 🎨 SVG ICONS DEFINITION
def get_svg_icon(icon_name):
    """Return SVG icon as HTML string"""
    icons = {
        "wajdibot": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="5" y="10" width="18" height="13" rx="4" stroke="#00dcff" stroke-width="1.6"/><circle cx="10.5" cy="16.5" r="1.8" fill="#00dcff"/><circle cx="17.5" cy="16.5" r="1.8" fill="#00dcff"/><line x1="14" y1="10" x2="14" y2="6" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round"/><circle cx="14" cy="5" r="1.5" stroke="#00dcff" stroke-width="1.4"/><line x1="5" y1="16.5" x2="3" y2="16.5" stroke="#00dcff" stroke-width="1.4" stroke-linecap="round"/><line x1="23" y1="16.5" x2="25" y2="16.5" stroke="#00dcff" stroke-width="1.4" stroke-linecap="round"/></svg>',
        "login": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="9" r="5" stroke="#00dcff" stroke-width="1.6"/><path d="M4 24c0-5.523 4.477-10 10-10s10 4.477 10 10" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/><circle cx="22" cy="8" r="3" fill="#22d3a5"/><circle cx="22" cy="8" r="1.5" fill="#0d1120"/></svg>',
        "logout": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M11 5H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h4" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/><path d="M18 19l5-5-5-5" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><line x1="23" y1="14" x2="11" y2="14" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/></svg>',
        "new_chat": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M5 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H9l-4 3V7z" stroke="#00dcff" stroke-width="1.6" stroke-linejoin="round"/><line x1="14" y1="10" x2="14" y2="17" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/><line x1="10.5" y1="13.5" x2="17.5" y2="13.5" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/></svg>',
        "refresh": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M5 14a9 9 0 0 1 15.36-6.36L23 5" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M23 5v5h-5" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M23 14a9 9 0 0 1-15.36 6.36L5 23" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M5 23v-5h5" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "search": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="12.5" cy="12.5" r="7" stroke="#00dcff" stroke-width="1.6"/><line x1="18" y1="18" x2="23" y2="23" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/></svg>',
        "delete": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><line x1="5" y1="8" x2="23" y2="8" stroke="#f87171" stroke-width="1.6" stroke-linecap="round"/><path d="M11 8V6h6v2" stroke="#f87171" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M7 8l1 14h12l1-14" stroke="#f87171" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="13" x2="12" y2="19" stroke="#f87171" stroke-width="1.3" stroke-linecap="round"/><line x1="16" y1="13" x2="16" y2="19" stroke="#f87171" stroke-width="1.3" stroke-linecap="round"/></svg>',
        "time": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#00dcff" stroke-width="1.6"/><path d="M14 9v5l3 3" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "chat": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M5 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-4 3V7z" stroke="#00dcff" stroke-width="1.6" stroke-linejoin="round"/><circle cx="10" cy="11.5" r="1.2" fill="#00dcff"/><circle cx="14" cy="11.5" r="1.2" fill="#00dcff"/><circle cx="18" cy="11.5" r="1.2" fill="#00dcff"/></svg>',
        "microphone": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="11" y="4" width="6" height="11" rx="3" stroke="#00dcff" stroke-width="1.6"/><path d="M6 15a8 8 0 0 0 16 0" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/><line x1="14" y1="23" x2="14" y2="19" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/><line x1="10" y1="23" x2="18" y2="23" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/></svg>',
        "english_mode": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#00dcff" stroke-width="1.6"/><path d="M10 11h3.5a1.5 1.5 0 0 1 0 3H10v-3z" stroke="#00dcff" stroke-width="1.3" stroke-linejoin="round"/><line x1="10" y1="14" x2="18" y2="14" stroke="#00dcff" stroke-width="1.3" stroke-linecap="round"/><line x1="10" y1="17" x2="16" y2="17" stroke="#00dcff" stroke-width="1.3" stroke-linecap="round"/></svg>',
        "send": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M5 14L23 5 14 23l-2-7-7-2z" stroke="#00dcff" stroke-width="1.6" stroke-linejoin="round" fill="none"/><line x1="14" y1="16" x2="23" y2="5" stroke="#00dcff" stroke-width="1.4" stroke-linecap="round"/></svg>',
        "send_up": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#00dcff" stroke-width="1.6"/><path d="M14 19v-9M10 14l4-4 4 4" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "attach": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M21 13.5L12 22.5a6 6 0 0 1-8.49-8.49l9.9-9.9a4 4 0 0 1 5.66 5.66L9.17 19.66a2 2 0 0 1-2.83-2.83l8.49-8.48" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>',
        "emoji": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#00dcff" stroke-width="1.6"/><circle cx="10.5" cy="12" r="1.2" fill="#00dcff"/><circle cx="17.5" cy="12" r="1.2" fill="#00dcff"/><path d="M9.5 17c1 2 7.5 2 9 0" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round"/></svg>',
        "copy": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="10" y="10" width="13" height="13" rx="2.5" stroke="#00dcff" stroke-width="1.5"/><path d="M7 18H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v1" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round"/></svg>',
        "share": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M10.5 13.5a4 4 0 0 0 5.8.5l3.2-3.2a4 4 0 0 0-5.66-5.66l-1.74 1.74" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round"/><path d="M17.5 14.5a4 4 0 0 0-5.8-.5l-3.2 3.2a4 4 0 0 0 5.66 5.66l1.74-1.74" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round"/></svg>',
        "download": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M14 5v13M9 14l5 5 5-5" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M5 21h18" stroke="#00dcff" stroke-width="1.6" stroke-linecap="round"/></svg>',
        "online": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#22d3a5" stroke-width="1.5"/><circle cx="14" cy="14" r="4" fill="#22d3a5"/></svg>',
        "offline": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#f87171" stroke-width="1.5"/><line x1="10" y1="10" x2="18" y2="18" stroke="#f87171" stroke-width="1.6" stroke-linecap="round"/><line x1="18" y1="10" x2="10" y2="18" stroke="#f87171" stroke-width="1.6" stroke-linecap="round"/></svg>',
        "settings": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="3" stroke="#00dcff" stroke-width="1.5"/><path d="M14 5v2M14 21v2M5 14h2M21 14h2M7.22 7.22l1.42 1.42M19.36 19.36l1.42 1.42M7.22 20.78l1.42-1.42M19.36 8.64l1.42-1.42" stroke="#00dcff" stroke-width="1.5" stroke-linecap="round"/></svg>',
        "info": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#00dcff" stroke-width="1.6"/><line x1="14" y1="13" x2="14" y2="19" stroke="#00dcff" stroke-width="1.8" stroke-linecap="round"/><circle cx="14" cy="10" r="1.2" fill="#00dcff"/></svg>',
        "darija": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="7" width="20" height="14" rx="3" stroke="#00dcff" stroke-width="1.5"/><rect x="4" y="7" width="7" height="14" fill="#22c55e" opacity="0.7"/><rect x="17" y="7" width="7" height="14" fill="#ef4444" opacity="0.7"/><path d="M12 12a2 2 0 1 0 4 0" stroke="#fff" stroke-width="1.2" stroke-linecap="round" fill="none"/><path d="M11.5 14.5c.5 1.5 5 1.5 5 0" stroke="#fff" stroke-width="1.2" stroke-linecap="round" fill="none"/></svg>',
        "french": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="7" width="20" height="14" rx="3" stroke="#00dcff" stroke-width="1.5"/><rect x="4" y="7" width="7" height="14" fill="#3b5fcb" opacity="0.9"/><rect x="17" y="7" width="7" height="14" fill="#ef4444" opacity="0.9"/><rect x="11" y="7" width="6" height="14" fill="#f8f8f8" opacity="0.9"/></svg>',
        "english": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="7" width="20" height="14" rx="3" fill="#1a3a8f" opacity="0.9"/><rect x="4" y="7" width="20" height="14" rx="3" stroke="#00dcff" stroke-width="1.5"/><line x1="4" y1="7" x2="24" y2="21" stroke="white" stroke-width="1.2" opacity="0.6"/><line x1="24" y1="7" x2="4" y2="21" stroke="white" stroke-width="1.2" opacity="0.6"/><line x1="14" y1="7" x2="14" y2="21" stroke="white" stroke-width="2.5"/><line x1="4" y1="14" x2="24" y2="14" stroke="white" stroke-width="2.5"/><line x1="14" y1="7" x2="14" y2="21" stroke="#ef4444" stroke-width="1.2"/><line x1="4" y1="14" x2="24" y2="14" stroke="#ef4444" stroke-width="1.2"/></svg>',
        "multilingual": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="14" cy="14" r="9" stroke="#00dcff" stroke-width="1.6"/><ellipse cx="14" cy="14" rx="4.5" ry="9" stroke="#00dcff" stroke-width="1.2"/><line x1="5" y1="14" x2="23" y2="14" stroke="#00dcff" stroke-width="1.2"/><path d="M7 9.5c2 1 4 1.5 7 1.5s5-.5 7-1.5" stroke="#00dcff" stroke-width="1.2" stroke-linecap="round"/><path d="M7 18.5c2-1 4-1.5 7-1.5s5 .5 7 1.5" stroke="#00dcff" stroke-width="1.2" stroke-linecap="round"/></svg>',
        "history": '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M5 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H9l-4 3V7z" stroke="#00dcff" stroke-width="1.5" stroke-linejoin="round"/><line x1="9" y1="11" x2="19" y2="11" stroke="#00dcff" stroke-width="1.3" stroke-linecap="round"/><line x1="9" y1="15" x2="15" y2="15" stroke="#00dcff" stroke-width="1.3" stroke-linecap="round"/></svg>',
    }
    return icons.get(icon_name, "")

st.set_page_config(
    page_title="WajdiBot - MultiLing Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🎨 DESIGN CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&family=Inter:wght@400;500;600;700&display=swap');

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

html, body, [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f0f2e 0%, #1a1a4d 50%, #0d0d26 100%);
    color: #e0e0e0;
    font-family: 'Inter', 'Poppins', sans-serif;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 700;
    letter-spacing: 0.5px;
}

p, span, label {
    font-family: 'Inter', sans-serif !important;
    font-weight: 400;
    letter-spacing: 0.3px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a4d 0%, #0f0f2e 100%);
    border-right: 1px solid #2d3748;
    font-family: 'Poppins', 'Inter', sans-serif;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: white;
    font-family: 'Poppins', 'Inter', sans-serif;
}

[data-testid="stSidebar"] h1, 
[data-testid="stSidebar"] h2, 
[data-testid="stSidebar"] h3 {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    letter-spacing: 0.5px;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    letter-spacing: 0.3px;
}

[data-testid="stSidebar"] button {
    font-family: 'Poppins', sans-serif;
    font-weight: 600;
    letter-spacing: 0.4px;
}

/* Main content area */
[data-testid="stChatMessage"] {
    padding: 1.5rem;
    border-radius: 12px;
    margin-bottom: 1rem;
}

/* User message */
.user-message {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 1rem;
}

.user-bubble {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
    color: white;
    padding: 14px 18px;
    border-radius: 18px 18px 4px 18px;
    max-width: 70%;
    word-wrap: break-word;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
    animation: slideInRight 0.3s ease-out;
}

/* Bot message */
.bot-message {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 1rem;
}

.bot-bubble {
    background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
    color: #e0e0e0;
    padding: 14px 18px;
    border-radius: 18px 18px 18px 4px;
    max-width: 70%;
    word-wrap: break-word;
    border-left: 4px solid #00d4ff;
    box-shadow: 0 4px 15px rgba(31, 209, 0, 0.1);
    animation: slideInLeft 0.3s ease-out;
}

@keyframes slideInRight {
    from {
        opacity: 0;
        transform: translateX(20px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes slideInLeft {
    from {
        opacity: 0;
        transform: translateX(-20px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

@keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}

@keyframes glow {
    0%, 100% { 
        text-shadow: 0 0 12px #00d4ff, 0 0 25px #00d4ff;
    }
    50% { 
        text-shadow: 0 0 20px #00d4ff, 0 0 35px #00d4ff;
    }
}

@keyframes slideUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes shimmer {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
}

/* Welcome screen */
.welcome-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 250px;
    text-align: center;
    padding: 15px 20px;
    animation: fadeIn 0.5s ease-out;
}

.welcome-icon {
    font-size: 60px;
    margin-bottom: 8px;
    animation: bounce 2s infinite;
}

.welcome-title {
    font-size: 40px;
    font-weight: bold;
    color: #00d4ff;
    margin-bottom: 8px;
    animation: glow 2s ease-in-out infinite, slideUp 0.6s ease-out;
    letter-spacing: 1px;
}

.welcome-subtitle {
    font-size: 14px;
    color: #a0a0a0;
    margin-bottom: 20px;
    line-height: 1.6;
    animation: fadeIn 0.8s ease-out 0.2s backwards;
}

/* Mode selection boxes animations */
.mode-box {
    animation: slideUp 0.6s ease-out;
    transition: all 0.3s ease;
}

.mode-box:hover {
    transform: translateY(-5px) scale(1.02);
    border-color: #00d4ff !important;
    box-shadow: 0 0 20px rgba(0, 212, 255, 0.3) !important;
}

.mode-buttons {
    display: flex;
    justify-content: center;
    gap: 20px;
    flex-wrap: wrap;
}

.mode-btn {
    background: linear-gradient(135deg, #3b82f6, #2563eb);
    color: white;
    padding: 15px 25px;
    border-radius: 12px;
    border: 2px solid transparent;
    cursor: pointer;
    font-size: 16px;
    transition: all 0.3s ease;
    text-decoration: none;
}

.mode-btn:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 25px rgba(59, 130, 246, 0.4);
    border-color: #00d4ff;
}

/* Input area */
.input-container {
    display: flex;
    gap: 10px;
    padding: 20px;
    background: linear-gradient(180deg, #1f2937 0%, #111827 100%);
    border-top: 1px solid #2d3748;
    border-radius: 12px 12px 0 0;
}

[data-testid="stChatInputContainer"] {
    padding: 20px;
    background: linear-gradient(180deg, #1f2937 0%, #111827 100%);
    border-top: 1px solid #2d3748;
}

[data-testid="stChatInputContainer"] input {
    background: linear-gradient(135deg, #2d3748 0%, #1f2937 100%) !important;
    color: white !important;
    border: 1px solid #404854 !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    font-size: 16px !important;
}

[data-testid="stChatInputContainer"] input::placeholder {
    color: #808080 !important;
}

/* Buttons styling */
.stButton button {
    background: linear-gradient(135deg, #00d4ff, #00d4ff) !important;
    color: #000 !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: bold !important;
    font-family: 'Poppins', sans-serif !important;
    font-size: 15px !important;
    letter-spacing: 0.5px !important;
    transition: all 0.3s ease !important;
}

.stButton button:hover {
    transform: scale(1.05) !important;
    box-shadow: 0 5px 20px rgba(31, 245, 0, 0.4) !important;
}

/* Sidebar history items */
.history-item {
    background: rgba(59, 130, 246, 0.1);
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 10px;
    cursor: pointer;
    border-left: 3px solid #00d4ff;
    transition: all 0.3s ease;
}

.history-item:hover {
    background: rgba(59, 130, 246, 0.2);
    transform: translateX(5px);
}

/* Title styles */
.title-container {
    text-align: center;
    margin-bottom: 30px;
}

.main-title {
    font-size: 36px;
    font-weight: bold;
    background: linear-gradient(135deg, #00d4ff, #00d4ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 10px;
}

.subtitle {
    font-size: 16px;
    color: #a0a0a0;
}

/* Language buttons */
.language-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 15px;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(31, 245, 0, 0.1));
    border: 1px solid #404854;
    border-radius: 8px;
    color: white;
    cursor: pointer;
    margin-bottom: 8px;
    transition: all 0.3s ease;
}

.language-btn:hover {
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.3), rgba(31, 245, 0, 0.2));
    border-color: #00d4ff;
}

.language-btn.active {
    background: linear-gradient(135deg, #3b82f6, #2563eb);
    border-color: #00d4ff;
}

/* Chat container */
.chat-container {
    padding: 20px;
    max-width: 900px;
    margin: 0 auto;
}

/* Chat messages */
.user-message {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 15px;
    animation: slideInLeft 0.4s ease-out;
}

.user-bubble {
    background: linear-gradient(135deg, #3b82f6, #1e40af);
    padding: 12px 16px;
    border-radius: 12px;
    max-width: 70%;
    word-wrap: break-word;
    border: 1px solid #00d4ff;
    color: white;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.bot-message {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 15px;
    animation: slideInLeft 0.4s ease-out;
}

.bot-bubble {
    background: linear-gradient(135deg, rgba(45, 55, 72, 0.8), rgba(30, 41, 59, 0.8));
    padding: 12px 16px;
    border-radius: 12px;
    max-width: 70%;
    word-wrap: break-word;
    border: 1px solid #00d4ff;
    color: #e0e7ff;
    box-shadow: 0 4px 12px rgba(0, 212, 255, 0.2);
}

.bot-bubble:hover {
    box-shadow: 0 6px 16px rgba(0, 212, 255, 0.4);
}

.messages-area {
    min-height: 500px;
    display: flex;
    flex-direction: column;
}

/* Divider */
hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, #404854, transparent);
    margin: 15px 0;
}

/* Loading spinner */
.spinner {
    color: #00d4ff;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* Info messages */
.stInfo {
    background: rgba(31, 209, 0, 0.1) !important;
    border-left: 4px solid #00d4ff !important;
    color: #e0e0e0 !important;
}

/* Success messages */
.stSuccess {
    background: rgba(31, 209, 0, 0.2) !important;
    border-left: 4px solid #00d4ff !important;
    color: #00d4ff !important;
}

/* Error messages */
.stError {
    background: rgba(239, 68, 68, 0.1) !important;
    border-left: 4px solid #ef4444 !important;
}

/* Code blocks */
.stCode {
    background: rgba(45, 55, 72, 0.5) !important;
    border: 1px solid #404854 !important;
    border-radius: 8px !important;
}

/* Hide/style Streamlit header area */
[data-testid="stHeaderContainer"],
.stApp header,
header {
    background: linear-gradient(135deg, #0f0f2e 0%, #1a1a4d 50%, #0d0d26 100%) !important;
    border-bottom: 1px solid #2d3748 !important;
}

[data-testid="stToolbar"],
.toolbar {
    background: linear-gradient(135deg, #0f0f2e 0%, #1a1a4d 50%, #0d0d26 100%) !important;
    border-bottom: 1px solid #2d3748 !important;
}

/* Style banner area */
[data-testid="stDecoration"] {
    display: none !important;
}

.st-emotion-cache-1yiq2ps {
    background: linear-gradient(135deg, #0f0f2e 0%, #1a1a4d 50%, #0d0d26 100%) !important;
}

/* Full height chat input */
[data-testid="stChatInputContainer"] {
    padding: 15px 20px !important;
    background: linear-gradient(180deg, #1a1a4d 0%, #0f0f2e 100%) !important;
    border-top: 1px solid #2d3748 !important;
    margin-bottom: 0 !important;
}

/* Main content padding fix */
[data-testid="stMainBlockContainer"] {
    padding-bottom: 0 !important;
}

/* Footer area dark background */
footer {
    background: linear-gradient(135deg, #0f0f2e 0%, #1a1a4d 50%, #0d0d26 100%) !important;
}
</style>
""", unsafe_allow_html=True)

# 💾 Session state initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = datetime.now().strftime("%Y%m%d_%H%M%S")

if "language" not in st.session_state:
    st.session_state.language = "darija"

if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "show_welcome" not in st.session_state:
    st.session_state.show_welcome = True

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "username" not in st.session_state:
    st.session_state.username = None

# ============ AUTHENTICATION PAGE ============
if not st.session_state.authenticated:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        wajdibot_svg = get_svg_icon("wajdibot").replace('<svg', '<svg style="width:48px; height:48px; display:inline-block;"')
        st.markdown(f"""
        <div style="text-align: center; padding: 40px;">
            <div style="text-align: center; margin-bottom: 20px;">{wajdibot_svg}</div>
            <div style="font-size: 32px; font-weight: bold; color: #00d4ff; margin-bottom: 10px;">WajdiBot</div>
            <div style="font-size: 14px; color: #a0a0a0;">Assistant Multilingue Intelligent</div>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 Connexion", "📝 Inscription"])
        
        with tab1:
            st.markdown("### Connexion")
            login_username = st.text_input("Nom d'utilisateur:", key="login_username")
            login_password = st.text_input("Mot de passe:", type="password", key="login_password")
            
            if st.button("Se connecter", use_container_width=True, key="login_btn"):
                if login_username and login_password:
                    success, msg = authenticate(login_username, login_password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.username = login_username
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.warning("Veuillez remplir tous les champs")
            
            st.divider()
            st.caption("💡 Pas de compte? Inscrivez-vous ci-dessous!")
        
        with tab2:
            st.markdown("### Inscription")
            reg_username = st.text_input("Nom d'utilisateur:", key="reg_username")
            reg_email = st.text_input("Email (optionnel):", key="reg_email")
            reg_password = st.text_input("Mot de passe:", type="password", key="reg_password")
            reg_confirm = st.text_input("Confirmer le mot de passe:", type="password", key="reg_confirm")
            
            if st.button("S'inscrire", use_container_width=True, key="register_btn"):
                if reg_username and reg_password:
                    if reg_password != reg_confirm:
                        st.error("❌ Les mots de passe ne correspondent pas")
                    else:
                        success, msg = register_user(reg_username, reg_password, reg_email)
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)
                else:
                    st.warning("Veuillez remplir les champs obligatoires")
    
    st.stop()

# ============ SIDEBAR ============
with st.sidebar:
    # Sidebar header with dynamic styling
    st.markdown("""
    <div style="
        text-align: center;
        padding: 20px 0;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.05), rgba(59, 130, 246, 0.05));
        border-radius: 12px;
        border: 1px solid #00d4ff;
        margin-bottom: 20px;
    ">
        <div style="text-align: center; margin-bottom: 10px; animation: bounce 2s infinite;">"""+get_svg_icon("wajdibot").replace('<svg', '<svg style="width:40px; height:40px; display:inline-block;"')+"""</div>
        <div style="
            font-size: 28px;
            font-weight: bold;
            background: linear-gradient(135deg, #00d4ff, #00d4ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: glow 2s ease-in-out infinite;
            letter-spacing: 1px;
        ">WajdiBot</div>
        <div style="
            font-size: 12px;
            color: #a0a0a0;
            margin-top: 8px;
            animation: fadeIn 0.8s ease-out;
        ">✨ Assistant Multilingue ✨</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # User info
    st.markdown(f"**👥 Connecté: {st.session_state.username}**")
    if st.button("🚪 Déconnexion", use_container_width=True, key="logout_btn"):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.session_state.messages = []
        st.session_state.show_welcome = True
        st.rerun()
    
    st.markdown("---")
    
    # Language selection with new icons
    st.markdown(f"**🌐 Langage:**", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🇲🇦 Darija", use_container_width=True, key="lang_darija"):
            st.session_state.language = "darija"
            st.rerun()
    with col2:
        if st.button("🇫🇷 Français", use_container_width=True, key="lang_fr"):
            st.session_state.language = "french"
            st.rerun()
    with col3:
        if st.button("🇬🇧 English", use_container_width=True, key="lang_en"):
            st.session_state.language = "english"
            st.rerun()
    
    # Current language indicator
    lang_emoji = {"darija": "🇲🇦", "french": "🇫🇷", "english": "🇬🇧"}
    lang_name = {"darija": "Darija", "french": "Français", "english": "English"}
    st.markdown(f"**✨ {lang_emoji.get(st.session_state.language, '🌍')} {lang_name.get(st.session_state.language, 'Unknown')}**")
    
    st.markdown("---")
    
    # Action buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button(f" Nouveau", use_container_width=True, key="new_conv_btn", help="Créer une nouvelle conversation"):
            st.session_state.conversation_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            st.session_state.messages = []
            st.session_state.show_welcome = True
            st.rerun()
    
    with col2:
        if st.button(" Rafraîchir", use_container_width=True, key="refresh_btn"):
            st.rerun()
    

    # History section with tabs
    st.markdown("**� Mes Conversations**")
    
    # Get conversations
    conversations = list_conversations(limit=30)
    
    if not conversations:
        st.info("💭 Pas de conversations encore. Commence une nouvelle!")
    else:
        st.markdown(f"📊 **{len(conversations)} chat(s)**")
        
        for idx, conv in enumerate(conversations, 1):
            conv_id = conv.get("id")
            language = conv.get("language", "darija")
            created_at = conv.get("created_at", "")
            
            # Parse date
            try:
                date_obj = datetime.fromisoformat(created_at)
                date_str = date_obj.strftime("%d/%m %H:%M")
            except:
                date_str = "Date inconnue"
            
            # Emoji for language
            lang_emoji_map = {"darija": "🇲🇦", "french": "🇫🇷", "english": "🇬🇧"}
            lang_emoji = lang_emoji_map.get(language, "📝")
            
            # Create collapsible conversation item
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    if st.button(
                        f"{lang_emoji} Chat {idx}\n🕐 {date_str}",
                        use_container_width=True,
                        key=f"conv_{conv_id}"
                    ):
                        # Load conversation
                        st.session_state.conversation_id = conv_id
                        st.session_state.messages = conv.get("messages", [])
                        st.session_state.show_welcome = False
                        st.session_state.language = language
                        st.rerun()
                
                with col2:
                    if st.button("🗑️", key=f"del_{conv_id}", help="Supprimer"):
                        delete_conversation(conv_id)
                        st.success("Supprimé!")
                        st.rerun()
                
                st.divider()
    
    st.markdown("---")
    
    # Settings
    st.markdown("**🛠️ Paramètres:**")
    
    if st.button("🧹 Vider Tout", use_container_width=True, key="clear_all_btn", help="Supprimer toutes les conversations"):
        clear_all_conversations()
        st.session_state.messages = []
        st.session_state.show_welcome = True
        st.success("✅ Tout effacé!")
        st.rerun()

# ============ MAIN CONTENT ============
col1, col2 = st.columns([0.02, 0.98])

with col2:
    # Welcome screen
    if st.session_state.show_welcome:
        # Top header with logo and title
        st.markdown("""
        <div style="
            text-align: center;
            padding: 15px 0;
            margin-bottom: 10px;
        ">
            <div style="
                font-size: 50px;
                font-weight: bold;
                background: linear-gradient(135deg, #00d4ff, #00d4ff);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: glow 2s ease-in-out infinite, slideUp 0.6s ease-out;
                letter-spacing: 2px;
            ">
                🤖 WajdiBot
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="welcome-container">
            <div class="welcome-icon">{get_svg_icon("wajdibot").replace('<svg', '<svg style="width:60px; height:60px; display:inline-block;"')}</div>
            <div class="welcome-title">Bonjour {st.session_state.username}! 👋</div>
            <div class="welcome-subtitle">
                Je suis WajdiBot, votre assistant multilingue intelligent.<br>
                Prêt à discuter en Darija, Français ou Anglais ?
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Mode selection boxes
        col1, col2, col3 = st.columns(3)
        
        with col1:
            chat_svg = get_svg_icon("chat")
            st.markdown(f"""
            <div class="mode-box" style="
                background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(31, 245, 0, 0.05));
                padding: 15px;
                border-radius: 12px;
                border: 1px solid #404854;
                text-align: center;
                transition: all 0.3s ease;
            ">
                <div style="font-size: 35px; margin-bottom: 8px;">{chat_svg}</div>
                <div style="font-size: 16px; color: white; font-weight: bold;">Discuter</div>
                <div style="font-size: 12px; color: #a0a0a0; margin-top: 5px;">Conversation libre</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            darija_svg = get_svg_icon("darija")
            st.markdown(f"""
            <div class="mode-box" style="
                background: linear-gradient(135deg, rgba(31, 245, 0, 0.1), rgba(0, 212, 255, 0.05));
                padding: 15px;
                border-radius: 12px;
                border: 1px solid #00d4ff;
                text-align: center;
                transition: all 0.3s ease;
            ">
                <div style="font-size: 35px; margin-bottom: 8px;">{darija_svg}</div>
                <div style="font-size: 16px; color: white; font-weight: bold;">MA Darija</div>
                <div style="font-size: 12px; color: #a0a0a0; margin-top: 5px;">Tcelem b darija</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            english_svg = get_svg_icon("english")
            st.markdown(f"""
            <div class="mode-box" style="
                background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(59, 130, 246, 0.05));
                padding: 15px;
                border-radius: 12px;
                border: 1px solid #404854;
                text-align: center;
                transition: all 0.3s ease;
            ">
                <div style="font-size: 35px; margin-bottom: 8px;">{english_svg}</div>
                <div style="font-size: 16px; color: white; font-weight: bold;">GB English</div>
                <div style="font-size: 12px; color: #a0a0a0; margin-top: 5px;">Chat in English</div>
            </div>
            """, unsafe_allow_html=True)

    # Chat messages - improved display
    else:
        chat_container = st.container()
        with chat_container:
            if len(st.session_state.messages) == 0:
                st.markdown("""
                <div style="text-align: center; padding: 40px; color: #a0a0a0;">
                    <div style="font-size: 32px; margin-bottom: 15px;">💭</div>
                    <div>Aucun message. Commencez une conversation!</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Display messages with better formatting
                for i, msg in enumerate(st.session_state.messages):
                    if msg["role"] == "User":
                        st.markdown(f"""
                        <div class="user-message">
                            <div class="user-bubble">👤 {msg["content"]}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="bot-message">
                            <div class="bot-bubble">🤖 {msg["content"]}</div>
                        </div>
                        """, unsafe_allow_html=True)
                
                # Spacer for input area
                st.markdown("<br><br>", unsafe_allow_html=True)

# ============ INPUT AREA ============
# Custom input handling with Enter key
user_input = st.chat_input(
    placeholder="Tapez votre message..",
    key="chat_input"
)

if user_input:
    # Hide welcome screen
    st.session_state.show_welcome = False
    
    # Add user message
    st.session_state.messages.append({"role": "User", "content": user_input})
    
    # Save to history
    save_conversation(st.session_state.conversation_id, st.session_state.messages, st.session_state.language)
    
    # Get bot response
    with st.spinner("⏳ WajdiBot réfléchit..."):
        reply = ask_gemini(user_input, st.session_state.messages, st.session_state.language)
    
    # Add bot message
    st.session_state.messages.append({"role": "Bot", "content": reply})
    
    # Save updated conversation
    save_conversation(st.session_state.conversation_id, st.session_state.messages, st.session_state.language)
    
    st.rerun()

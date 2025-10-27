import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from gemini_chat import chat_with_gemini

st.set_page_config(page_title="Chat Agent", page_icon="🤖")
st.markdown("""
    <style>
    .chat-bubble-user {
        background: #e0e7ff;
        color: #222;
        padding: 10px 16px;
        border-radius: 16px 16px 4px 16px;
        margin-bottom: 4px;
        max-width: 80%;
        align-self: flex-end;
        font-size: 1.1em;
        word-break: break-word;
        overflow-wrap: anywhere;
        white-space: pre-wrap;
    }
    .chat-bubble-ai {
        background: #f6f8fa;
        color: #222;
        padding: 10px 16px;
        border-radius: 16px 16px 16px 4px;
        margin-bottom: 4px;
        max-width: 80%;
        align-self: flex-start;
        font-size: 1.1em;
        word-break: break-word;
        overflow-wrap: anywhere;
        white-space: pre-wrap;
    }
    .tool-msg {
        color: #fff;
        background: #0074D9;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 6px;
        font-size: 0.98em;
    }
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 2px;
        margin-bottom: 12px;
    }
    </style>
""", unsafe_allow_html=True)
st.title(" Chat Agent")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "tool_log" not in st.session_state:
    st.session_state.tool_log = []
if "input" not in st.session_state:
    st.session_state.input = ""

# Use a temp variable for input, clear session_state.input before rerun
user_input = st.session_state.input


# Tool confirmation state
if "pending_tool" not in st.session_state:
    st.session_state.pending_tool = None
if "pending_tool_input" not in st.session_state:
    st.session_state.pending_tool_input = None
if "pending_tool_name" not in st.session_state:
    st.session_state.pending_tool_name = None

if user_input and not st.session_state.pending_tool:
    tool_msg, reply = chat_with_gemini(user_input, st.session_state.chat_history)
    if isinstance(tool_msg, dict) and tool_msg.get("pending_tool"):
        # Store pending tool call for confirmation
        st.session_state.pending_tool = True
        st.session_state.pending_tool_name = tool_msg["tool_name"]
        st.session_state.pending_tool_input = tool_msg["tool_input"]
        st.session_state.chat_history.append(HumanMessage(content=user_input))
        st.session_state.input = ""  # Clear before rerun
        st.rerun()
    else:
        st.session_state.chat_history.append(HumanMessage(content=user_input))
        st.session_state.chat_history.append(AIMessage(content=reply))
        st.session_state.tool_log.append(tool_msg)
        st.session_state.input = ""  # Clear before rerun
        st.rerun()

# Tool confirmation UI
if st.session_state.pending_tool:
    
    tool_descriptions = {
        "Web Search": "Search Google for up-to-date information.",
        "Weather": "Get the current weather for a city.",
        "Calculator": "Evaluate a math expression.",
        "Python Interpreter": "Run Python code or calculations.",
        "Wikipedia": "Get the Wikipedia page for a topic."
    }
    tool_name = st.session_state.pending_tool_name
    tool_desc = tool_descriptions.get(tool_name, "Use an external tool.")
    st.markdown(f'''
    <div style="background: #f0f4ff; border: 2px solid #4f8cff; border-radius: 5px; padding: 10px 14px; margin: 4px 0 6px 0; box-shadow: 0 2px 12px #0001; max-width: 480px; max-height: 350px; overflow-y: auto; word-break: break-word; overflow-wrap: anywhere; white-space: pre-wrap;">
            <div style="display: flex; align-items: center; gap: 16px;">
                <div style="word-break: break-word; overflow-wrap: anywhere; white-space: pre-wrap;">
                    <span style="font-size: 1.25em; font-weight: 600; color: #1a237e;">{tool_name}</span><br>
                    <span style="font-size: 1.05em; color: #333;">{tool_desc}</span>
                </div>
            </div>
            <div style="margin: 18px 0 10px 0; font-size: 1.08em; color: #222;">
                <b>Input:</b> <span style="background: #e3e9f7; padding: 4px 10px; border-radius: 6px;">{st.session_state.pending_tool_input}</span>
            </div>
        </div>
    ''', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        custom_yes = st.markdown('<style>div[data-testid="column"] button[kind="secondary"] {background: #4f8cff !important; color: #fff !important; border-radius: 8px; padding: 10px 32px; font-size: 1.1em; font-weight: 600; margin-top: -18px; margin-bottom: 18px;} </style>', unsafe_allow_html=True)
        if st.button("Yes, run tool", key="tool_yes"):
            tool_msg, reply = chat_with_gemini({
                "pending_tool_confirm": True,
                "tool_name": st.session_state.pending_tool_name,
                "tool_input": st.session_state.pending_tool_input
            }, st.session_state.chat_history)
            st.session_state.chat_history.append(AIMessage(content=str(reply)))
            st.session_state.tool_log.append(str(tool_msg) if tool_msg else "")
            st.session_state.pending_tool = None
            st.session_state.pending_tool_name = None
            st.session_state.pending_tool_input = None
            st.rerun()
    with col2:
        custom_no = st.markdown('<style>div[data-testid="column"] button[kind="secondary"] {background: #fff !important; color: #4f8cff !important; border: 2px solid #4f8cff !important; border-radius: 8px; padding: 10px 32px; font-size: 1.1em; font-weight: 600; margin-top: -18px; margin-bottom: 18px;} </style>', unsafe_allow_html=True)
        if st.button("No, cancel", key="tool_no"):
            tool_msg, reply = chat_with_gemini({
                "pending_tool_cancel": True,
                "tool_name": st.session_state.pending_tool_name,
                "tool_input": st.session_state.pending_tool_input
            }, st.session_state.chat_history)
            st.session_state.chat_history.append(AIMessage(content=str(reply)))
            st.session_state.tool_log.append(str(tool_msg) if tool_msg else "")
            st.session_state.pending_tool = None
            st.session_state.pending_tool_name = None
            st.session_state.pending_tool_input = None
            st.rerun()

st.text_input("Type your message and press Enter...", key="input", value=st.session_state.input, label_visibility="collapsed")

# Display chat history and tool logs
for i, msg in enumerate(st.session_state.chat_history):
    if isinstance(msg, HumanMessage):
        st.markdown(f'<div class="chat-container"><div class="chat-bubble-user">{msg.content}</div></div>', unsafe_allow_html=True)
    else:
        # Show tool output (if any) in a colored box, then Gemini's answer in a separate bubble
        tool_msg = st.session_state.tool_log[i//2] if i//2 < len(st.session_state.tool_log) else None
        shown_gemini = False
        if tool_msg:
            # Split tool_msg into process (first line) and output (rest)
            process, *output_lines = tool_msg.split('\n', 1)
            st.markdown(f'<div class="tool-msg">{process}</div>', unsafe_allow_html=True)
            if output_lines and output_lines[0].strip():
                output = output_lines[0]
                if 'Final ans:' in output:
                    before, final = output.split('Final ans:', 1)
                    if before.strip():
                        st.markdown(f'<div style="background:#444;color:#fff;padding:8px 14px;border-radius:8px;margin-bottom:6px;font-size:0.98em;max-width:80%;align-self:flex-start;opacity:0.85;"><b>Debug:</b><br>{before.strip()}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="chat-bubble-ai"><b>Final Answer:</b><br>{final.strip()}</div>', unsafe_allow_html=True)
                    shown_gemini = True
                else:
                    st.markdown(f'<div style="background:#222;color:#fff;padding:10px 16px;border-radius:8px;margin-bottom:6px;font-size:1.05em;max-width:80%;align-self:flex-start;"><b>Tool Output:</b><br>{output}</div>', unsafe_allow_html=True)
        # If Gemini reply itself contains 'Final ans:', split and show as above
        if not shown_gemini and 'Final ans:' in msg.content:
            before, final = msg.content.split('Final ans:', 1)
            if before.strip():
                st.markdown(f'<div style="background:#444;color:#fff;padding:8px 14px;border-radius:8px;margin-bottom:6px;font-size:0.98em;max-width:80%;align-self:flex-start;opacity:0.85;"><b>Debug:</b><br>{before.strip()}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="chat-bubble-ai"><b>Final Answer:</b><br>{final.strip()}</div>', unsafe_allow_html=True)
        elif not shown_gemini:
            # Always show the main Gemini reply (final answer) in a distinct chat bubble
            st.markdown(f'<div class="chat-bubble-ai"><b>Gemini:</b><br>{msg.content}</div>', unsafe_allow_html=True)

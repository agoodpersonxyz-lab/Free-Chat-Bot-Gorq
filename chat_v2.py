import streamlit as st
from groq import Groq

st.title("Free Groq Chatbot")

# 1. Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# 2. Display past messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. Handle new user input
if prompt := st.chat_input("What is on your mind?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Secure configuration reads key from local secrets or cloud dashboard
            active_client = Groq(
                api_key=st.secrets["GROQ_API_KEY"]
            )
            
            response = active_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ],
                stream=True
            )
            
            for chunk in response:
                if hasattr(chunk, 'choices') and chunk.choices:
                    choice = chunk.choices[0] if isinstance(chunk.choices, list) else chunk.choices
                    if hasattr(choice, 'delta') and choice.delta:
                        content = getattr(choice.delta, 'content', '')
                        if content:
                            full_response += content
                            message_placeholder.markdown(full_response + "▌")
                    
            message_placeholder.markdown(full_response)
            
        except Exception as e:
            full_response = f"Groq Error: {str(e)}"
            st.error(full_response)
        
    st.session_state.messages.append({"role": "assistant", "content": full_response})

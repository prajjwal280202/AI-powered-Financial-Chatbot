import streamlit as st
import pandas as pd
import os
import ollama

# App title
st.set_page_config(page_title="Llama 3 Chatbot")
# Function for generating LLaMA3 response.
def generate_llama3_response(df, prompt, model_name="llama3"):
    context = f"The dataframe has columns: {', '.join(df.columns)}\n\nUser Query: {prompt}\n\n"
    context += "Generate Python Pandas code to answer the query and give output in variable named result.Use df as the dataframe(which is already imported).Import packages needed(apart from pandas).Perform necessary checks priorly. Only give final code in return nothing else."

    os.system(r'"C:\Users\ltcol\AppData\Local\Programs\Ollama\ollama.exe" pull llama3')
    response = ollama.chat(
        model=model_name,
        messages=[{"role": "user", "content": context}]
    )
    return response["message"]["content"]


def CodeExecutor(df,code):
    result  = 0
    local_vars = {"df": df,"result": result}
    try:
        exec(code[3:-3], {}, local_vars)
        if "result" in local_vars:
            return local_vars["result"]
        return "No result variable found in code."
    except Exception as e:
        return f"Error: {e}"




# Replicate Credentials
with st.sidebar:
    st.title('Llama 3 Chatbot')
    st.write('This chatbot is created using the open-source Llama 3 LLM model from Meta.')
    uploaded_file = st.file_uploader(
        "Upload a file(in excel)",
        type=["xlsx"]
    )
    try:
        df = pd.read_excel(uploaded_file)
        st.dataframe(df)
    except Exception as e:
        f"Excel file not uploaded"

# Store LLM generated responses
if "messages" not in st.session_state.keys():
    st.session_state.messages = [{"role": "assistant", "content": "How may I assist you today?"}]

# Display or clear chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

def clear_chat_history():
    st.session_state.messages = [{"role": "assistant", "content": "How may I assist you today?"}]
st.sidebar.button('Clear Chat History', on_click=clear_chat_history)



# User-provided prompt
if prompt := st.chat_input(disabled=0):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

# Generate a new response if last message is not from assistant
if st.session_state.messages[-1]["role"] != "assistant":
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = generate_llama3_response(df,prompt=prompt)
            result = CodeExecutor(df,response)
            if isinstance(result, pd.DataFrame):
                st.dataframe(result)
            elif isinstance(result, pd.Series):
                st.dataframe(result.to_frame())
            else:
                st.markdown(result)
        message = {"role": "assistant", "content": result}
        st.session_state.messages.append(message)



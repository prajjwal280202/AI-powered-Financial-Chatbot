import streamlit as st
import pandas as pd
import os
import ollama

# App title
st.set_page_config(page_title="Ollama Chatbot")
# Function for generating LLaMA3 response.
def generate_ollama_response(df, prompt, model_name="minimax-m2:cloud"):
    context = f"The dataframe has columns: {', '.join(df.columns)}\n\nUser Query: {prompt}\n\n"
    context += "Generate Python Pandas code to answer the query and give output in variable named result.Use df as the dataframe(which is already imported).Import packages needed(apart from pandas). Only give final code in return nothing else."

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
        if code.startswith('```python'):
            if code.endswith('```'):
                exec(code[9:-3], {}, local_vars)
            else:
                exec(code[9:], {}, local_vars)
        elif code.startswith('```'):
            if code.endswith('```'):
                exec(code[3:-3], {}, local_vars)
            else:
                exec(code[3:], {}, local_vars)
        else:
            exec(code, {}, local_vars)



        if "result" in local_vars:
            return local_vars["result"]
        return "No result variable found in code."
    except Exception as e:
        return f"Error: {e}"




# Replicate Credentials
with st.sidebar:
    st.title('Ollama Chatbot')
    st.write('This chatbot is created using the open-source Ollama.')

    uploaded_file = st.file_uploader(
        "Upload a file(in excel)",
        type=["xlsx"]
    )
    st.write('It is advised to deal with missing values beforehand to prevent error')
    st.write("Please use technical terms like 'mean'(for average), 'std'(for standard deviation),'groupby'(for grouping columns) etc.")
    st.write('This chatbot is not for plotting or other uses anything.')
    st.write('Only for result that are tabular')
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
            response = generate_ollama_response(df,prompt=prompt)
            #st.text(response)
            result = CodeExecutor(df,response)
            if isinstance(result, pd.DataFrame):
                st.dataframe(result)
            elif isinstance(result, pd.Series):
                st.dataframe(result.to_frame())
            else:
                st.markdown(result)
        message = {"role": "assistant", "content": result}
        st.session_state.messages.append(message)



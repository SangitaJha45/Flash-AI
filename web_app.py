import json 
import os
import streamlit as st
import requests
import time
from groq import Groq
from streamlit_local_storage import LocalStorage

localS = LocalStorage()
saved = localS.getItem("chat_history")
if saved and not st.session_state.get("history"):
   st.session_state.history = json.loads(saved)
elif "history" not in st.session_state:
   st.session_state.history = []

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

st.title("🤖I am your personal AI assistant")
st.write("How may I help you?")

prompt = st.text_input("Ask your assistant anything:")

with st.expander("Need Help ❓"):
     st.write("Go to the black prompt box to search question")
     st.write("Go to the arrow icon on the top of the screen to visit search history")
     st.write("If you want to send us feedback go to the sidebar click on the feedback expander and give your feedback")
     st.write("After entering the question wait for some time until a response generated expander appears and click on it to get the answer")

if prompt and prompt != st.session_state.get("last_prompt"):
    st.session_state.last_prompt = prompt
             
    def generate_answer(response_obj):
       for chunk in response_obj:
          if chunk.choices[0].delta.content:
             yield chunk.choices[0].delta.content
                   
    with st.spinner("🔍 Thinking and analysing response..."):
         try:
            res = client.chat.completions.create(
               model="openai/gpt-oss-120b",
               messages=[{"role": "user", "content": prompt}],
               stream=True,
            )
           
            answer = st.write_stream(generate_answer(res))
            st.session_state.history.append({"prompt": prompt, "response": answer})
            localS.setItem("chat_history", json.dumps(st.session_state.history))
         except Exception as e:
            st.session_state.last_prompt = None
            st.warning(f"⚠️ Error: {e}")
            st.stop()
         
         st.success("Response generated successfully!")
         
         st.write("Do you like this Answer?")
         st.write("your feedback can help us in improvement of the answers")
         if st.button("yes 👍"):
            st.session_state.fb = "yes"
         if st.button("No 👎"):
            st.session_state.fb = "no"
         if st.session_state.get("fb") == "yes":
            st.write("Thanks, I am glad that you liked the Answer")
         if st.session_state.get("fb") == "no":
            st.write("I appologize, I will try to improve")
            if st.text_input("Can you help us in improvement"):
               st.write("Thanks for your feedback, We will try to work on it")

         
         with st.expander("ℹ About this Assistsnt"):
              st.write("This AI runs on cloud on any device")
              st.write("This AI is made using python coding and streamlit")
              st.write("developer: Vaishnav Chandra Jha")

         
with st.sidebar:
                st.header("Feedback")
                with st.expander("Do you want to give feedback ?", expanded=False):
                  rating = st.feedback("stars")
                  if rating is not None:
                     st.write("Thanks for your feedback")
                  if st.text_input("Other feedback"):
                     st.write("Feedback sended")
                
                st.header("Visit Search History")
                if st.button("Clear History"):
                   st.session_state.history = []
                   localS.setItem("chat_history", json.dumps([]))
    
                for item in reversed(st.session_state.history):
                        with st.expander(item['prompt'][:20]):
                             st.write(item['response'])


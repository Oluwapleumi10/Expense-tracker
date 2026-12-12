# login.py
import streamlit as st
from api_connect import sign_in, create_account, reset_password
import time
from utils import change_phase, password_citeria, return_token

if "navigation" not in st.session_state:
    st.session_state.navigation = 0

if "reg_counter" not in st.session_state:
    st.session_state.reg_counter = 0

if st.session_state.navigation == 0:
    tabs1, tabs2 = st.tabs(["Login", "Registration"])
    
    with tabs1:
        email = st.text_input("Email", key="email")
        password = st.text_input("Password", key="Password", type="password")
        
        if st.button("Login"):
            verification_response = sign_in(email, password)
            st.session_state.pending_token = return_token(verification_response, join=True)
            st.rerun()
                
        st.button("Forget Password", type="tertiary", on_click=change_phase, args=(1, ["navigation"]))
        
    with tabs2:
        st.subheader("New User")
        new_user = st.text_input("Email", key=f"email{st.session_state.reg_counter}")
        new_password = st.text_input("Password", key=f"Password{st.session_state.reg_counter}", type="password")
        
        if new_password:
           confirm_password = st.text_input("Confirm Password", key=f"Confrim{st.session_state.reg_counter}", type="password")
           
        if st.button("Confirm",key="confirm_registration") and new_password:
            if confirm_password:
                if confirm_password == new_password:
                    valid_pass,pass_message = password_citeria(new_password, new_user)
                    if not valid_pass:
                        st.error(pass_message)
                        time.sleep(1)
                        st.rerun()
                    else:
                        response = create_account(new_user, new_password)
                        st.session_state.pending_token = return_token(response, join=True)
                        st.success("Account Successfully Created!")
                        change_phase(1, ["reg_counter"], "+")
                        time.sleep(1)
                        st.rerun()
                    
                else:
                   st.error("Password doesn't match")
        elif st.session_state.confirm_registration and not new_password:
            st.error("Enter a password !")

if st.session_state.navigation >= 1:
    if st.button("◀"):
        change_phase(-1, ["navigation"], "+")
        st.rerun()
        
if st.session_state.navigation == 1:
    st.subheader("Get verification link from email")
    recovery_email = st.text_input("Recovery email", key="recovery_email")
    if st.button("Submit"):
       message = reset_password(recovery_email)
       st.success("check your email for verification link")
       

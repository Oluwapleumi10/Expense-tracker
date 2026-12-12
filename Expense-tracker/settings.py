import streamlit as st
from api_connect import update_user_info,get_supabase_client,sign_in,update_signin_details
from utils import button_move,change_password,reset_state,change_phase
import time

#USER_TABLE = "Users"
USER_COLUMN = "User_id"
USER_ID = st.session_state.id

def update_interphase(update_column,update_value,msg,session_state=None,refresh=True):
    update_user_info({update_column:update_value},USER_ID)
    if session_state != None:
      st.session_state[session_state] = update_value
    st.success(msg)
    time.sleep(1)
    reset_state(["settings_nav"],rerun=refresh)

#Ui function for authenticating password
def password_interphase(enter_email):
   st.subheader("Enter your password")   #<-
   check_password = st.text_input("Password",type="password")
   if st.button("Confirm",key="enter_password") and check_password:
      sign_in(enter_email,check_password)
      return True
   elif st.session_state.enter_password and not check_password:
      st.error("Enter a password")



#Settings nav for navigating the settings phase
if "settings_nav" not in st.session_state:
    st.session_state.settings_nav = {
        "phase" : 0,
        "period" : 0
}
if st.session_state.settings_nav["phase"] == 0:
   st.subheader("Settings⚙")
   #-> button move is a function designed to change the navigation phase when clicked
   button_move("Change password",1,["settings_nav","phase"])
   button_move("Change email",2,["settings_nav","phase"])
   button_move("Change username",3,["settings_nav","phase"])
   button_move("Factory_reset",4,["settings_nav","phase"])
   button_move("Change currency",5,["settings_nav","phase"])
if st.session_state.settings_nav["phase"] > 0:
   if st.button("Menu"):
     reset_state(["settings_nav"])
#Navigation phase 1 for changing password
if st.session_state.settings_nav["phase"] == 1:
   if st.session_state.settings_nav["period"] == 0:
      is_valid = password_interphase(st.session_state.email)
      if is_valid:
         st.session_state.settings_nav["period"] += 1
         st.rerun()
   if st.session_state.settings_nav["period"] == 1:
      #Run the change password function
      password_changed = change_password()
      if password_changed:
         password_response,valid = update_signin_details("password",password_changed)
         if valid:
           reset_state(["settings_nav","phase"])
         else:
            st.error(password_response)
#Navigation phase 2 for changing email
if st.session_state.settings_nav["phase"] == 2:
   if st.session_state.settings_nav["period"] == 0:
         is_valid = password_interphase(st.session_state.email) #<- Password interphase is an interphase that helps verify if the password was correct
         if is_valid:
            st.session_state.settings_nav["period"] += 1
            st.rerun()
   if st.session_state.settings_nav["period"] == 1:
      change_email = st.text_input("Change email")
      if st.button("Change",key="change_email") and change_email:
         email_response,valid = update_signin_details("email",change_email)
         if valid:
            st.success("Check your email for confirmation")
         else:
           st.error(email_response)
#Navigation phase 3 for changing display name
if st.session_state.settings_nav["phase"] == 3:
   if st.session_state.settings_nav["period"] == 0:
      st.subheader("Change display name")
      change_display_name = st.text_input("Change display name")
      if st.button("Change",key="change_display"):
         update_user_info({"Display name" : change_display_name },st.session_state.id)
         st.success("Display name change")
         time.sleep(1)
         reset_state(["settings_nav","phase"])
         
#Navigation phase 4 for reseting user data
if st.session_state.settings_nav["phase"] == 4:
   if st.session_state.settings_nav["period"] == 0:
      st.write("YOU ARE ABOUT TO RESET ALL YOUR DATA DO YOU WANT TO PROCEED")
      button_move("Okay",1,["settings_nav","period"])
   if st.session_state.settings_nav["period"] == 1:
      st.warning("ARE YOU SURE YOU WANT TO RESET ACCOUNT")
      button_move("Yes",2,["settings_nav","period"])
   if st.session_state.settings_nav["period"] == 2:
      st.subheader("Unable to reset account currently , our team is working on it")
#Navigation phase 5 , for changing currency
if st.session_state.settings_nav["phase"] == 5:
   currency_list = {"Dollar" :"$","Naira" : " ₦","Pounds" : "£","Rupees" : "₹","Cedis" : "₵ ", "CFA" : "F.CFA", "Euro" : "€"}
   currencies = currency_list.keys()
   currency_options = st.selectbox("Select currency",currencies,key="currency_options")
   currency_symbol = currency_list.get(st.session_state.currency_options)
   if st.session_state.currency != currency_symbol:
      if st.button("Save"):
         update_interphase("Currency",currency_symbol,"Currency Changed","currency")
if st.session_state.settings_nav["period"] > 0:
   st.button("Back",on_click=change_phase,args=(-1,["settings_nav","period"],"+"))

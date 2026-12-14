import streamlit as st
from api_connect import fetch_user, get_supabase_client, update_user_info, set_session, exchange_code_for_session, update_signin_details,test_set_session
from utils import set_displayname, change_password, change_phase, return_token
from streamlit_javascript import st_javascript
from urllib import parse
from streamlit_cookies_controller import CookieController
import time


def return_to_login(key):
    if st.button("Return to login",type="tertiary",key=key):
      st.session_state.pending_token = ""
      st.session_state.main_counter["attempt"] = 5
      st.rerun()

def clear_url(button_name,widget_key):
   if st.button(f"{button_name}",type="tertiary"):
      st_javascript("window.parent.history.replaceState(null,'',window.parent.location.pathname)", key=f"{widget_key}_{st.session_state.main_counter['widget_counter']}")
      change_phase(1, ["main_counter", "widget_counter"], "+")
      time.sleep(0.3)
      st.rerun()

# Initializing the pages of the app, using files
app = st.Page("app.py", title="App")
analysis = st.Page("others/Analysis.py", title="Analysis📊")
log_in = st.Page("login.py")
settings = st.Page("settings.py", title="Settings⚙")

# Create a cookie object exactly once to prevent component remounting
controller = CookieController()
if "controller" not in st.session_state:
    st.session_state.controller =  controller
# Catch token handed off from previous run and save it to the browser securely
if "pending_token" in st.session_state:
    delete = (""," ",None)
    if st.session_state.pending_token in delete:
        controller.set("saved_token",value="",max_age=0)
    else:
       controller.set("saved_token", value=st.session_state.pending_token, max_age=1382400)
    st.session_state.cookie_value = st.session_state.pending_token
    del st.session_state["pending_token"]

# A unified counter for checking attempt and creating new widget keys
if "main_counter" not in st.session_state:
   st.session_state.main_counter = {
      "widget_counter" : 0,
      "attempt" : 0
   }

if "signed_out" not in st.session_state:
    st.session_state.signed_out = False

if st.session_state.signed_out == True:
    st.session_state.main_counter["attempt"] = 5
    st.session_state.signed_out = False

get_session = get_supabase_client().auth.get_session()
if not get_session:
    raw_hash = st_javascript("await window.parent.location.hash", key=f"hash_widget_{st.session_state.main_counter['widget_counter']}")
    raw_search = st_javascript("await window.parent.location.search", key=f"query_widget_{st.session_state.main_counter['widget_counter']}")
    if raw_hash == 0 or raw_search == 0:
        st.stop()

    query_params = parse.parse_qs((raw_search or "").lstrip("?"))
    if "code" in query_params:
        exchange_code_for_session(query_params["code"][0])
        st.session_state.password_recovery = True
        st_javascript("window.parent.history.replaceState(null,'',window.parent.location.pathname)", key=f"clear_query_{st.session_state.main_counter['widget_counter']}")
        time.sleep(0.3)
        st.rerun()
        
    if raw_hash:
        key_value = raw_hash.lstrip("#")
        url_params = parse.parse_qs(key_value) 
        
        if "access_token" in url_params and "recovery" in url_params.get("type",[]):
            st.session_state.reset_password = change_password()
            if st.session_state.reset_password:
                access_key = url_params["access_token"][0]
                refresh_key = url_params["refresh_token"][0]
                verification_response = set_session(access_key, refresh_key)
                #Dont attempt to set token here , we wait till user has completed their password reset
                st_javascript("window.parent.history.replaceState(null,'',window.parent.location.pathname)", key=f"refresh_widget_{st.session_state.main_counter['widget_counter']}")
                change_phase(1, ["main_counter", "widget_counter"], "+")
                time.sleep(0.3)
                st.rerun()
            else:
                st.stop()
        elif "access_token" in url_params and "email_change" in url_params.get("type",[]):
           st.header("Your email has been successfully changed")
           clear_url("Return to page","2refresh_widget")
        else:
           st.error("Your link has expired , request for a new link")
           st.session_state.main_counter["attempt"] = 5  
           clear_url("Back to login","3refresh_widget")

    else:
        saved_cookie = None
        if not st.session_state.main_counter["attempt"] == 5:
          try:
            saved_cookie = controller.get("saved_token")
            if saved_cookie:
                access_token, refresh_token = saved_cookie.split(",")
                verification_response,valid = test_set_session(access_token, refresh_token)
                if not valid:
                    st.error(verification_response)
                    return_to_login("corrupt_cookie")
                else:
                  st.session_state.pending_token = return_token(verification_response, join=True)
                  st.rerun()
          except ValueError as v:
            value_error = getattr(v, "message", "An error occured")
            st.error(value_error)
            return_to_login("split_error")
          except TypeError:
            pass
            
        # Retained perfect logic: wait for async browser response
        if not saved_cookie and st.session_state.main_counter["attempt"] < 5 :
            with st.spinner("Loading"):
                time.sleep(0.2)
                st.session_state.main_counter["attempt"] += 1
                st.rerun()
        elif not saved_cookie and st.session_state.main_counter["attempt"] == 5 :
           log = st.navigation([log_in])
           log.run()
else:
    active_user = get_supabase_client().auth.get_user()
    user_info = fetch_user()
    if st.session_state.get("password_recovery"):
        if "reset_password" not in st.session_state:
            st.session_state.reset_password = change_password()
            if not st.session_state.reset_password:
                st.stop()

    if "reset_password" in st.session_state:
        message, updated = update_signin_details("password", st.session_state.reset_password)
        if updated:
            del st.session_state.reset_password
            st.session_state.pop("password_recovery", None)
        elif message == "New password should be different from the old password.":
            st.error("Your new password is same as  your old password")
            if st.button("OK", type="tertiary"):
                del st.session_state.reset_password
                st.session_state.pop("password_recovery", None)
                st.rerun()
            else:
                st.stop()

    # Save the cookie again whenever the tokens have changed
    if "reset_password" not in st.session_state:
        token = return_token(get_session, join=True)
        if st.session_state.get("cookie_value") != token:
            controller.set("saved_token", value=token, max_age=1382400)
            st.session_state.cookie_value = token

    if not user_info[0]["Display name"]:
        display_name = set_displayname()
        if display_name:
            update_user_info({"Display name": display_name}, active_user.user.id)
            st.rerun()
    else:
        st.session_state.email = active_user.user.email
        st.session_state.id = active_user.user.id
        st.session_state.currency = user_info[0]["Currency"]
        st.session_state.display_name = user_info[0]["Display name"]
        pages = st.navigation([app, analysis, settings])
        pages.run()

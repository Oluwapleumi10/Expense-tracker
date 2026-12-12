import time
import streamlit as st
from api_connect import get_supabase_client
import string
def format_date(date_period):
    return date_period.strftime("%B %Y")

def password_citeria(password,username=None):
    if password == username:
        valid = False
        message = "You cant use your username also as pasword"
    elif len(password) < 9 or  not any( char in password for char  in string.punctuation):
        valid = False
        message = "Password can't be lesser than 9 characters and must contain a special character"
    else:
        valid = True
        message = "Valid Password"
    return valid,message


def change_password():
     st.subheader("Change Password")
     st.warning("Password has to be more than 9 characters , less than 70 characters and contain a special character")
     attempt1 = st.text_input("Change Password",type="password")
     if attempt1:
        if len(attempt1) < 9 or len(attempt1) > 75 or  not any( char in attempt1 for char  in string.punctuation):
            st.toast("Your password doesnt meet the citeria , try again !")
            return False
        else:
            attempt2 = st.text_input("Confirm password",type="password")
            if  attempt2:
                if attempt1 == attempt2:
                    if st.button("Confirm"):
                        st.success("Valid password")
                        return attempt1
                else:
                    st.toast("Password doesnt match")
                    return False


def change_phase(step:int,target:list,by="="):
    current_level = st.session_state
    for key in target[:-1]:
        current_level = current_level[key]
    final_key = target[-1]
    if by == "=":
       current_level[final_key]= step
    elif by == "+":
        current_level[final_key] += step


def display_next(target_list):
    st.button("Next",on_click=change_phase,args=(1,[target_list[0],target_list[1]],"+"))


def next_settings(target):
    if st.button("Next"):
      st.session_state.settings_nav[target] += 1
      st.rerun()


def button_move(name,step,target):
    st.button(name,on_click=change_phase,args=(step,target),type="tertiary")


def reset_state(state_list,rerun=True):
     states = state_list
     for state in states:
        if state in st.session_state:
          del st.session_state[state]
        if rerun == True:
          st.rerun()

def arrange_category(cate,tx_type):
    income_cate = ["Salary","Allowance","Savings/Investment"]
    expense_cate = ["Food/Groceries","Housing/Utilities","Transport/Fuel","Personal care","Health/Medical",
                    "Shopping/Personal items", "Airtime/Data","Subscriptions","Academics/School","Gifts/Charity",
                    "Entertainment/Recreation","Loans/Debts","Charges"]
    if tx_type == "Initial balance":
        cate_data = ["Starting balance"]
    else:
        if tx_type == "Income":
          cate_data = income_cate + expense_cate
        else:
          cate_data = expense_cate + income_cate
        for cat in cate:
          if cat not in cate_data and cat != "Starting balance":
            cate_data.append(cat)
        cate_data.append("Add Category")
    return cate_data

def set_displayname():
    st.subheader("Create a display name")
    display_name = st.text_input("Display name")
    if st.button("Submit"):
        if display_name:
          return display_name
    else:
       st.stop()

def reset_password():
     new_password = st.text_input("Password",key="reset_password",type="password")
     if new_password:
        confirm_password = st.text_input("Confirm Password", key=f"confirm_reset",type="password")
        if st.button("Confirm"):
            if confirm_password == new_password:
               valid_pass,pass_message = password_citeria(new_password)
               if not valid_pass:
                 st.error(pass_message)
                 time.sleep(1)
                 st.rerun()
               else:
                try:
                    get_supabase_client().auth.update_user({"password" : new_password})
                    st.success("Account Successfully Created!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(getattr(e,"message","Ooops an error occured"))
            else:
                st.error("Password doesn't match")

def return_token(response,join=False):
    #response is usually a supabase object 
    if hasattr(response,"session"):
        access_token = response.session.access_token
        refresh_token = response.session.refresh_token
    else:
       access_token = response.access_token
       refresh_token = response.refresh_token
    if not join:
        token = [access_token,refresh_token]
    else:
        token = ",".join([access_token,refresh_token])
    return token


import streamlit as st
import pandas as pd
from supabase import create_client,ClientOptions
import httpx
import traceback

TRANSACTION = "Transaction_v2"
CATEGORY = "Categories"
USERS = "Users"

class SupaSafe:
    def __init__(self,target=None):
        self.query = target

    def _ensure_client(self):
        if self.query is None:
            self.query = get_supabase_client()

    def __getattr__(self, method_name):
        self._ensure_client()
        attr = getattr(self.query, method_name)

        if callable(attr):
            def ghost_messenger(*args, **kwargs):
                try:
                 result = attr(*args, **kwargs)
                except httpx.RequestError:
                    st.error("You are offline")
                    st.button("Try again", type="tertiary")
                    st.stop()
                except Exception as e:
                    message = getattr(e,"message","An error occured!")
                    st.error(message)
                    traceback.print_exc()
                    st.button("Try again", type="tertiary")
                    st.stop()
                    
                if hasattr(result,"execute"):
                   self.query = result
                   return self
                else:
                    self.query = None
                    return result
            return ghost_messenger
        else:
         return SupaSafe(attr)



def get_supabase_client():
    if "supabase_client" not in st.session_state:
        st.session_state.supabase_client = create_client(st.secrets["SUPABASE_URL"],st.secrets["SUPABASE_KEY"],options=ClientOptions(flow_type="pkce"))
    else:
        pass
    return st.session_state.supabase_client



def fetch_user():
    data = SupaSafe().table(USERS).select("*").execute().data
    return data



def fetch_tx():
    raw_data = SupaSafe().table(TRANSACTION).select("id,Date,Item,Type,Amount,Categories(Category_name),User_id").execute().data
    flat_data = pd.json_normalize(raw_data)
    flat_data = flat_data.rename(columns={"Categories.Category_name" : "Category"})
    return flat_data


def fetch_categories():
    raw_data = SupaSafe().table(CATEGORY).select("id","Category_name").execute().data
    category_data = {box["Category_name"]:box["id"] for box in raw_data}
    return category_data



def add_transaction(transaction:dict,data=None):
   SupaSafe().table(TRANSACTION).insert(transaction).execute()
   if data != None:
     if data in st.session_state:
       del st.session_state[data]


def update_user_info(update_dict:dict,user_id):
   updated = SupaSafe().table(USERS).update(update_dict).eq("User_id",user_id).execute().data
   return updated

def add_category(category:dict,data=None): #<- category is a dictionary
   new_category_id = SupaSafe().table(CATEGORY).insert(category).execute().data
   if data != None:
     if data in st.session_state:
        del st.session_state[data]
   return new_category_id[0]["id"]

def edit_transaction(edited_data=None,delete_id:dict=None,data=None):
    upsert,insert = [],[]
    if edited_data is not None and not edited_data.empty:
        upsert = edited_data.dropna(subset=["id"]).to_dict(orient="records")
        insert = edited_data[edited_data["id"].isna()].drop(columns=["id"], errors="ignore").to_dict(orient="records")
    if insert:
        SupaSafe().table(TRANSACTION).insert(insert).execute()
    if upsert:
        SupaSafe().table(TRANSACTION).upsert(upsert).execute()
    if delete_id:
        SupaSafe().table(TRANSACTION).delete().in_("id", delete_id).execute()
    if data != None:
       if data in st.session_state:
        del st.session_state[data]


def verify_password(user_email,enter_password):
    SupaSafe().auth.sign_in_with_password({"email" : user_email,"password" : enter_password})
    return True

def exchange_code_for_session(auth_code):
    response = SupaSafe().auth.exchange_code_for_session({"auth_code": auth_code})
    return response

def set_session(access_token,refresh_token):
    response = SupaSafe().auth.set_session(access_token,refresh_token)
    return response

def exchange_code_for_session(auth_code):
    response = SupaSafe().auth.exchange_code_for_session(auth_code)
    return response

def sign_in(email,password):
   response = SupaSafe().auth.sign_in_with_password({"email" : email, "password" : password})
   return response
    
def create_account(email,password):
    response = SupaSafe().auth.sign_up({"email": email,"password" : password})
    return response

def update_signin_details(update_type,value):
    try:
      response = get_supabase_client().auth.update_user({update_type:value})
      return response,True
    except Exception as e:
       message = getattr(e,"message")
       return message,False

def test_set_session(access_token,refresh_token):
   try:
    response = get_supabase_client().auth.set_session(access_token,refresh_token)
    return response,True
   except Exception as e:
      message = getattr(e,"message","Oops an error occured")
      return message,False
   

   

def  reset_password(email):
    response =  SupaSafe().auth.reset_password_for_email(email)
    return response


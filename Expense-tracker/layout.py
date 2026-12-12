import streamlit as st
from difflib import get_close_matches
from st_keyup import st_keyup
from api_connect import get_supabase_client




def change_state(state,value):
    st.session_state[state] = value
    st.session_state[f"{state}_counter"] += 1

@st.fragment
def my_search_box(label,keys,data,**kwargs):
    if f"{keys}_counter"not in st.session_state:
        st.session_state[f"{keys}_counter"] = 0
    # The Wrench: This tells the browser to pull the suggestions up, closing the gap
    keyup = st_keyup(label,st.session_state.get(keys,""),key=f"keyup_{st.session_state[f"{keys}_counter"]}",**kwargs)
    matching_list = []
    if keyup:
      uniform_data = []
      for datum in data.unique():
        datum = datum.title()
        uniform_data.append(datum)
        if keyup.title() in datum:
          matching_list.append(datum)
          close_matches = get_close_matches(keyup.title(),uniform_data,cutoff=0.7)
          matching_list.extend(close_matches)
      match_unique = list(set(matching_list))
      display_container = get_close_matches(keyup,match_unique,cutoff=1)
      pixels = len(match_unique)
      if pixels <= 3:
        height = pixels * 60
      else:
        height = 180
      if match_unique and not display_container:
        with st.container(height=height):
          for item in match_unique:
            st.button(f"{item}",type="tertiary",use_container_width=True,on_click= change_state,args=(keys,item),key=f"{item}")
    return keyup



def analysis_sidebar(switch_key):
  with st.sidebar:
    modes = st.radio("View By",["Month","Week"],key="radio")
    h2h_toggle = st.toggle("H2h mode",key=switch_key)
    st.divider()
  return modes



def show_sidebar(preserve:dict=None):
   with st.sidebar:
         st.write(f"You are logged in as {st.session_state.get("display_name","user")}")
         if st.button("Log out"):
            get_supabase_client().auth.sign_out()
            if preserve:
              #We assing the value of each key , to the key
              for k,v in preserve.items():
                 st.session_state[k] = v
              preserved = list(preserve.keys())
            else:
               preserved = []
            session_keys = list(st.session_state.keys())
            for key in session_keys: #<- how do we do this cleanly
               if key not in preserved:
                  del st.session_state[key] 
            st.rerun()
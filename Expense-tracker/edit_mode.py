import streamlit as st
import time

def column_config(category_data,types,select_date):
        
        dynamic_config = {
            "id": st.column_config.NumberColumn(
                "id",disabled=True,default=None), 
            "Date": st.column_config.DateColumn("Date",default=select_date), 
            "User_id":st.column_config.TextColumn(
                "User id",disabled=True,default=None),
            #Select box column config was used , so that users are made to pick caegory from dropdown, and set required to true so they cant use a none value
            "Category" : st.column_config.SelectboxColumn(options=category_data),
            "Type" : st.column_config.SelectboxColumn(options=types,default=types[0],required=True),
            "Amount" : st.column_config.NumberColumn(min_value=1)
        }
        return dynamic_config

def edit_data_mode(data,user_type,edited_date):
    cate_raw = st.session_state.cate_raw

    # SAFETY NET 3: Intelligent Type Restriction (Mirroring app.py)
    if user_type == "Initial balance":
        valid_types = ["Initial balance"]
        cate_data = ["Starting balance"]
    else:
        valid_types = ["Expense","Income"]
        cate_data = list(cate_raw.keys())

    # SAFETY NET 1: Fix KeyError 'id' for completely empty transactions
    if "id" not in data.columns:
        data["id"] = None
        
    old_ids = set(data["id"].dropna().to_list()) #<- taking a snap shot of ids before editing

    dynamic_config = column_config(cate_data,valid_types,edited_date)

    #for budget , dynamic config doesnt have a type
    final_edited = st.data_editor(   
        data,
        num_rows="dynamic", 
        column_config=dynamic_config,
        column_order=["Category","Type","Amount","Item","Date"],
        hide_index=True,
        key="et_editor" 
    )
    if "id" not in final_edited.columns:#<- if id doesnt not exist yet for new rows , create id with a  null value
        final_edited["id"] = None
    new_ids = set(final_edited["id"].dropna().to_list()) #<- taking a snapshot of the ids after editing
    deleted_ids = list(old_ids - new_ids)
    return final_edited,deleted_ids
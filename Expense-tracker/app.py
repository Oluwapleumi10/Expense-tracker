import streamlit as st
import pandas as pd
from api_connect import fetch_tx,fetch_categories,add_transaction,add_category,edit_transaction
from datetime import timedelta
import time
import layout
from layout import change_state,my_search_box
from edit_mode import edit_data_mode
from stylist import format_df,format_amount
import app_logic as lg
from utils import arrange_category


layout.show_sidebar({"signed_out" : True,"pending_token" : ""})

#Get user's profile and save them to session state
display_name = st.session_state.display_name
s_currency = st.session_state.currency
user_id = st.session_state.id
user_email = st.session_state.email

if "cate_raw" not in st.session_state:
    #cate_raw is a dictionary that contains category id and categories , which is universal for mapping categories and id 
    st.session_state.cate_raw =  fetch_categories()

if "df" not in st.session_state:
    st.session_state.df = fetch_tx()
    if st.session_state.df.empty:
        st.session_state.df = lg.default_file()


if st.session_state.df.empty:
    tx_types = ["Initial balance"]
    st.caption("You Need To  Record An Initial Balance Before Making Transactions")
else:
    tx_types = ["Expense" , "Income"]

st.session_state.df = lg.sort_data(st.session_state.df)
balance,_,_ = lg.calculate_balance(st.session_state.df)
balancd_metric = st.metric(label="Balance" ,value=format_amount(balance,0,s_currency), delta="balance",delta_arrow="off")

#Data entry interphase
if "tx_counter" not in st.session_state:
    st.session_state.tx_counter = 0
if "master_date" not in st.session_state:
    st.session_state.master_date = lg.get_default_time()

def date_stepper(step,date_value):
    if step == "+":
        st.session_state[date_value] += timedelta(days=1)
    elif step == "-":
          st.session_state[date_value] -= timedelta(days=1)
col_a,col_b,col_c = st.columns([1,2,1],gap="small")
with col_a:
    st.button("◀",on_click=date_stepper,args=("-","master_date"))
with col_b:
    date = st.date_input("Date",key="master_date",label_visibility="collapsed")
with col_c:
    st.button("▶",on_click=date_stepper,args=("+","master_date"))
item_key = "item_box"
cate_data = list(st.session_state.cate_raw.keys())
types = st.selectbox("Type",tx_types,key="types")
category_data = arrange_category(cate_data,types)
category = st.selectbox("Categories",category_data,key="categories")
if category == "Add Category":
    category = st.text_input("New Category",key="new_category")
item = my_search_box("Item",item_key,st.session_state.df["Item"],placeholder="Optional")
amount = st.number_input("Amount",step=100.0,key=f"tx_amount{+ st.session_state.tx_counter}")

if st.button("Add transactions"):
    if category not in cate_data:
            new_category = {"Category_name" : category,"User_id" : user_id}   
            category_id = add_category(new_category,data="cate_raw")
    else:
            category_id = st.session_state.cate_raw[category]
    transaction_data = lg.transaction_logic(date,item,amount,types,category_id,user_id)
    if transaction_data:
        add_transaction(transaction_data,data="df")
        st.success("Added!")
        st.session_state.tx_counter += 1
        change_state(item_key,"")
        time.sleep(0.8)
        st.rerun()
    else:
        st.error("Enter a valid amount")
        time.sleep(0.8)
        st.rerun()

select_date = st.session_state.master_date
daily_table,day_in,day_out = lg.split_transaction(select_date,st.session_state.df)
if "editor_switch" not in st.session_state:
    st.session_state.editor_switch = False
toggle = st.toggle("Edit mode", key="editor_switch")
if not st.session_state.editor_switch:
    col1,col2 = st.columns(2)
    with col1:
        st.subheader("Income")
        format_df(day_in[["Category","Amount"]],2,"Amount",currency=s_currency)
        money_made = day_in["Amount"].sum()
        if money_made > 0:
            st.success(f"Money In: {format_amount(money_made,0,s_currency)} ")
        else:
            st.write(f"Money In: {format_amount(money_made,0,s_currency)} ")
    with col2:
        st.subheader("Expense")
        format_df(day_out[["Category","Amount"]],2,"Amount",currency=s_currency)
        money_lost = day_out["Amount"].sum()
        if money_lost > 0:
            st.error(f"Money Out: {format_amount(money_lost,0,s_currency)} ")
        else:
            st.write(f"Money Out: {format_amount(money_lost,0,s_currency)} ")
elif st.session_state.editor_switch:
    st.caption("⚠ You're Required To Fill Up Categories , Type , Amount , Date Fields")
    edited_data,deleted_ids = edit_data_mode(daily_table,types,st.session_state.master_date)
    if st.button("Save"):
       fill_column_message = lg.fill_required_column(edited_data,["Category","Amount","Type","Date"])
       if fill_column_message:
           st.error("Fill in all required column")
           time.sleep(1)
           st.rerun()
       else:
            final_edited = lg.edit_data_logic(edited_data,user_id,st.session_state.cate_raw)
            edit_transaction(final_edited,deleted_ids,"df")#<- final_edited is a dataframe
            st.success("Saved !")
            time.sleep(0.5)
            st.rerun()



















































import pandas as pd 
from datetime import datetime
import numpy as np

def get_default_time():
   return datetime.now().date()

#To get a section of your dataframe
def get_filter_data(data,by_column,parameter):
    data = data[data[by_column] == parameter].reset_index(drop=True)
    return data

def sort_data(data,date_column="Date"):
    data[date_column] = pd.to_datetime(data[date_column],format="mixed").dt.date
    data = data.sort_values(by="Date",ascending=False).reset_index(drop=True)
    return data


#Logic created to calculate balance by substracting total expense from income 
def calculate_balance(data,type_column="Type",income_column="Income",expense_column="Expense",bal_column="Initial balance"):
    initial = data[data[type_column] == bal_column]["Amount"].sum()
    total_income = data[data[type_column] == income_column]["Amount"].sum()
    total_expense = data[data[type_column] == expense_column]["Amount"].sum()
    balance = (total_income + initial) - total_expense
    return balance,total_income,total_expense


#Create an empty file ,to be able to make calculations for users that have empty transaction
def default_file():
   file_df =  {"Date" : [],
         "Category" : [],
         "Item" : [],
         "Amount" : [],
         "Type" : [],
          "User_id" : []} 
   file_df = pd.DataFrame(file_df) 
   default_df = file_df.astype({"Item":"object","Category":"object","Type" : "object","User_id":"object"})
   return default_df 

def clean_input(input):
   if input in ["",None]:
    input = "Unspecified"
   clean = input.strip()
   return clean.title()


#Organize all the data entry points the user inputed into a dictionary
def data_clean(dates,items,amounts,typess,category,user_id):
    new_entry = {"Date" : str(dates),
        "Categories_id" : category,
         "Item" : clean_input(items),
         "Type" : typess,
         "Amount" : amounts,
         "User_id" : user_id,} 
    return new_entry



def transaction_logic(date,item,amount,types,cate_id,id):
    if amount > 0:
      transaction_data = data_clean(date,item,amount,types,cate_id,user_id=id)
      return transaction_data
    else:
       return False
    
def edit_data_logic(data,user_id,cate_dict):
   if "Category" in data.columns:
        data["Category"] = data["Category"].map(cate_dict)
        data = data.rename(columns={"Category":"Categories_id"})
   data["User_id"] = data["User_id"].fillna(user_id)
   data["Item"] = data["Item"].apply(clean_input)
   data["Date"] = data["Date"].astype(str)
   return data

def split_transaction(date,data,date_column="Date"):
    #To get the income, expense and data of a particular date or period
    filtered_data = data[data[date_column] == date].reset_index(drop=True)
    filtered_in = filtered_data[filtered_data["Type"] == "Income"].reset_index(drop=True)
    filtered_out = filtered_data[filtered_data["Type"] == "Expense"].reset_index(drop=True)
    return filtered_data,filtered_in,filtered_out


def unify_column(dataframe,column):
   df = dataframe.copy()
   df["Uniform_Item"] = df[column].str.replace(" ","").str.replace(r"s$","",regex=True).str.title()
   return df["Uniform_Item"]

#Maps the values(list) of a dictionary to the key , like an inverse...
def item_to_category(category_dic):
   item_to_cat = {}
   for cate,items_list in category_dic.items():
      for item in items_list:
        item_to_cat[item] = cate
   return item_to_cat



def get_min_max_date(data,get_stats,date_column="Date"):
   data_dates = pd.to_datetime(data[date_column],format="mixed")
   if get_stats == "min":
      stats_value = data_dates.min()
   elif get_stats == "max":
      stats_value = data_dates.max()
   else:
     raise ValueError("Must be 'min' or 'max' ")
   return stats_value



def clean_column(data,column):
   data[column].str.strip().str.title()

def fill_required_column(data,required_col:list):
   if data[required_col].isnull().any().any():
      return True
   else:
      return False
import pandas as pd
from datetime import datetime
import plotly.express as px

#A global with helps functions navigate labels
GRAPH_INFO = {
            "Income" : {"color" :"green","y":"Income", "x":"Total Amount","Month_title":"Monthly Income",
                        "Week_title":"Weekly Income","message":"earning","message2":"Income"},
            "Expense" : {"color":"red","y":"Expenses","x":"Total Amount","Month_title":"Monthly Expenses",
                        "Week_title":"Weekly Expenses","message":"spending","message2":"Expense"}
            }


def simple_date(date,mode):
    if mode == "Week":
        start_format = date.start_time.strftime("%d-%b")
        end_format = date.end_time.strftime("%d-%b")
        return f"{start_format}/{end_format}"
    elif mode == "Month":
        simple = date.strftime("%b %Y")
        return simple

def merge_column(data,columnss,name):
    column_a = columnss[0]
    column_b = columnss[1]
    data[name] = data[column_a].combine_first(data[column_b])
    data.drop(columns=[column_a,column_b],inplace=True)

def analysis_column(row):
        difference = None
        if row["Type"] == "Income":
            difference =  row["Amount_y"] - row["Amount_x"]
        elif row["Type"] == "Expense":
            difference = row["Amount_x"] - row["Amount_y"]
        return difference







#create a dynamic date formatter for both month and weeks
def format_multi(date,mode,no_year=False):
    if mode == "Month":
     return date.strftime("%B %Y")
    elif mode == "Week":
      if no_year == False:
        start_date = date.start_time.strftime("%d %b")
        end_date = date.end_time.strftime("%d %b %Y")
      else:
        start_date = date.start_time.strftime("%d %b")
        end_date = date.end_time.strftime("%d %b") 
    return f"{start_date} - {end_date}"

#Date formatter for specifically months
def format_date(date):
    return date.strftime("%B %Y")
#Date formatter for specifically Weeks    
def format_week(week_period,no_year=False):
    if no_year == False:
        start_date = week_period.start_time.strftime("%d %b %Y")
        end_date = week_period.end_time.strftime("%d %b %Y")
    else:
        start_date = week_period.start_time.strftime("%d %b")
        end_date = week_period.end_time.strftime("%d %b") 
    return f"{start_date} - {end_date}"

def graph_type(data,option,mode,g_type,user_choice=None):
   graph = GRAPH_INFO.get(g_type)
   graph_options = option
   if graph_options == "bar chart":
        category_grouped_data = data.groupby("Category")["Amount"].sum()
        category_grouped_data = category_grouped_data.reset_index()
        if mode == "Week":
            title_val = graph["Week_title"]
        elif mode == "Month":
            title_val = graph["Month_title"]
        sample = category_grouped_data
        fig = px.bar(sample,x="Amount", y="Category", orientation="h",hover_data={"Category" :False}, title=title_val, color_discrete_sequence=[graph["color"]])
        fig.update_yaxes(categoryorder="total ascending")
   elif graph_options == "donut chart":
        category_grouped_data = data.groupby("Category")["Amount"].sum()
        sorted_data = category_grouped_data.sort_values(ascending=False)
        top5 = sorted_data[0:5]
        the_rest = sorted_data[5: ].sum()
        if the_rest > 0:
             others = pd.Series([the_rest],index=["The rest"])
             donut_data = pd.concat([top5,others])
        else:
             donut_data = top5
        if mode == "Week":
             title_val = f"Top {graph["Week_title"]}"
        elif mode == "Month":
             title_val = f"Top {graph["Month_title"]}"
        sample = donut_data
        values_val = donut_data.values
        name_val = donut_data.index
        fig = px.pie(sample,names=name_val , values=values_val , title=title_val , hole=0.5)
   elif graph_options == "time series":
        series_data = data.copy()#<- created a copy of the original data, changes won't affect the original
        if mode == "Week":
            series_data = series_data.groupby("Date")["Amount"].sum().reset_index()
            series_data["Date"] = pd.to_datetime(series_data["Date"]).dt.strftime("%a %d %b")
            x_val = "Date"
        elif mode == "Month":
             series_data["Week"] = series_data["Date"].dt.to_period("W") #<-
             series_data = series_data.groupby("Week")["Amount"].sum().reset_index()
             series_data["Days interval"] = series_data["Week"].apply(format_week,no_year=True)
             x_val = "Days interval"
        y_val = "Amount"
        title_val = f"{mode}ly trend"
        fig = px.line(series_data , x=x_val, y=y_val , title=title_val , markers=True)
   elif graph_options == "multiple bar chart":
        if user_choice == "All categories":
             cate_data = data.groupby("Category")["Amount"].sum().reset_index()
             y_val = "Category"
             x_val = "Amount"
             title_val = f"{user_choice} Analysis"
             fig = px.bar(cate_data,x=x_val,y=y_val,title=title_val,color_discrete_sequence=[graph["color"]])
        else:
             user_data = data[data["Category"] == user_choice]
             cate_data = user_data.groupby("Item")["Amount"].sum().reset_index()
             y_val = cate_data["Item"]
             x_val = cate_data["Amount"]
             title_val = f"{user_choice} Analysis"
             fig = px.bar(cate_data,x=x_val,y=y_val,title=title_val,color_discrete_sequence=[graph["color"]])
   return fig

def metric_logic(data,opt,mode,joined_date ,amount_column="Amount",category_column="Category"):
    if data.empty:
       return 0,0,[]
    current_date = datetime.now()

    if mode == "Week":
       frequency = "W"
       joined_day = joined_date.isoweekday()
       current_day = current_date.isoweekday()
       end_day = 7
    elif mode == "Month":
       frequency = "M"
       joined_day = joined_date.day
       current_day = current_date.day
       end_day = pd.Period(opt).days_in_month

    current_period = pd.Period(current_date,freq=frequency)
    joined_period = pd.Period(joined_date,freq=frequency)    
    if opt == joined_period:
          if joined_period == current_period:
               days_amount = (current_day-joined_day ) + 1
          else: 
               days_amount = (end_day - joined_day) + 1        
    elif opt == current_period:
          days_amount = current_day
    else:
          days_amount = end_day
    total_amount = data[amount_column].sum()
    average_amount = round(total_amount/days_amount)
    frequent_categories = data[category_column].value_counts()
    return total_amount,average_amount,frequent_categories

def rename_duplicates(data):
     grouped_data = data.groupby(["Type","Category"])["Amount"].sum().reset_index()
     duplicated_data = grouped_data.duplicated(subset="Category")    
     grouped_data.loc[duplicated_data,"Category"] = grouped_data["Category"]+"(" + grouped_data["Type"]+")"
     return grouped_data


def min_max_date(data,date_column,period:list):
    if len(period) > 0:
       option = [min(period),max(period)]
       data_a = data[data[date_column] == option[0]]
       data_a = data_a[data_a["Type"].isin(["Income","Expense"])]
       data_b = data[data[date_column] == option[1]]
       data_b = data_b[data_b["Type"].isin(["Income","Expense"])]
       return data_a,data_b,option

def all_categories(data,category_column="Category"):
     unique_categories = data[category_column].unique()
     all_categories = ["All categories"] + list(unique_categories)
     return all_categories

def income_vs_expense(data:list,periods:list,date_mode,date_column):
     baseline = simple_date(periods[0],mode=date_mode)
     subject = simple_date(periods[1],mode=date_mode)
     types_a = data[0].groupby("Type")["Amount"].sum().reset_index()
     types_b = data[1].groupby("Type")["Amount"].sum().reset_index()
     types_a[date_column] = baseline
     types_b[date_column] = subject
     overview_data = pd.concat([types_a,types_b],ignore_index=True)
     return overview_data,subject,baseline



def merge_periods(data:list):
     data_a,data_b = data[0],data[1]
     grouped_a = rename_duplicates(data_a)
     grouped_b = rename_duplicates(data_b)
     merged_period = pd.merge(grouped_a,grouped_b,how="outer",on="Category")
     merge_column(merged_period,["Type_x","Type_y"],"Type")
     merged_period = merged_period.fillna({"Amount_x" : 0,"Amount_y" : 0})
     merged_period["Analysis"] = merged_period.apply(analysis_column,axis=1)
     return merged_period

def get_available_periods(data,mode,date_column="Date"):
   if mode == "Week":
       period = "W"
       box_name = "Select week"
   else:
       period = "M"
       box_name = "Select month"
   available_dates = data[date_column].dt.to_period(period).unique()
   return available_dates,box_name


#Check the timeline of a date or period
def check_timeline(date,frequency="W"):
    #Date is allowed to be date object 
    period = pd.Period(date,freq=frequency)
    current_timeline = pd.Period(datetime.now().date(),freq=frequency)
    if period == current_timeline:
       return "Present"
    elif period < current_timeline:
       return "Past"
    else:
       return "Future"

#Generates all dates in a particular period
def dates_in_period(date,date_frequency="W",get="D"):
   period = pd.Period(date,freq=date_frequency)
   timeline = check_timeline(date=period,frequency=date_frequency)
   starting_date = period.start_time.date()
   if timeline == "Present":
      ending_date = datetime.now().date()
   else:
      ending_date = period.end_time.date()
   date_range = pd.period_range(starting_date,ending_date,freq=get)
   return date_range

def get_series_data(data,data_period,mode,date_column : str ="Date",amount_column : str ="Amount"):
     time_data = data[[date_column,amount_column]]
     if mode == "Week":
       times_date = pd.DataFrame({date_column : dates_in_period(data_period,date_frequency="W",get="D")})
     elif mode == "Month":
       times_date = pd.DataFrame({date_column : dates_in_period(data_period,date_frequency="M",get="D")})
     times_date[date_column] = times_date[date_column].dt.to_timestamp()
     time_series_data = pd.merge(times_date,time_data,how="left",on=date_column)
     time_series_data = time_series_data.fillna(0)
     return time_series_data




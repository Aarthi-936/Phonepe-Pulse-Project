import os
import json
import pandas as pd
import mysql.connector
import streamlit as st
import plotly.express as px

# -----------------------------
# Section 1: Flatten Transactions
# -----------------------------
def trans_data(data, year, quarter, state=None):
    t_data = []
    if data['data']['transactionData'] is None:
        return pd.DataFrame()
    
    for i in data['data']['transactionData']:
        for j in i['paymentInstruments']:
            row = {
                'transaction_name': i.get('name'),
                'payment_type': j.get('type'),
                'transaction_count': j.get('count', 0),
                'transaction_amount': j.get('amount', 0),
                'from_timestamp': data['data'].get('from'),
                'to_timestamp': data['data'].get('to'),
                'year': year,
                'quarter': quarter,
                'state': state
            }
            t_data.append(row)
    return pd.DataFrame(t_data)

# -----------------------------
# Section 2: Flatten Users
# -----------------------------
def user_data(data, year, quarter, state=None):
    u_data = []
    if data['data']['usersByDevice'] is None:
        return pd.DataFrame()
    
    for i in data['data']['usersByDevice']:
        row = {
            'mobile_brand': i.get('brand'),
            'mobile_count': i.get('count', 0),
            'battery_percent': i.get('percentage', 0),
            'year': year,
            'quarter': quarter,
            'state': state
        }
        u_data.append(row)
    return pd.DataFrame(u_data)

# -----------------------------
# Section 3: Flatten Insurance
# -----------------------------
def insu_data(data, year, quarter, state=None):
    i_data = []
    if data['data']['transactionData'] is None:
        return pd.DataFrame()
    
    for i in data['data']['transactionData']:
        for j in i['paymentInstruments']:
            row = {
                'payment_type': j.get('type'),
                'insurance_count': j.get('count', 0),
                'insurance_amount': j.get('amount', 0),
                'from_count': data['data'].get('from'),
                'to_count': data['data'].get('to'),
                'year': year,
                'quarter': quarter,
                'state': state
            }
            i_data.append(row)
    return pd.DataFrame(i_data)

# -----------------------------
# Section 4: MySQL Connection & Insertion
# -----------------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="aarthi",
        database="phonepe_pulse",
        port=3306
    )

def insert_into_mysql(df, table_name):
    if df.empty:
        print(f"No data found for {table_name}, skipping insertion.")
        return
    
    conn = get_connection()
    cursor = conn.cursor()

    # Create table & define column order
    if table_name == "transactions":
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions(
                transaction_name VARCHAR(200),
                payment_type VARCHAR(150),
                transaction_count BIGINT,
                transaction_amount FLOAT,
                from_timestamp BIGINT,
                to_timestamp BIGINT,
                year INT,
                quarter INT,
                state VARCHAR(200)
            );
        """)
        columns = ['transaction_name','payment_type','transaction_count','transaction_amount',
                   'from_timestamp','to_timestamp','year','quarter','state']
    elif table_name == "users":
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
                mobile_brand VARCHAR(100),
                mobile_count BIGINT,
                battery_percent FLOAT,
                year INT,
                quarter INT,
                state VARCHAR(200)
            );
        """)
        columns = ['mobile_brand','mobile_count','battery_percent','year','quarter','state']
    elif table_name == "insurance":
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS insurance(
                payment_type VARCHAR(200),
                insurance_count FLOAT,
                insurance_amount FLOAT,
                from_count BIGINT,
                to_count BIGINT,
                year INT,
                quarter INT,
                state VARCHAR(200)
            );
        """)
        columns = ['payment_type','insurance_count','insurance_amount','from_count','to_count',
                   'year','quarter','state']

    insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({', '.join(['%s']*len(columns))})"

    for _, row in df.iterrows():
        cursor.execute(insert_query, tuple(row[col] for col in columns))

    conn.commit()
    conn.close()
    print(f"{table_name} table created & data inserted successfully!")

# -----------------------------
# Section 5: Load JSON Data
# -----------------------------

@st.cache_data
def cached_load_json_data(_data_function, country_folder, state_folder):
    all_data = []

    # Country-level JSON
    for year in os.listdir(country_folder):
        year_path = os.path.join(country_folder, year)
        if not os.path.isdir(year_path):
            continue
        for file in os.listdir(year_path):
            if file.endswith(".json"):
                file_path = os.path.join(year_path, file)
                quarter = int(file.split(".")[0])
                with open(file_path, encoding='utf-8') as f:
                    data = json.load(f)
                    df = _data_function(data, int(year), quarter, state=None)
                    all_data.append(df)

    # State-level JSON
    for state_name in os.listdir(state_folder):
        state_path = os.path.join(state_folder, state_name)
        if not os.path.isdir(state_path):
            continue
        for year in os.listdir(state_path):
            year_path = os.path.join(state_path, year)
            if not os.path.isdir(year_path):
                continue
            for file in os.listdir(year_path):
                if file.endswith(".json"):
                    file_path = os.path.join(year_path, file)
                    quarter = int(file.split(".")[0])
                    with open(file_path, encoding='utf-8') as f:
                        data = json.load(f)
                        df = _data_function(data, int(year), quarter, state_name)
                        all_data.append(df)

    return pd.concat(all_data, ignore_index=True) if all_data else pd.DataFrame()


# -----------------------------
# Section 6: Main Execution
# -----------------------------
if __name__ == "__main__":
    # Paths
    trans_country = r"C:\Users\aanand\OneDrive\Desktop\Projects\Capstone - 2\pulse\data\aggregated\transaction\country\india"
    trans_state   = r"C:\Users\aanand\OneDrive\Desktop\Projects\Capstone - 2\pulse\data\aggregated\transaction\country\india\state"

    user_country = r"C:\Users\aanand\OneDrive\Desktop\Projects\Capstone - 2\pulse\data\aggregated\user\country\india"
    user_state   = r"C:\Users\aanand\OneDrive\Desktop\Projects\Capstone - 2\pulse\data\aggregated\user\country\india\state"

    insu_country = r"C:\Users\aanand\OneDrive\Desktop\Projects\Capstone - 2\pulse\data\aggregated\insurance\country\india"
    insu_state   = r"C:\Users\aanand\OneDrive\Desktop\Projects\Capstone - 2\pulse\data\aggregated\insurance\country\india\state"

    # -----------------------------
    # Load JSON Data (cached for faster performance)
    # -----------------------------
    df_transactions = cached_load_json_data(trans_data, trans_country, trans_state)
    df_users        = cached_load_json_data(user_data, user_country, user_state)
    df_insurance    = cached_load_json_data(insu_data, insu_country, insu_state)

    # Insert into MySQL
    insert_into_mysql(df_transactions, "transactions")
    insert_into_mysql(df_users, "users")
    insert_into_mysql(df_insurance, "insurance")

# -----------------------------
# Streamlit Dashboard
# -----------------------------
st.set_page_config(page_title="Phonepe Pulse Data Visualization",
                   layout='wide')

st.title("Phonepe Pulse Data Visualization Dashboard")

def get_connection():
    return mysql.connector.connect(
       host="localhost",
       user="root",
       password="aarthi",
       database="phonepe_pulse",
       port="3306", 
    )

conn = get_connection()
cursor = conn.cursor()

# 1. Table Dropdown
def tables():
    select_table = st.sidebar.selectbox(
        "Select Table",
        ["transactions", "users", "insurance"],
        key="dropdown_table"
    )
    return select_table

table_name = tables()

if table_name == "transactions":
    cursor.execute("SELECT * FROM transactions")
elif table_name == "users":
    cursor.execute("SELECT * FROM users")
else:
    cursor.execute("SELECT * FROM insurance")
    
data = cursor.fetchall()
columns = [col[0] for col in cursor.description]
df = pd.DataFrame(data, columns=columns)
st.subheader(f"Table: {table_name.capitalize()}")
st.dataframe(df)

# 2. State Dropdown
if table_name == "transactions":
    df_table = df_transactions
elif table_name == "users":
    df_table = df_users
else:
    df_table = df_insurance

state_options = df_table['state'].fillna("Country Level").unique()
def state():
    select_state = st.sidebar.selectbox(
        "Select State",
        state_options,
        key="dropdown_state"
    )
    return select_state

selected_state = state()
if selected_state == "Country Level":
    filtered_df = df_table[df_table['state'].isna()]
else:
    filtered_df = df_table[df_table['state'] == selected_state]
st.subheader(f"State: {selected_state.capitalize()}")
st.dataframe(filtered_df)

# 3. Year Slider
filtered_df['year'] = filtered_df['year'].astype(int)
min_year = int(filtered_df['year'].min())
max_year = int(filtered_df['year'].max())
selected_year_range = st.sidebar.slider(
                        "Select Year Range",
                         min_value=min_year,
                         max_value=max_year,
                         value=(min_year, max_year)
)
filtered_df = filtered_df[(filtered_df['year'] >= selected_year_range[0]) &
                          (filtered_df['year'] <= selected_year_range[1])]
st.subheader(f"Year: {selected_year_range}")
st.dataframe(filtered_df)

# 4. Quarter Dropdown
quarter_options = filtered_df['quarter'].unique()
selected_quarter = st.sidebar.selectbox(
            "Select Quarter",
            quarter_options
)
filtered_df = filtered_df[filtered_df['quarter'] == selected_quarter]
st.subheader(f"Quarter: {selected_quarter}")
st.dataframe(filtered_df)

# 5. Chart Color Selector
color_options = ["Blue", "Red", "Green", "Orange", "Purple"]
selected_color = st.sidebar.selectbox(
    "Select Chart Color",
    color_options,
    key="dropdown_chart_color"
)

# Map selection to actual color codes for Plotly
color_map = {
    "Blue": "royalblue",
    "Red": "crimson",
    "Green": "green",
    "Orange": "orange",
    "Purple": "purple"
}

chart_color = color_map[selected_color]

# 6. Transaction Type Dropdown + Chart

if table_name == "transactions":
    st.subheader("Transaction Type Analysis")

    # Transaction type dropdown
    txn_options = filtered_df['transaction_name'].unique()
    selected_txn = st.sidebar.selectbox(
        "Select Transaction Type",
        txn_options,
        key="dropdown_txn_type"
    )

    # Filter for selected transaction type
    txn_df = filtered_df[filtered_df['transaction_name'] == selected_txn]

    # Aggregate year-wise
    chart_df = txn_df.groupby("year", as_index=False)["transaction_amount"].sum()

    st.subheader(f"{selected_txn} – Transaction Amount by Year")

    # Plotly Bar Chart
    fig = px.bar(
        chart_df,
        x="year",
        y="transaction_amount",
        title=f"{selected_txn} – Transaction Amount by Year",
        labels={"year": "Year", "transaction_amount": "Transaction Amount"},
        color_discrete_sequence=[chart_color],
        text="transaction_amount"  # shows values on bars
    )
    fig.update_traces(textposition="outside")  # position values outside the bars
    fig.update_layout(xaxis=dict(dtick=1))  # ensure all years are shown properly

    st.plotly_chart(fig, use_container_width=True)


# 7. Metric Selector (transactions)
if table_name == "transactions":
    txn_df = filtered_df[filtered_df['transaction_name'] == selected_txn]
    metric = st.sidebar.selectbox(
        "Select Metric",
        ["Transaction Count", "Transaction Amount"],
        key="dropdown_metric"
    )
    metric_column = "transaction_count" if metric == "Transaction Count" else "transaction_amount"
    y_label = metric_column.replace("_", " ").capitalize()
    chart_df = txn_df.groupby("year", as_index=False)[metric_column].sum().sort_values("year")
    fig = px.line(
        chart_df,
        x="year",
        y=metric_column,
        markers=True,
        title=f"{selected_txn} - {metric} (Year-wise)",
        labels={"year": "Year", metric_column: y_label},
        color_discrete_sequence=[chart_color]
    )
    st.plotly_chart(fig, use_container_width=True)

# 8. Top N Selector (users)
if table_name == "users":
    top_n_options = [5, 10, 15]
    top_n = st.sidebar.selectbox(
        "Select Top N Mobile Brands by Count",
        top_n_options,
        index=0,
        key="dropdown_top_n_brands"
    )
    agg_df = filtered_df.groupby("mobile_brand", as_index=False)["mobile_count"].sum()
    top_n_df = agg_df.sort_values("mobile_count", ascending=False).head(top_n)
    fig_pie = px.pie(top_n_df, names="mobile_brand", values="mobile_count", title=f"Top {top_n} Mobile Brands")
    st.plotly_chart(fig_pie, use_container_width=True)

# 9. Visualization Type (Insurance)
if table_name == "insurance":
    # Visualization options
    vis_options = ["Bar chart", "Line chart", "Geo map"]
    selected_vis = st.sidebar.selectbox(
        "Select Visualization Type",
        vis_options,
        key="dropdown_vis_insurance"
    )

    # ---------------------
    # Bar chart & Geo map need state-wise aggregation
    # ---------------------
    if selected_vis in ["Bar chart", "Geo map"]:
        chart_data = filtered_df.groupby("state")[["insurance_count", "insurance_amount"]].sum().reset_index()
        y_col = "insurance_count"

    # ---------------------
    # Bar Chart
    # ---------------------
    if selected_vis == "Bar chart":
        fig = px.bar(
            chart_data,
            x="state",
            y=y_col,
            title=f"Insurance Table - {selected_vis} (State-wise)",
            color_discrete_sequence=[chart_color]  # respects dropdown color
        )
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------
    # Line Chart
    # ---------------------
    elif selected_vis == "Line chart":
        # Year-wise aggregation
        chart_data_line = filtered_df.groupby("year")[["insurance_count", "insurance_amount"]].sum().reset_index()
        y_col = "insurance_count"

        fig = px.line(
            chart_data_line,
            x="year",
            y=y_col,
            markers=True,
            title=f"Insurance Table - {selected_vis} (Year-wise)",
            color_discrete_sequence=[chart_color]  # respects dropdown color
        )
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------
    # Geo Map
    # ---------------------
    elif selected_vis == "Geo map":
        chart_data_geo = chart_data[chart_data['state'].notna()]
        if not chart_data_geo.empty:
            # Create a continuous color scale using selected chart color
            custom_scale = [[0, chart_color], [1, chart_color]]

            fig = px.choropleth(
                chart_data_geo,
                geojson="https://raw.githubusercontent.com/plotly/datasets/master/india_states.geojson",
                locations="state",
                featureidkey="properties.ST_NM",
                color=y_col,
                title=f"Insurance Table - {selected_vis} (State-wise)",
                color_continuous_scale=custom_scale
            )
            fig.update_geos(fitbounds="locations", visible=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Geo map requires state-level data")


# 10. Value Type Selector (Users table)
if table_name == "users":
    value_type_options = ["Count", "Amount"]
    selected_value_type = st.sidebar.selectbox(
        "Select Value Type",
        value_type_options,
        key="dropdown_value_type"
    )

    # Map to actual column
    if selected_value_type == "Count":
        y_col = "mobile_count"
        y_label = "Mobile Count"
    else:
        y_col = "battery_percent"
        y_label = "Battery %"

    # Aggregate by mobile_brand for visualization
    chart_data = filtered_df.groupby("mobile_brand", as_index=False)[y_col].sum().sort_values(y_col, ascending=False)

    # Plot bar chart by default
    fig = px.bar(
        chart_data,
        x="mobile_brand",
        y=y_col,
        title=f"Users Table - {selected_value_type} by Mobile Brand",
        labels={y_col: y_label, "mobile_brand": "Mobile Brand"},
        color_discrete_sequence=[chart_color]
    )
    st.plotly_chart(fig, use_container_width=True)
# PhonePe Pulse Data Visualization Dashboard

![Project Badge](https://img.shields.io/badge/Status-Completed-brightgreen)

## Project Overview
A user-friendly dashboard to explore and visualize **PhonePe Pulse** data using **Streamlit** and **Plotly**.  
The project extracts large-scale financial and user metrics data from PhonePe's GitHub repository, processes it, stores it in a MySQL database, and provides interactive visualizations.

---

## Technologies Used
- **Python** – Data processing and scripting
- **Pandas** – Data cleaning and manipulation
- **MySQL** – Database storage and retrieval
- **mysql-connector-python** – Connect Python with MySQL
- **Streamlit** – Interactive dashboard creation
- **Plotly** – Visualizations including Bar, Line, Pie, and Geo maps

---

## Domain
Fintech

---

## Problem Statement
PhonePe Pulse provides transactional and user metrics across India.  
The goal of this project is to:  

1. Extract data from PhonePe Pulse GitHub repository.  
2. Transform and clean the data into structured format.  
3. Store the processed data in MySQL for efficient retrieval.  
4. Build an **interactive dashboard** for visual exploration of metrics.  
5. Provide multiple dropdown options to analyze different facts and figures.  

---

## Approach

### 1. Data Extraction
- Clone the PhonePe Pulse GitHub repository.
- Fetch country-level and state-level JSON files for **transactions, users, and insurance**.

### 2. Data Transformation
- Flatten nested JSON using Python functions (`trans_data`, `user_data`, `insu_data`).
- Handle missing values and aggregate data for analysis.

### 3. Database Storage
- Connect Python with MySQL using `mysql-connector-python`.
- Create tables for **transactions**, **users**, and **insurance**.
- Insert transformed data into respective tables.

### 4. Dashboard Creation
- Use **Streamlit** to create a sidebar-driven interactive UI.
- Use **Plotly** for visualizations:
  - Bar charts
  - Line charts
  - Pie charts
  - Geo maps for state-wise insights

### 5. Interactive Features
- **Table selector:** Transactions, Users, Insurance  
- **State selector:** Filter by country-level or specific state  
- **Year slider:** Filter by year range  
- **Quarter dropdown:** Filter by quarter  
- **Chart color selector**  
- **Transaction type & metric selection**  
- **Top N mobile brands visualization**  
- **Insurance visualization type selector** (Bar, Line, Geo)  
- **Users value type selector** (Count, Battery %)

### 6. Deployment
- Tested locally on Streamlit.
- Designed for **user-friendly, efficient, and secure access**.

---

## Dataset
- [PhonePe Pulse GitHub Repository](https://github.com/PhonePe/pulse)  
- Includes **transaction, user, and insurance data** across multiple years and states in India.

---

## Results
- A **dynamic dashboard** providing insights into PhonePe Pulse data.
- Users can interactively filter by **state, year, quarter, transaction type, metrics, and visualization type**.
- Geo maps display **state-level insurance metrics**.
- Pie charts show **top mobile brands** by user count.

---

## Learning Outcomes
- Data extraction and processing from GitHub.
- Relational database storage and retrieval using MySQL.
- Creating **interactive dashboards** using Streamlit and Plotly.
- Geo visualizations for Indian states.
- Dynamic, user-driven data analysis.

---

## How to Run
1. Clone this repository:
   ```bash
   git clone <your-repo-url>


Install dependencies:

pip install -r requirements.txt


Run the Streamlit app:

streamlit run app.py


Use the sidebar to explore different metrics and visualizations.

Folder Structure
PhonePe-Dashboard/
│
├── data/                  # JSON files from PhonePe Pulse
│   ├── aggregated/
│   │   ├── transaction/
│   │   ├── user/
│   │   └── insurance/
│
├── app.py                 # Main Streamlit application
├── README.md
├── requirements.txt       # Python dependencies
└── images/                # Screenshots or demo images



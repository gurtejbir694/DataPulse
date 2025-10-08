import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

def get_db_engine():
    db_url = "postgresql://host:241536@localhost:5432/dataops"
    return create_engine(db_url)

def fetch_log_data():
    engine = get_db_engine()
    query = """
    SELECT machine_code, status, check_date, check_time, last_check_date, last_check_time, check_timestamp
    FROM machine.machine_status_log
    WHERE check_date >= %s
    ORDER BY check_date, check_time
    """
    start_date = (datetime.now() - timedelta(days=7)).date()
    df = pd.read_sql(query, engine, params=(start_date,))
    if not df.empty:
        df['machine_code'] = df['machine_code'].astype(str)
        df['check_timestamp'] = pd.to_datetime(df['check_timestamp'])
        df['last_check_timestamp'] = pd.to_datetime(df['last_check_date'].astype(str) + ' ' + df['last_check_time'].astype(str))
        df['downtime_duration'] = df['check_timestamp'] - df['last_check_timestamp']
    return df

def fetch_status_data():
    engine = get_db_engine()
    query = """
    SELECT status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, check_timestamp
    FROM machine.status
    WHERE check_timestamp >= %s
    ORDER BY check_timestamp
    """
    start_date = datetime.now() - timedelta(days=7)
    df = pd.read_sql(query, engine, params=(start_date,))
    if not df.empty:
        df['machine_code'] = df['machine_code'].astype(str)
        df['tag_record_time'] = pd.to_datetime(df['tag_record_time'])
    return df

def plot_non_responsive_all_machine_chart(df):
    if df.empty:
        st.warning("No non-responsive data available for the chart.")
        return

    color_shades = [
        "#DFFF00", "#FFBF00", "#FF7F50", "#DE3163", "#9FE2BF",
        "#40E0D0", "#6495ED", "#CCCCFF", "#1cedb1", "#FFFFFF"
    ]
    machines = sorted(df['machine_code'].astype(str).unique())
    color_map = {machine: color_shades[i % len(color_shades)] for i, machine in enumerate(machines)}

    df['check_time_dt'] = pd.to_datetime(df['check_time'], format='%H:%M:%S.%f')

    fig = px.line(
        df,
        x="check_date",
        y="check_time_dt",
        color="machine_code",
        title="Non-Responsive Machines: Time of Day vs. Date (All Machines)",
        color_discrete_map=color_map
    )
    fig.update_yaxes(title="Time of Day (Non-Responsive Detection)", tickformat="%H:%M:%S", gridcolor="LightGray")
    fig.update_xaxes(title="Date", tickangle=45, tickformat="%Y-%m-%d", gridcolor="LightGray")
    fig.update_layout(showlegend=True, hovermode="x unified")

    st.plotly_chart(fig, use_container_width=True)

def plot_non_responsive_machine_wise_chart(df):
    if df.empty:
        st.warning("No non-responsive data available for the chart.")
        return

    machines = sorted(df['machine_code'].astype(str).unique())
    selected_machine = st.selectbox("Select Machine", machines)

    filtered_df = df[df['machine_code'] == selected_machine].copy()

    if filtered_df.empty:
        st.info(f"No non-responsive records found for machine {selected_machine}.")
        return

    filtered_df['check_time_dt'] = pd.to_datetime(filtered_df['check_time'], format='%H:%M:%S.%f')

    fig = px.line(
        filtered_df,
        x="check_date",
        y="check_time_dt",
        title=f"Non-Responsive Times for Machine {selected_machine} (Last 7 Days)",
        markers=True
    )
    fig.update_yaxes(title="Time of Day (Non-Responsive Detection)", tickformat="%H:%M:%S", gridcolor="LightGray")
    fig.update_xaxes(title="Date", tickangle=45, tickformat="%Y-%m-%d", gridcolor="LightGray")
    fig.update_layout(hovermode="x unified")

    st.plotly_chart(fig, use_container_width=True)

def plot_non_responsive_count(df):
    if df.empty:
        st.warning("No non-responsive data available for counts.")
        return
    count_per_day = df.groupby('check_date').size().reset_index(name='count')
    count_per_day['check_date'] = pd.to_datetime(count_per_day['check_date']).dt.strftime('%Y-%m-%d')
    count_per_day = count_per_day.sort_values('check_date')
    fig = px.bar(
        count_per_day,
        x="check_date",
        y="count",
        title="Non-Responsive Machines Per Day",
        color_discrete_sequence=["#CCCCFF"]
    )
    fig.update_xaxes(title="Date", tickangle=45, tickformat="%Y-%m-%d")
    fig.update_yaxes(title="Count", gridcolor="LightGray")
    fig.update_layout(title_x=0.5, font=dict(size=12))
    st.plotly_chart(fig, use_container_width=True)

def display_anomalies(df):
    if df.empty:
        st.warning("No anomalies found in machine.status for the last 7 days.")
        return

    st.subheader("Data Quality Anomalies (Last 7 Days)")

    df = df.sort_values(by="tag_record_time", ascending=False)

    machines = sorted(df['machine_code'].astype(str).unique())
    selected_machine = st.selectbox("Filter by Machine", ["All"] + machines)

    min_date = df['tag_record_time'].min().date()
    max_date = df['tag_record_time'].max().date()
    selected_date = st.date_input("Filter by Date", min_value=min_date, max_value=max_date)

    filtered_df = df.copy()

    if selected_machine != "All":
        filtered_df = filtered_df[filtered_df['machine_code'] == selected_machine]

    if selected_date:
        filtered_df = filtered_df[
            filtered_df['tag_record_time'].dt.date == selected_date
        ]

    st.dataframe(
        filtered_df[
            ["status", "machine_code", "tag_name", "tag_value", "tag_record_time", "anomaly_location", "check_timestamp"]
        ],
        use_container_width=True
    )

    st.subheader("Anomaly Type Frequency per Machine (Filtered by Date)")
    df['date'] = df['tag_record_time'].dt.date
    filtered_anomaly_df = df[df['date'] == selected_date]

    agg_df = (
        filtered_anomaly_df
        .groupby(['machine_code', 'status'])
        .size()
        .reset_index(name='count')
    )

    fig3 = px.bar(
        agg_df,
        x="machine_code",
        y="count",
        color="status",
        barmode="group",
        title="Anomaly Frequency per Machine by Type"
    )
    st.plotly_chart(fig3, use_container_width=True)

def main():
    st.set_page_config(page_title="Non-Responsive Machine Dashboard", layout="wide")
    st.title("Non-Responsive Machine Dashboard")

    df_log = fetch_log_data()
    df_status = fetch_status_data()

    if df_log.empty and df_status.empty:
        st.warning("No data available in machine_status_log or machine.status for the last 7 days.")
    else:
        if not df_log.empty:
            view_option = st.radio(
                "View Options",
                ["All Machines", "Individual Machine"],
                horizontal=True
            )

            st.subheader("Non-Responsive Machines: Time of Day vs. Date (Last 7 Days)")

            if view_option == "All Machines":
                plot_non_responsive_all_machine_chart(df_log)
            else:
                plot_non_responsive_machine_wise_chart(df_log)

            st.subheader("Non-Responsive Machines Per Day")
            plot_non_responsive_count(df_log)

        if not df_status.empty:
            display_anomalies(df_status)

if __name__ == "__main__":
    main()

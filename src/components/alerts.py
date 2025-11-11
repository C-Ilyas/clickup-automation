import streamlit as st
import pandas as pd

def create_alerts_module(df_unique_tasks, now):
    alerts = []
    overdue_7_days = df_unique_tasks[
        (df_unique_tasks['due_date'] < (now - pd.Timedelta(days=7))) &
        (df_unique_tasks['status_type'] != 'closed')
    ]
    if not overdue_7_days.empty: alerts.append(("Overdue > 7 Days", overdue_7_days))
    high_unassigned = df_unique_tasks[
        (df_unique_tasks['priority'].str.lower() == 'high') &
        (df_unique_tasks['assignee'] == 'Unassigned') &
        (df_unique_tasks['status_type'] != 'closed')
    ]
    if not high_unassigned.empty: alerts.append(("High Priority & Unassigned", high_unassigned))
    if not alerts: return
    with st.expander("🔔 Alerts & Urgent Tasks", expanded=True):
        for title, df_alert in alerts:
            st.warning(f"**{title} ({len(df_alert)})**")
            st.dataframe(df_alert[['name', 'status', 'priority', 'assignee', 'due_date']], use_container_width=True, hide_index=True)

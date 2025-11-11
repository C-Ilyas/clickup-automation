import streamlit as st
import pandas as pd
import altair as alt

def create_stats_module(df_all_assignees, df_unique_tasks, now):
    if df_unique_tasks.empty:
        st.info("No tasks match the current filters.")
        return
    total_tasks = df_unique_tasks.shape[0]
    overdue_tasks = df_unique_tasks[(df_unique_tasks['due_date'] < now) & (df_unique_tasks['due_date'].notna())].shape[0]
    unassigned_tasks = df_unique_tasks[df_unique_tasks['assignee'] == 'Unassigned'].shape[0]
    completed_tasks = df_unique_tasks[df_unique_tasks['status_type'] == 'closed'].shape[0]
    seven_days_from_now = now + pd.Timedelta(days=7)
    upcoming_tasks = df_unique_tasks[
        (df_unique_tasks['due_date'] > now) &
        (df_unique_tasks['due_date'] <= seven_days_from_now) &
        (df_unique_tasks['due_date'].notna())
    ].shape[0]
    with st.expander("📊 Statistics Dashboard", expanded=True):
        st.subheader("Key Metrics")
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Total Tasks", f"{total_tasks}")
        col2.metric("Completed", f"{completed_tasks} ({int(completed_tasks/total_tasks*100)}%)" if total_tasks > 0 else "0")
        col3.metric("Overdue Tasks", f"{overdue_tasks}", delta=f"{overdue_tasks} Overdue" if overdue_tasks > 0 else "0", delta_color="inverse")
        col4.metric("Upcoming (7 Days)", f"{upcoming_tasks}")
        col5.metric("Unassigned Tasks", f"{unassigned_tasks}", delta=f"{unassigned_tasks} Unassigned" if unassigned_tasks > 0 else "0", delta_color="inverse")
        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### Tasks by Status")
            status_counts = df_unique_tasks['status'].value_counts().reset_index()
            status_counts.columns = ['Status', 'Count']
            status_chart = alt.Chart(status_counts).mark_bar().encode(x=alt.X('Status', sort=None), y='Count').interactive()
            st.altair_chart(status_chart, width='stretch')
            st.markdown("##### Tasks by Priority")
            priority_counts = df_unique_tasks['priority'].value_counts().reset_index()
            priority_counts.columns = ['Priority', 'Count']
            priority_chart = alt.Chart(priority_counts).mark_bar().encode(x=alt.X('Priority', sort=None), y='Count').interactive()
            st.altair_chart(priority_chart, use_container_width=True)
        with col2:
            st.markdown("##### Tasks by Assignee")
            assignee_counts = df_all_assignees['assignee'].value_counts().reset_index()
            assignee_counts.columns = ['Assignee', 'Count']
            assignee_chart = alt.Chart(assignee_counts).mark_arc(innerRadius=50).encode(
                theta=alt.Theta(field="Count", type="quantitative"),
                color=alt.Color(field="Assignee", type="nominal"),
                tooltip=['Assignee', 'Count']
            )
            st.altair_chart(assignee_chart, use_container_width=True)
            st.markdown("##### Task Age (In Progress)")
            df_inprogress = df_unique_tasks[(df_unique_tasks['status_type'] != 'closed') & (df_unique_tasks['date_created'].notna())].copy()
            df_inprogress['age_days'] = (now - df_inprogress['date_created']).dt.days
            age_chart = alt.Chart(df_inprogress).mark_bar().encode(
                alt.X('age_days', bin=alt.Bin(maxbins=15), title="Age (days)"),
                alt.Y('count()', title="Number of Tasks")
            ).properties(title="Age of Open Tasks").interactive()
            st.altair_chart(age_chart, use_container_width=True)

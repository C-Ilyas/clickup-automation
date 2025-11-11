import streamlit as st
import pandas as pd
from datetime import timezone
from dotenv import load_dotenv
import os

from src.clickup_api import (
    get_teams,
    get_spaces,
    get_folders,
    get_folderless_lists,
    get_folder_lists,
    get_list_tasks,
    get_space_tasks,
    get_team_tasks,
)
from src.data_processing import process_tasks_to_dataframe
from src.ui import create_alerts_module, create_stats_module
from src.utils import to_excel

load_dotenv()
api_token = os.getenv("CLICKUP_API_TOKEN")

def main():
    st.set_page_config(layout="wide")
    st.title("ClickUp Task Explorer")

    if not api_token:
        st.error("CLICKUP_API_TOKEN not found in .env file")
        st.stop()

    if "view_type" not in st.session_state:
        st.session_state.view_type = None
        st.session_state.view_id = None
        st.session_state.view_name = None
        st.session_state.view_team_id = None

    with st.spinner("Loading teams..."):
        teams_data = get_teams(api_token)

    with st.sidebar:
        st.divider()
        st.title("Navigation")
        if teams_data and "teams" in teams_data:
            for team in teams_data["teams"]:
                with st.expander(f"🏢 {team['name']}", expanded=False):
                    if st.button(f"View All in '{team['name']}'", key=f"team_all_{team['id']}", use_container_width=True):
                        st.session_state.view_type = 'team'
                        st.session_state.view_id = team['id']
                        st.session_state.view_name = team['name']
                        st.session_state.view_team_id = None
                        st.rerun()
                    with st.spinner(f"Loading spaces for {team['name']}..."):
                        spaces_data = get_spaces(api_token, team['id'])
                    if spaces_data and "spaces" in spaces_data:
                        for space in spaces_data["spaces"]:
                            with st.expander(f"🪐 {space['name']}", expanded=False):
                                if st.button(f"View All in '{space['name']}'", key=f"space_all_{space['id']}", use_container_width=True):
                                    st.session_state.view_type = 'space'
                                    st.session_state.view_id = space['id']
                                    st.session_state.view_name = space['name']
                                    st.session_state.view_team_id = team['id']
                                    st.rerun()
                                with st.spinner(f"Loading folders for {space['name']}..."):
                                    folders_data = get_folders(api_token, space['id'])
                                if folders_data and "folders" in folders_data:
                                    for folder in folders_data["folders"]:
                                        with st.expander(f"📁 {folder['name']}", expanded=False):
                                            with st.spinner(f"Loading lists in folder {folder['name']}..."):
                                                lists_data = get_folder_lists(api_token, folder['id'])
                                            if lists_data and "lists" in lists_data:
                                                for list_obj in lists_data["lists"]:
                                                    if st.button(f"📄 {list_obj['name']}", key=f"list_{list_obj['id']}"):
                                                        st.session_state.view_type = 'list'
                                                        st.session_state.view_id = list_obj['id']
                                                        st.session_state.view_name = list_obj['name']
                                                        st.session_state.view_team_id = team['id']
                                                        st.rerun()
                                with st.spinner(f"Loading folderless lists in space {space['name']}..."):
                                    folderless_lists_data = get_folderless_lists(api_token, space['id'])
                                if folderless_lists_data and "lists" in folderless_lists_data:
                                    for list_obj in folderless_lists_data["lists"]:
                                        if st.button(f"📄 {list_obj['name']} (Folderless)", key=f"list_{list_obj['id']}"):
                                            st.session_state.view_type = 'list'
                                            st.session_state.view_id = list_obj['id']
                                            st.session_state.view_name = list_obj['name']
                                            st.session_state.view_team_id = team['id']
                                            st.rerun()
        else:
            st.info("No Teams found. Check your API token or ClickUp account.")

    if st.session_state.view_type:
        tasks_data = None
        view_name = st.session_state.view_name
        view_id = st.session_state.view_id
        team_id = st.session_state.view_team_id
        now = pd.Timestamp.now(tz=timezone.utc)
        with st.spinner("Loading tasks..."):
            if st.session_state.view_type == 'list':
                st.header(f"Tasks in List: 📄 {view_name}")
                tasks_data = get_list_tasks(api_token, view_id)
            elif st.session_state.view_type == 'space':
                st.header(f"All Tasks in Space: 🪐 {view_name}")
                tasks_data = get_space_tasks(api_token, team_id, view_id)
            elif st.session_state.view_type == 'team':
                st.header(f"'Everything' in Workspace: 🏢 {view_name}")
                tasks_data = get_team_tasks(api_token, view_id)
        if tasks_data and "tasks" in tasks_data:
            df_all_assignees, df_unique_tasks = process_tasks_to_dataframe(tasks_data["tasks"])
            if df_unique_tasks is None or df_unique_tasks.empty:
                st.info("No tasks found for this view.")
                st.stop()
            create_alerts_module(df_unique_tasks, now)
            create_stats_module(df_all_assignees, df_unique_tasks, now)
            st.divider()
            col1, col_spacer, col2, col3 = st.columns([0.6, 0.2, 0.1, 0.1])
            with col1:
                st.subheader(f"Task List ({len(df_unique_tasks)} Tasks)")
            if not df_unique_tasks.empty:
                excel_data = to_excel(df_unique_tasks)
                csv_data = df_unique_tasks.to_csv(index=False).encode('utf-8')
                with col2:
                    st.download_button("📥 Export as Excel", excel_data, file_name=f"{view_name}_tasks.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
                with col3:
                    st.download_button("📥 Export as CSV", csv_data, file_name=f"{view_name}_tasks.csv", mime="text/csv", use_container_width=True)
                df_view = df_unique_tasks[['name', 'status', 'priority', 'assignee', 'due_date', 'date_created', 'date_closed', 'tags', 'url']].copy()
                for col in ['due_date', 'date_created', 'date_closed']:
                    df_view[col] = df_view[col].dt.strftime('%Y-%m-%d')
                st.dataframe(df_view, width='stretch', hide_index=True)
        elif tasks_data:
            st.info("No tasks found for this view.")
    else:
        st.info("Select a view (Team, Space, or List) from the navigation tree in the sidebar.")

if __name__ == "__main__":
    main()
import os
import requests
import streamlit as st

API_BASE_URL = "https://api.clickup.com/api/v2"

@st.cache_data(ttl=600)
def get_clickup_data(token, endpoint):
    url = f"{API_BASE_URL}/{endpoint}"
    headers = {"Authorization": token}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            st.error("Invalid API Token. Please check your token.")
        else:
            st.error(f"HTTP Error: {e.response.status_code} {e.response.reason}")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to ClickUp: {e}")
        return None
    except requests.exceptions.JSONDecodeError:
        st.error(f"Failed to decode API response from endpoint: {endpoint}")
        return None

def get_teams(token): return get_clickup_data(token, "team")
def get_spaces(token, team_id): return get_clickup_data(token, f"team/{team_id}/space?archived=false")
def get_folders(token, space_id): return get_clickup_data(token, f"space/{space_id}/folder?archived=false")
def get_folderless_lists(token, space_id): return get_clickup_data(token, f"space/{space_id}/list?archived=false")
def get_folder_lists(token, folder_id): return get_clickup_data(token, f"folder/{folder_id}/list?archived=false")
def get_list_tasks(token, list_id): return get_clickup_data(token, f"list/{list_id}/task?archived=false&subtasks=true&include_closed=true")
def get_space_tasks(token, team_id, space_id): return get_clickup_data(token, f"team/{team_id}/task?space_ids[]={space_id}&archived=false&subtasks=true&include_closed=true")
def get_team_tasks(token, team_id): return get_clickup_data(token, f"team/{team_id}/task?archived=false&subtasks=true&include_closed=true")

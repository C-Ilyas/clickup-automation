import pandas as pd
from datetime import timezone

def process_tasks_to_dataframe(raw_tasks_list):
    if not raw_tasks_list: return None, None
    processed_data = []
    for task in raw_tasks_list:
        status = task.get('status', {}).get('status', 'No Status')
        status_type = task.get('status', {}).get('type', 'open')
        priority = task.get('priority', {}).get('priority', 'No Priority') if task.get('priority') else 'No Priority'
        tags = ', '.join([tag['name'] for tag in task.get('tags', [])])
        due_date = task.get('due_date')
        date_created = task.get('date_created')
        date_closed = task.get('date_closed')
        assignees = task.get('assignees', [])
        base_task_data = {
            'id': task['id'],
            'name': task['name'],
            'url': task.get('url'),
            'status': status,
            'status_type': status_type,
            'priority': priority,
            'tags': tags,
            'due_date': due_date,
            'date_created': date_created,
            'date_closed': date_closed
        }
        if not assignees:
            processed_data.append({**base_task_data, 'assignee': 'Unassigned'})
        else:
            for assignee in assignees:
                processed_data.append({**base_task_data, 'assignee': assignee.get('username', 'Unknown')})
    df = pd.DataFrame(processed_data)
    df['due_date'] = pd.to_datetime(df['due_date'], unit='ms', errors='coerce').dt.tz_localize(timezone.utc)
    df['date_created'] = pd.to_datetime(df['date_created'], unit='ms', errors='coerce').dt.tz_localize(timezone.utc)
    df['date_closed'] = pd.to_datetime(df['date_closed'], unit='ms', errors='coerce').dt.tz_localize(timezone.utc)
    df_unique_tasks = df.drop_duplicates(subset='id')
    return df, df_unique_tasks

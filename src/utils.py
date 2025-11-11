import io
import pandas as pd

def to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df_to_export = df.copy()
        for col in df_to_export.columns:
            if pd.api.types.is_datetime64_any_dtype(df_to_export[col]):
                df_to_export[col] = df_to_export[col].dt.tz_localize(None)
        df_to_export.to_excel(writer, index=False, sheet_name='Tasks')
        for column in df_to_export:
            column_length = max(df_to_export[column].astype(str).map(len).max(), len(column)) + 2
            col_idx = df_to_export.columns.get_loc(column)
            writer.sheets['Tasks'].set_column(col_idx, col_idx, column_length)
    return output.getvalue()

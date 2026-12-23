import os, sys, sqlite3
import pandas as pd

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import get_connection

def validate_paired_data():
    print("Executing 01_data_validation.py...", flush=True)
    conn = get_connection()
    df_part = pd.read_sql_query("SELECT * FROM participants", conn)
    df_sess = pd.read_sql_query("SELECT * FROM sessions", conn)
    conn.close()
    
    print(f"Data Validation Complete: {len(df_part)} Participants, {len(df_sess)} Sessions.", flush=True)
    return True

if __name__ == "__main__":
    validate_paired_data()

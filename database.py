import sqlite3
from datetime import datetime
from parser import fetch_and_parse_logs
import time
import sys

def parse_printer_date(date_str):
    if not date_str or date_str.strip() == "":
        return None
    try:
        return datetime.strptime(date_str.strip(), "%d/%m %Y %I:%M:%S %p").strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

def upload_logs_to_local_db(jobs_list):
    # This automatically creates a file called 'printer_data.db' in your folder!
    connection = sqlite3.connect("printer_data.db")
    cursor = connection.cursor()
    
    # 1. Create the table locally
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS printer_job_logs (
        job_number      TEXT PRIMARY KEY,
        job_result      TEXT,
        start_time      TEXT,
        end_time        TEXT,
        job_type        TEXT,
        file_name       TEXT,
        user_name       TEXT,
        original_pages  INTEGER,
        output_pages    INTEGER,
        sheets_copies   TEXT,
        error_code      TEXT
    );
    """)
    
    # 2. SQLite uses INSERT OR IGNORE instead of MERGE to handle duplicate IDs safely
    sql = """
    INSERT OR IGNORE INTO printer_job_logs 
    (job_number, job_result, start_time, end_time, job_type, file_name, user_name, original_pages, output_pages, sheets_copies, error_code)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    formatted_rows = []
    for job in jobs_list:
        formatted_rows.append((
            job['job_number'], job['result'],
            parse_printer_date(job['start_time']),
            parse_printer_date(job['end_time']),
            job['job_type'], job['file_name'], job['user_name'],
            job['original_pages'], job['output_pages'],
            job['sheets_x_copies'], job['error_code']
        ))
        
    cursor.executemany(sql, formatted_rows)
    connection.commit()
    print(f"Successfully synced {len(formatted_rows)} rows to local printer_data.db file!")
    
    cursor.close()
    connection.close()



if __name__ == "__main__":
    # 1. Direct path to the live log data page
    LIVE_PRINTER_URL = "https://192.168.2.35/jhis_plist.html"
    
    # 2. Define the polling interval (in seconds)
    # E.g., 30 seconds ensures high responsiveness without overloading the printer firmware
    POLLING_INTERVAL_SECONDS = 30
    
    print("=" * 60)
    print("LAUNCHING REAL-TIME AUTOMATED PRINTER LOG PIPELINE")
    print(f"Target Endpoint: {LIVE_PRINTER_URL}")
    print(f"Polling Rate: Every {POLLING_INTERVAL_SECONDS} seconds")
    print("Press Ctrl + C anytime to gracefully stop the worker daemon.")
    print("=" * 60)
    
    cycle_count = 1
    
    try:
        while True:
            current_time = time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{current_time}] Execution Cycle #{cycle_count}: Requesting page refresh...")
            
            try:
                # Execute the extraction using our injected parser session credentials
                extracted_jobs = fetch_and_parse_logs(
                    source_path=LIVE_PRINTER_URL,
                    is_local=False
                )
                
                # Commit any newly generated rows straight to the local db repository
                # Your table schema handles duplicate job IDs safely via PRIMARY KEY blocks
                upload_logs_to_local_db(extracted_jobs)
                
            except AttributeError as ae:
                print(f"⚠️ Extraction Alert: Elements not found. Check if your browser session expired.")
                print(f"Details: {str(ae)}")
            except Exception as e:
                print(f"❌ Network/Database Sync Error: {str(e)}")
            
            # Increment tracking sequence and pause until the next cycle trigger
            cycle_count += 1
            print(f"Sleeping for {POLLING_INTERVAL_SECONDS} seconds before next refresh cycle...")
            time.sleep(POLLING_INTERVAL_SECONDS)
            
    except KeyboardInterrupt:
        print("\nStopping the data pipeline worker daemon gracefully. Goodbye!")
        sys.exit(0)
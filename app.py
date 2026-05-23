from fastapi import FastAPI, HTTPException, Query
import sqlite3

# 1. Initialize the FastAPI application instance
app = FastAPI(
    title="Masco Group Printer Fleet API",
    description="REST API to serve parsed Canon LBP6230dn network printer logs.",
    version="1.0.0"
)

def get_db_connection():
    """Helper function to open a clean connection to our SQLite database."""
    conn = sqlite3.connect("printer_data.db")
    # This row factory allows us to access columns by name (like row['user_name']) 
    # instead of indexes (like row[6]). This makes conversion to JSON much easier.
    conn.row_factory = sqlite3.Row
    return conn

# 2. Endpoint 1: Fetch All Logs (with optional filtering)
@app.get("/api/v1/printer/logs")
def get_printer_logs(user: str = Query(None, description="Filter logs by a specific user name")):
    """
    Exposes the printer logs table. 
    You can optionally filter by user using: /api/v1/printer/logs?user=color1
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build base SQL query
        query = "SELECT * FROM printer_job_logs"
        params = []
        
        # If a user query parameter is provided, filter the dataset safely
        if user:
            query += " WHERE user_name = ?"
            params.append(user)
            
        # Order by job number descending to show newest/highest records first
        query += " ORDER BY job_number DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Convert row objects into a standard list of Python dictionaries (which FastAPI handles as JSON)
        logs_list = []
        for row in rows:
            logs_list.append(dict(row))
            
        return {
            "status": "success",
            "count": len(logs_list),
            "data": logs_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database retrieval failed: {str(e)}")
        
    finally:
        conn.close()

# 3. Endpoint 2: Summary Analytics (A great way to impress the interviewer)
@app.get("/api/v1/printer/analytics")
def get_printer_analytics():
    """
    Generates high-level metrics grouped by user. 
    Shows who printed the most pages and executed the most jobs.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Aggregate logic using SQL queries
        cursor.execute("""
            SELECT 
                user_name, 
                SUM(output_pages) as total_pages_printed, 
                COUNT(job_number) as total_print_jobs
            FROM printer_job_logs 
            GROUP BY user_name
            ORDER BY total_pages_printed DESC
        """)
        rows = cursor.fetchall()
        
        analytics_summary = [dict(row) for row in rows]
        return {
            "status": "success",
            "metrics": analytics_summary
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        conn.close()
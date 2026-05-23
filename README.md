# Printer Log Automation & REST API Pipeline

A complete backend pipeline that fetches network printer logs from a Canon LBP6230dn Remote UI HTML page, extracts data parameters, tracks records inside a local relational database system, and creates a REST API using FastAPI.

## Tech Stack
- **Language:** Python 3.14
- **Libraries:** BeautifulSoup4, Requests
- **Database Engine:** SQLite (Standard SQL syntax; ready for migration to Oracle Client using `oracledb`)
- **API Framework:** FastAPI & Uvicorn

## How to Setup and Run
1. **Extract the ZIP file** and navigate into the folder directory.
2. **Create a Python Virtual Environment:**
   ```bash
   python -m venv venv
 # On Windows use: .\venv\Scripts\activate
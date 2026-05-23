import requests
from bs4 import BeautifulSoup
import urllib3

# Suppress insecure HTTPS connection warnings safely over the LAN
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fetch_and_parse_logs(source_path, is_local=True):
    # 1. Fetching Layer
    if is_local:
        with open(source_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    else:
        session = requests.Session()
        session.headers.update({
            "Cookie": "viewssl=normal; languagessl=en; kindssl=standard; sessidssl=EA4D867C62B3CCCDF22D212A1DF9FB4C",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36"
        })
        print(f"Streaming authenticated frame context via session injection from: {source_path}")
        response = session.get(source_path, verify=False, timeout=5)
        html_content = response.text
        
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 2. Universal Table Search: Find the table that contains print job entries
    target_table = None
    for table in soup.find_all('table'):
        table_text = table.text
        # Identify the correct log table by matching unique column headers
        if "Job Number" in table_text and "User Name" in table_text:
            target_table = table
            break
            
    if not target_table:
        raise AttributeError("Could not locate the Job Log table matrix. Verify your browser session cookie hasn't timed out.")
        
    rows = target_table.find_all('tr')
    parsed_jobs = []
    
    for row in rows:
        cols = [col.text.strip().replace('\xa0', ' ') for col in row.find_all(['td', 'th'])]
        if not cols or len(cols) < 5:
            continue
            
        # Skip header rows safely
        if "Job Number" in cols[0] or "Result" in cols[1]:
            continue

        # Column Layout mapping based on your live image_a30b47.png screenshot:
        # Index 0: Job Number | 1: Result | 2: Start Time | 3: End Time | 4: Job Type | 5: File Name | 6: User Name | 7: Original Pages
        job_data = {
            "job_number": cols[0],
            "result": cols[1],
            "start_time": cols[2], 
            "end_time": cols[3],
            "job_type": cols[4],
            "file_name": cols[5],
            "user_name": cols[6],
            "original_pages": int(cols[7]) if cols[7].isdigit() else 0,
            "output_pages": int(cols[7]) if cols[7].isdigit() else 0, # Fallback to original pages if index 8 isn't present
            "sheets_x_copies": cols[8] if len(cols) > 8 else "1 x 1",
            "error_code": cols[9] if len(cols) > 9 else ""
        }
        
        # Safe check to capture output pages if the table expands to index 8
        if len(cols) > 8 and cols[8].isdigit():
            job_data["output_pages"] = int(cols[8])
            
        parsed_jobs.append(job_data)
        
    return parsed_jobs

if __name__ == "__main__":
    jobs = fetch_and_parse_logs("Remote UI_ Print_ Job Log_ LBP6230dn_ LBP6230dn.html", is_local=True)
    print(f"Successfully validated local setup. Extracted {len(jobs)} records.")
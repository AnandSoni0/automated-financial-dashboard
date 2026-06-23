import requests
from bs4 import BeautifulSoup
import pandas as pd

def fetch_html(url):
    """Fetches raw HTML from a target URL."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return response.text
        else:
            print(f"⚠️ Failed to fetch page. Status code: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error during request: {e}")
        return None

def parse_html_table(html_content):
    """Analyzes HTML structure and extracts table data."""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Locate the standard Wikipedia data table
    table = soup.find('table', {'class': 'wikitable'})
    if not table:
        table = soup.find('table') # Fallback if class isn't found
        
    if not table:
        print("⚠️ No table found on the page.")
        return None, None
    
    # Extract headers
    headers = []
    th_tags = table.find_all('th')
    for th in th_tags:
        headers.append(th.text.strip())
        
    # Extract rows
    rows = []
    tr_tags = table.find_all('tr')
    for tr in tr_tags:
        td_tags = tr.find_all('td')
        if td_tags:  # Skip header rows which don't have 'td'
            row_data = [td.text.strip() for td in td_tags]
            rows.append(row_data)

    # 🔥 FIX: Ensure header length perfectly matches data width to prevent Pandas crashing
    if rows and len(headers) != len(rows[0]):
        headers = [f"Column_{i+1}" for i in range(len(rows[0]))]
            
    return headers, rows

def clean_and_export_data(headers, rows, output_filename="cleaned_report.xlsx"):
    """Uses Pandas to clean data and export to Excel."""
    # 1. Load into DataFrame
    df = pd.DataFrame(rows, columns=headers if headers else None)
    
    # ✨ ADD THIS LINE TO OVERWRITE GENERATED HEADERS WITH REAL NAMES:
    df.columns = ['Spectral Type', 'Visual Magnitude', 'Absolute Magnitude', 'Distance (ly)', 'Mass (M☉)', 'Radius (R☉)', 'Luminosity (L☉)']

    print("\n📊 Raw Data Preview:")
    print(df.head())


    # 2. Handle Duplicates
    initial_count = len(df)
    df.drop_duplicates(inplace=True)
    print(f"\n🧹 Removed {initial_count - len(df)} duplicate rows.")

    # 3. Handle Missing Values
    # Replace empty strings with actual NaN values so Pandas recognizes them
    df.replace("", pd.NA, inplace=True)
    
    # Fill missing values or drop them
    df.fillna("N/A", inplace=True)
    print("🧹 Handled missing values (replaced blanks with 'N/A').")

    # 4. Export to Excel
    df.to_excel(output_filename, index=False)
    print(f"💾 Cleaned data successfully exported to {output_filename}!")

# --- Main Execution ---
if __name__ == "__main__":
    TARGET_URL = "https://en.wikipedia.org/wiki/List_of_brightest_stars" 
    
    print(f"🌐 Scraping: {TARGET_URL}...")
    html = fetch_html(TARGET_URL)
    
    if html:
        headers, rows = parse_html_table(html)
        if rows:
            clean_and_export_data(headers, rows)
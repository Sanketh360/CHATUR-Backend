# ✅ central_detailed_scraper.py (parallel + robust scraping with deduplication)
import os
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from collections import OrderedDict

CHROMEDRIVER_PATH = "d:/chromedriver-win64/chromedriver-win64/chromedriver.exe"
INPUT_DIR = "central"
OUTPUT_DIR = "central_schemes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Helpers to extract li and div.mb-2 content
def extract_list_items(soup):
    items = []
    for li in soup.select('ul[data-slate-node="element"] li[data-slate-node="element"], ol li[data-slate-node="element"]'):
        text = ''.join(span.text.strip() for span in li.select('span[data-slate-string="true"]'))
        if text:
            items.append(text)
    return items

def extract_div_mb2(soup):
    items = []
    for div in soup.select('div.mb-2'):
        text = ''.join(span.text.strip() for span in div.select('span[data-slate-string="true"]'))
        if text:
            items.append(text)
    return items

# Fixed section extraction: remove duplicates but keep order
def extract_section_content(soup, section_id):
    section = soup.find("div", id=section_id)
    if not section:
        if section_id == "exclusions":
            return "Exclusions is not present"
        return ""

    container = section.find_next("div", class_="markdown-options")
    content = []

    if container:
        content.extend(extract_list_items(container))
        content.extend(extract_div_mb2(container))

    # Use OrderedDict to remove duplicates while preserving order
    unique_content = list(OrderedDict.fromkeys([text.strip() for text in content if text.strip()]))

    return "\n".join(unique_content).strip() if unique_content else ""

# Function to scrape single scheme with independent WebDriver
def scrape_scheme(scheme):
    data = {}
    try:
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        driver = webdriver.Chrome(service=Service(CHROMEDRIVER_PATH), options=options)
        wait = WebDriverWait(driver, 10)

        driver.get(scheme["Link"])
        wait.until(EC.presence_of_element_located((By.ID, "scrollDiv")))
        time.sleep(1)
        soup = BeautifulSoup(driver.page_source, "html.parser")

        data = {
            "Title": scheme.get("Title", ""),
            "Description": scheme.get("Description", ""),
            "Tags": scheme.get("Tags", ""),
            "Link": scheme.get("Link", ""),
            "Details": extract_section_content(soup, "details"),
            "Benefits": extract_section_content(soup, "benefits"),
            "Eligibility": extract_section_content(soup, "eligibility"),
            "Application Process": extract_section_content(soup, "application-process"),
            "Documents Required": extract_section_content(soup, "documents-required")
        }

        exclusions = extract_section_content(soup, "exclusions")
        if exclusions and exclusions != "Exclusions is not present":
            data["Exclusions"] = exclusions

        driver.quit()
    except Exception as e:
        print(f"❌ Error scraping {scheme.get('Title', 'Unknown')}: {e}")
    return data

# Load input files from central/
for file in os.listdir(INPUT_DIR):
    if not file.endswith(".json"):
        continue

    ministry_name = file.replace(".json", "")
    input_path = os.path.join(INPUT_DIR, file)
    output_path = os.path.join(OUTPUT_DIR, file)

    with open(input_path, "r", encoding="utf-8") as f:
        schemes = json.load(f)

    enriched_schemes = []
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(scrape_scheme, scheme) for scheme in schemes]
        for future in as_completed(futures):
            result = future.result()
            if result:
                enriched_schemes.append(result)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(enriched_schemes, f, ensure_ascii=False, indent=4)

    print(f"✅ {ministry_name} saved: {len(enriched_schemes)} schemes")

print("\n🎉 All ministries detailed data saved in 'central_schemes/' folder.")

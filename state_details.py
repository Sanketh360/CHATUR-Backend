from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import concurrent.futures
import json
import time
import os

CHROME_PATH = "D:/chromedriver-win64/chromedriver.exe"
SCHEME_LINKS_FILE = "scheme_links.json"
OUTPUT_FILE = "karnataka_schemes_detailed.json"
NUM_THREADS = 3

# Load scheme links
with open(SCHEME_LINKS_FILE, "r", encoding="utf-8") as f:
    scheme_links = json.load(f)

# Load previously scraped data (if any)
if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        all_data = json.load(f)
    scraped_titles = {item["Title"] for item in all_data}
else:
    all_data = []
    scraped_titles = set()

# Utility to extract <li> and div.mb-2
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

# Extract section content
def extract_section_content(soup, section_id):
    base = soup.select_one(f"div#{section_id}")
    if not base:
        return None

    content = []
    container = base.find_next("div", class_="markdown-options")
    if container:
        content.extend(extract_list_items(container))
        content.extend(extract_div_mb2(container))
    content.extend(extract_div_mb2(base))

    return "\n".join(content).strip() if content else None

# Worker for a single scheme
def scrape_scheme(scheme):
    if scheme["Title"] in scraped_titles:
        return None

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=Service(CHROME_PATH), options=options)
    wait = WebDriverWait(driver, 10)

    try:
        driver.get(scheme["Link"])
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        soup = BeautifulSoup(driver.page_source, "html.parser")

        def section(id):
            try:
                driver.execute_script("document.querySelector('a[href=\"#{0}\"]').scrollIntoView();".format(id))
                return extract_section_content(soup, id)
            except:
                return None

        data = {
            "Title": scheme.get("Title", ""),
            "Description": scheme.get("Description", ""),
            "Tags": scheme.get("Tags", ""),
            "Link": scheme.get("Link", ""),
            "Details": section("details") or "",
            "Benefits": section("benefits") or "",
            "Eligibility": section("eligibility") or "",
            "Application Process": section("application-process") or "",
            "Documents Required": section("documents-required") or "",
        }

        exclusions = section("exclusions")
        if exclusions:
            data["Exclusions"] = exclusions

        print(f"✅ Scraped: {scheme['Title']}")
        return data

    except Exception as e:
        print(f"❌ Error scraping {scheme['Title']}: {e}")
        return None
    finally:
        driver.quit()

# Run scraping with thread pool
start_time = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
    futures = [executor.submit(scrape_scheme, scheme) for scheme in scheme_links]
    for future in concurrent.futures.as_completed(futures):
        result = future.result()
        if result:
            all_data.append(result)
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(all_data, f, ensure_ascii=False, indent=4)

# Final stats
print(f"✅ Scraping complete: {len(all_data)}/{len(scheme_links)} schemes scraped.")
print(f"⏱️ Time taken: {round(time.time() - start_time, 2)} seconds")

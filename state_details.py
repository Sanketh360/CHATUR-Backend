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

CHROME_PATH = r"D:/chromedriver-win64/chromedriver-win64/chromedriver.exe"
SCHEME_LINKS_FILE = "scheme_links.json"
OUTPUT_FILE = "karnataka_schemes_detailed.json"
NUM_THREADS = 1  # increase later once stable

# --------------------------
# Helpers for parsing content
# --------------------------

def extract_text_from_mb2(container):
    """Extract all text inside div.mb-2 → span[data-slate-string]."""
    texts = []
    for div in container.select("div.mb-2"):
        spans = div.select('span[data-slate-string="true"]')
        text = " ".join(span.get_text(strip=True) for span in spans if span.get_text(strip=True))
        if text:
            texts.append(text)
    return texts


def extract_lists(container):
    """Extract all text from ordered/unordered lists inside markdown-options."""
    texts = []
    for li in container.select("ul[data-slate-node='element'] li[data-slate-node='element'], ol li[data-slate-node='element']"):
        spans = li.select('span[data-slate-string="true"]')
        line = " ".join(span.get_text(strip=True) for span in spans if span.get_text(strip=True))
        if line:
            texts.append(line)
    return texts


def extract_section_content(soup, section_id):
    """
    Extract content from the new site structure given section id like 'details', 'benefits', etc.
    """
    section = soup.select_one(f"div#{section_id}")
    if not section:
        return None

    # Step inside expected containers
    container = section.select_one("div.markdown-options")
    results = []

    if container:
        results.extend(extract_text_from_mb2(container))
        results.extend(extract_lists(container))

    # Some sections (Application Process) have nested undefined/rounded containers
    for nested in section.select("div.markdown-options"):
        results.extend(extract_text_from_mb2(nested))
        results.extend(extract_lists(nested))

    return "\n".join(results).strip() if results else None


# --------------------------
# Scraper for one scheme
# --------------------------

def scrape_scheme(scheme):
    if scheme["Title"] in scraped_titles:
        return None

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=Service(CHROME_PATH), options=options)
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(scheme["Link"])
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(2)  # let page hydrate fully

        soup = BeautifulSoup(driver.page_source, "html.parser")

        # Extract sections
        details = extract_section_content(soup, "details")
        benefits = extract_section_content(soup, "benefits")
        eligibility = extract_section_content(soup, "eligibility")
        application = extract_section_content(soup, "application-process")
        documents = extract_section_content(soup, "documents-required")
        exclusions = extract_section_content(soup, "exclusions")

        data = {
            "Title": scheme.get("Title", ""),
            "Description": scheme.get("Description", ""),
            "Tags": scheme.get("Tags", ""),
            "Link": scheme.get("Link", ""),
            "Details": details or "",
            "Benefits": benefits or "",
            "Eligibility": eligibility or "",
            "Application Process": application or "",
            "Documents Required": documents or "",
        }
        if exclusions:
            data["Exclusions"] = exclusions

        print(f"✅ Scraped: {scheme['Title']}")
        return data

    except Exception as e:
        print(f"❌ Error scraping {scheme['Title']}: {e}")
        return None
    finally:
        driver.quit()


# --------------------------
# Main Runner
# --------------------------

# Load scheme links
with open(SCHEME_LINKS_FILE, "r", encoding="utf-8") as f:
    scheme_links = json.load(f)

# Resume progress
if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        all_data = json.load(f)
    scraped_titles = {item["Title"] for item in all_data}
else:
    all_data = []
    scraped_titles = set()

start_time = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
    futures = [executor.submit(scrape_scheme, scheme) for scheme in scheme_links]
    for future in concurrent.futures.as_completed(futures):
        result = future.result()
        if result:
            all_data.append(result)
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(all_data, f, ensure_ascii=False, indent=4)

print(f"✅ Scraping complete: {len(all_data)}/{len(scheme_links)} schemes scraped.")
print(f"⏱️ Time taken: {round(time.time() - start_time, 2)} seconds")

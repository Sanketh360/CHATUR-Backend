# state.py

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time, json

# ✅ Set manual ChromeDriver path
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

service = Service("d:/chromedriver-win64/chromedriver-win64/chromedriver.exe")
browser_main = webdriver.Chrome(service=service, options=options)
wait = WebDriverWait(browser_main, 10)

# ✅ Open Karnataka state schemes page
browser_main.get("https://www.myscheme.gov.in/search/state/Karnataka")

all_schemes = []

for page in range(1, 8):
    print(f"\n🔄 Page {page}")
    wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "rounded-xl")))
    time.sleep(2)

    soup = BeautifulSoup(browser_main.page_source, "html.parser")
    cards = soup.find_all(
        "div",
        class_="mx-auto rounded-xl shadow-md overflow-hidden w-full group hover:shadow-lg bg-white dark:bg-dark dark:shadow-xl dark:hover:shadow-2xl"
    )

    for card in cards:
        title = card.find("h2").text.strip() if card.find("h2") else "N/A"
        desc_tag = card.find(
            "span",
            class_="mt-3 text-[#24262B] line-clamp-2 dark:text-indigo-100 text-xs lg:text-sm"
        )
        description = desc_tag.text.strip() if desc_tag else "N/A"
        tags_div = card.find(
            "div",
            class_="flex items-center gap-4 justify-between items-center !justify-start !gap-1 flex-wrap"
        )
        tags = ", ".join([tag.text.strip() for tag in tags_div.find_all("div")]) if tags_div else "None"
        link_tag = card.find("a", href=True)
        link = "https://www.myscheme.gov.in" + link_tag['href'] if link_tag else "N/A"

        all_schemes.append({
            "Title": title,
            "Description": description,
            "Tags": tags,
            "Link": link
        })

    if page < 7:
        try:
            next_btn = wait.until(EC.element_to_be_clickable((By.XPATH, f"//li[.='{page + 1}']")))
            browser_main.execute_script("arguments[0].click();", next_btn)
            time.sleep(2)
        except Exception as e:
            print(f"Next page click failed: {e}")
            break

browser_main.quit()

# ✅ Save results
with open("scheme_links.json", "w", encoding="utf-8") as f:
    json.dump(all_schemes, f, indent=2, ensure_ascii=False)

print("✅ scheme_links.json saved")

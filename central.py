import os
import json
import time
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

# Path to your chromedriver
CHROMEDRIVER_PATH ="d:/chromedriver-win64/chromedriver-win64/chromedriver.exe"
OUTPUT_DIR = "central"

# URLs mapped to ministry names (you can add all ministries here)
MINISTRY_URLS = {
    "Comptroller And Auditor General Of India":
        "https://www.myscheme.gov.in/search/ministry/Comptroller%20And%20Auditor%20General%20Of%20India",
    "Ministry Of Agriculture and Farmers Welfare":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Agriculture%20and%20Farmers%20Welfare",
    "Ministry Of Chemicals And Fertilizers":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Chemicals%20And%20Fertilizers",
    "Ministry Of Commerce And Industry":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Commerce%20And%20Industry",
    "Ministry Of Communication":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Communication",
    "Ministry Of Consumer Affairs, Food And Public Distribution":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Consumer%20Affairs,%20Food%20And%20Public%20Distribution",
    "Ministry of Corporate Affairs":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Corporate%20Affairs",
    "Ministry Of Culture":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Culture",
    "Ministry Of Defence":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Defence",
    "Ministry Of Development Of North Eastern Region":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Development%20Of%20North%20Eastern%20Region",
    "Ministry Of Earth Sciences":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Earth%20Sciences",
    "Ministry of Education":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Education",
    "Ministry of Electronics and Information Technology":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Electronics%20and%20Information%20Technology",
    "Ministry Of Environment, forests and climate change":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Environment,forests%20and%20climate%20change",
    "Ministry Of External Affairs":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20External%20Affairs",
    "Ministry Of Finance":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Finance",
    "Ministry of Fisheries, Animal Husbandry and Dairying":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Fisheries,Animal%20Husbandry%20and%20Dairying",
    "Ministry of Food Processing Industries":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Food%20Processing%20Industries",
    "Ministry Of Health & Family Welfare":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Health%20&%20Family%20Welfare",
    "Ministry of Heavy Industries":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Heavy%20Industries",
    "Ministry Of Home Affairs":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Home%20Affairs",
    "Ministry Of Housing & Urban Affairs":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Housing%20&%20Urban%20Affairs",
    "Ministry Of Information And Broadcasting":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Information%20And%20Broadcasting",
    "Ministry Of Jal Shakti":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Jal%20Shakti",
    "Ministry Of Labour and Employment":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Labour%20and%20Employment",
    "Ministry Of Law and Justice":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Law%20and%20Justice",
    "Ministry Of Micro, Small and Medium Enterprises":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Micro,%20Small%20and%20Medium%20Enterprises",
    "Ministry Of Minority Affairs":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Minority%20Affairs",
    "Ministry Of New and Renewable Energy":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20New%20and%20Renewable%20Energy",
    "Ministry Of Panchayati Raj":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Panchayati%20Raj",
    "Ministry Of Personnel, Public Grievances And Pensions":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Personnel,%20Public%20Grievances%20And%20Pensions",
    "Ministry Of Petroleum and Natural Gas":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Petroleum%20and%20Natural%20Gas",
    "Ministry of Ports, Shipping and Waterways":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Ports,Shipping%20and%20Waterways",
    "Ministry Of Railways":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Railways",
    "Ministry Of Road Transport & Highways":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Road%20Transport%20&%20Highways",
    "Ministry Of Rural Development":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Rural%20Development",
    "Ministry Of Science And Technology":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Science%20And%20Technology",
    "Ministry Of Skill Development And Entrepreneurship":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Skill%20Development%20And%20Entrepreneurship",
    "Ministry Of Social Justice and Empowerment":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Social%20Justice%20and%20Empowerment",
    "Ministry Of Statistics and Programme Implementation":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Statistics%20and%20Programme%20Implementation",
    "Ministry Of Textiles":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Textiles",
    "Ministry Of Tourism":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Tourism",
    "Ministry Of Tribal Affairs":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Tribal%20Affairs",
    "Ministry of Women and Child Development":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20of%20Women%20and%20Child%20Development",
    "Ministry Of Youth Affairs & Sports":
        "https://www.myscheme.gov.in/search/ministry/Ministry%20Of%20Youth%20Affairs%20&%20Sports",
    "NITI Aayog (National Institution for Transforming India)":
        "https://www.myscheme.gov.in/search/ministry/NITI%20Aayog%20(National%20Institution%20for%20Transforming%20India)",
    "The Lokpal of India":
        "https://www.myscheme.gov.in/search/ministry/The%20Lokpal%20of%20India"
}


# Create safe filenames
def sanitize(name):
    return re.sub(r'[\\/*?:"<>|]', "", name)

# Scrape all schemes under a ministry
def scrape_ministry(driver, wait, ministry_name, url):
    print(f"🔍 Scraping: {ministry_name}")
    driver.get(url)
    all_schemes = []

    while True:
        wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "rounded-xl")))
        time.sleep(2)
        soup = BeautifulSoup(driver.page_source, "html.parser")

        cards = soup.find_all("div", class_="mx-auto rounded-xl shadow-md overflow-hidden w-full group hover:shadow-lg bg-white dark:bg-dark dark:shadow-xl dark:hover:shadow-2xl")
        for card in cards:
            title = card.find("h2").text.strip() if card.find("h2") else "N/A"
            desc = card.find("span", class_="mt-3 text-[#24262B] line-clamp-2 dark:text-indigo-100 text-xs lg:text-sm")
            description = desc.text.strip() if desc else "N/A"

            tags_div = card.find("div", class_="flex items-center gap-4 justify-between items-center !justify-start !gap-1 flex-wrap")
            tags = [div.text.strip() for div in tags_div.find_all("div")] if tags_div else []
            tag_string = ", ".join(tags) if tags else "None"

            link_tag = card.find("a", href=True)
            link = "https://www.myscheme.gov.in" + link_tag["href"] if link_tag else "N/A"

            all_schemes.append({
                "Title": title,
                "Description": description,
                "Tags": tag_string,
                "Link": link
            })

        # Try to click the next page button ›
        try:
            next_btn = driver.find_element(By.XPATH, "//li[.='›']")
            driver.execute_script("arguments[0].click();", next_btn)
        except:
            break  # No next page

    return all_schemes

from webdriver_manager.chrome import ChromeDriverManager

# Main execution
def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])  # suppress DevTools spam
    options.add_argument("--disable-gpu")
    # options.add_argument("--headless")  # enable this if you want no browser window

    # ✅ webdriver-manager handles version automatically
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 10)

    for ministry, url in MINISTRY_URLS.items():
        try:
            schemes = scrape_ministry(driver, wait, ministry, url)
            filename = sanitize(ministry) + ".json"
            with open(os.path.join(OUTPUT_DIR, filename), "w", encoding="utf-8") as f:
                json.dump(schemes, f, ensure_ascii=False, indent=4)
            print(f"✅ Saved {len(schemes)} schemes to {filename}")
        except Exception as e:
            print(f"❌ Error scraping {ministry}: {e}")

    driver.quit()
    print("🎉 Done! All ministry scheme files saved in 'central/' folder.")

if __name__ == "__main__":
    main()





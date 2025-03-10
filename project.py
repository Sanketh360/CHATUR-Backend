from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()  # Make sure you have ChromeDriver installed and in your PATH

query = "laptop"
file = 0

for i in range(0, 10):
    driver.get(f"https://www.amazon.in/s?k={query}&page={i}&xpid=kNktSQnNGctIE")

    elems = driver.find_elements(By.CLASS_NAME, "sg-col-inner")

    print(f"{len(elems)} items found")

    for elem in elems:
        d = elem.get_attribute("outerHTML")
        with open(f"data/{query}_{file}.html", "w", encoding="utf-8") as f:
            f.write(d)
        file += 1

    # print(elem.text)  # Uncomment to print the text content of each element

    time.sleep(11)  # Add a delay to avoid getting blocked

driver.close()




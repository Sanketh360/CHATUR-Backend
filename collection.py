from bs4 import BeautifulSoup
import os
import pandas as pd
import re

# Dictionary to store the data
d = {'title': [], 'price': [], 'link': []}

# Loop through all HTML files in the "data" directory
for file in os.listdir("data"):
    try:
        with open(f"data/{file}", "r", encoding="utf-8") as f:
            html_doc = f.read()
            soup = BeautifulSoup(html_doc, 'html.parser')

            # Extract all product containers
            products = soup.find_all("div", class_="s-result-item")

            for product in products:
                # Extract product title
                title_elem = product.find("h2") or product.find("span", class_="a-size-medium a-text-normal")
                title = title_elem.get_text(strip=True) if title_elem else None

                # Extract product price
                price_elem = product.find("span", class_="a-price-whole") or product.find("span", class_="a-offscreen")
                price = price_elem.get_text(strip=True) if price_elem else None

                # Extract product URL
                link_elem = product.find("a", class_="a-link-normal s-no-outline")
                link = "https://www.amazon.in" + link_elem["href"] if link_elem and "href" in link_elem.attrs else None

                # Only add to dictionary if all fields are present
                if title and price and link:
                    d['title'].append(title)
                    d['price'].append(price)
                    d['link'].append(link)

    except Exception as e:
        print(f"Error processing {file}: {e}")

# Convert to DataFrame and save it to a JSON file
df = pd.DataFrame(d)

# Save only valid data to a JSON file
df.to_json('data.json', orient='records', lines=True)

# Print only valid products (those with title, price, and link)
pd.set_option('display.max_rows', None)
pd.set_option('display.max_colwidth', None)
print(df)

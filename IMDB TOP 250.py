from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import sys

# Fix Unicode print issue for Windows terminals
sys.stdout.reconfigure(encoding='utf-8')


def create_driver(headless=True):
    """Setup Chrome WebDriver."""
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


def scrape_imdb_top_250():
    print("🚀 Starting IMDb Movie Scraper...")
    driver = create_driver(headless=True)
    driver.get("https://www.imdb.com/chart/top")

    # Close cookie popup if it appears
    try:
        WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button#onetrust-accept-btn-handler"))
        ).click()
        print("✅ Cookie popup closed.")
    except:
        pass

    # Wait for movies to load
    WebDriverWait(driver, 15).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item"))
    )

    rows = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")
    print(f"Found {len(rows)} movies... extracting data.")
    movies = []

    for i, row in enumerate(rows, 1):
        try:
            title = row.find_element(By.CSS_SELECTOR, "h3.ipc-title__text").text.split(". ", 1)[-1]
            year = row.find_element(By.CSS_SELECTOR, "span.cli-title-metadata-item").text
            rating = row.find_element(By.CSS_SELECTOR, "span.ipc-rating-star--rating").text
            url = row.find_element(By.CSS_SELECTOR, "a.ipc-title-link-wrapper").get_attribute("href")

            movies.append({
                "Rank": i, "Title": title, "Year": year,
                "Rating": rating, "URL": url
            })
        except Exception:
            continue

    driver.quit()

    df = pd.DataFrame(movies)
    df.to_csv("IMDb_Top_250.csv", index=False, encoding="utf-8-sig")
    print(f"🎉 Scraping complete! {len(df)} movies saved to IMDb_Top_250.csv")


if __name__ == "__main__":
    scrape_imdb_top_250()

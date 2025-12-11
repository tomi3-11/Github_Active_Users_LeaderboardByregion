from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import requests

def get_users_by_country(country, limit=30):
    url = "https://api.github.com/search/users"
    params = {
        "q": f"location:{country}",
        "per_page": limit,
        "sort": "followers"
    }
    return requests.get(url, params=params).json()["items"]

def get_contributions(username):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36")
    
    # Create WebDriver (requires chromedriver in PATH or specify Service)
    service = Service()  # if chromedriver in PATH
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        driver.get(f"https://github.com/{username}")
        
        # Wait until the element with id 'js-contribution-activity-description' is present (or until timeout)
        wait = WebDriverWait(driver, timeout=15)
        wait.until(EC.presence_of_element_located((By.ID, "js-contribution-activity-description")))
        
        # Alternatively you can wait for other elements, or use a small sleep
        # time.sleep(3)
        
        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        
        contrib_section = soup.select_one('#js-contribution-activity-description')
        if contrib_section is None:
            return None  # Not found — maybe user has no public contribution activity
        else:
            # return the text (or first N characters) or entire element
            return int(contrib_section.get_text().strip()[:3] )
    
    except Exception as e:
        print("Error during fetch:", e)
        return None
    finally:
        driver.quit()

def rank_country(country):
    devs = get_users_by_country(country)
    ranking = []

    for dev in devs:
        username = dev["login"]
        contributions = get_contributions(username)
        ranking.append((username, contributions))

    ranking.sort(key=lambda x: x[1], reverse=True)
    return ranking

print(rank_country("Kenya"))

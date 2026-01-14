import os
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import re

load_dotenv()

def scrape_ceo_insiders(ticker='WCP'):
    email = os.getenv('CEO_EMAIL')
    password = os.getenv('CEO_PASS')
    if not email or not password:
        raise ValueError("Set CEO_EMAIL and CEO_PASS in .env")

    options = Options()
    # options.add_argument('--headless')  # UNCOMMENT for production
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')

    driver = None
    try:
        print("Starting Chrome...")
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

        # Navigate + login
        print("Going to CEO.CA...")
        driver.get('https://ceo.ca')
        time.sleep(5)

        # Wait + click Log In (JS rendered)
        print("Clicking login...")
        login_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//aside/section/div/div/button[contains(text(),'Log In') or @type='button']"))
        )
        login_btn.click()
        time.sleep(3)

        # Fill form with waits
        print("Filling credentials...")
        email_field = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".ModalLogin_form___ib9r > input:nth-child(1)"))
        )
        email_field.clear()
        email_field.send_keys(email)

        pass_field = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".ModalLogin_form___ib9r > input:nth-child(2)"))
        )
        pass_field.clear()
        pass_field.send_keys(password)

        submit_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".ModalLogin_chunkyButton__h5MTQ"))
        )
        submit_btn.click()
        time.sleep(7)  # Dashboard load

        # Verify login
        if 'user/login' in driver.current_url.lower():
            driver.save_screenshot('login_failed.png')
            raise ValueError("Login failed - check screenshot 'login_failed.png'")

        print("Login success! Scraping", ticker)

        # Ticker page
        url = f'https://ceo.ca/{ticker.lower()}'
        driver.get(url)
        time.sleep(5)

        print("Clicking SEDI fillings for", ticker)
        sedi_tab = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a.CompanyLinks_button__A7CIU:nth-child(1)"))
        )
        sedi_tab.click()
        time.sleep(3)

        table = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".TransactionsDetailTable_table__IG__u"))
        )

        # Get ALL data rows
        rows = table.find_elements(By.CSS_SELECTOR, "tr.TransactionsDetailTable_tableRow__l5vmP")

        data = []
        for i, row in enumerate(rows[:10], 1):
            try:
                cols = row.find_elements(By.TAG_NAME, 'td')

                record = {
                    'row_num': i,
                    'Date': cols[0].text.strip(),
                    'Insider': cols[1].text.strip(),
                    'Type': cols[2].text.strip(),
                    'Amount': cols[3].text.strip().replace(',', ''),
                    'New_Balance': cols[4].text.strip().replace(',', '')
                }
                data.append(record)
                print(f"Row {i}: {record['Insider']} {record['Type']} {record['Amount']} shares")

            except Exception as e:
                print(f"Row {i} failed: {e}")


        df = pd.DataFrame(data, columns=['Date', 'Insider', 'Type', 'Amount', 'New_Balance'])
        print(f"✅ Found {len(df)} records for {ticker}")
        return df

    except Exception as e:
        print(f"❌ Error: {e}")
        if driver:
            driver.save_screenshot('error.png')
            print("Screenshot saved: error.png")
        return pd.DataFrame()

    finally:
        if driver:
            driver.quit()


if __name__ == "__main__":
    df = scrape_ceo_insiders('WCP')
    print(df)
    df.to_csv('wcp_insiders.csv', index=False)
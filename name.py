import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

# ============== CONFIGURATION - MODIFY THESE ==============
LOGIN_URL = ""
USERNAME = ""
PASSWORD = ""
CSV_FILE_PATH = "questions.csv"  
LOGIN_USERNAME_FIELD = "id_username"  
LOGIN_PASSWORD_FIELD = "id_password"  
LOGIN_BUTTON_XPATH = "//input[@type='submit']"  

HTML_CODING_QUESTIONS_LINK_TEXT = "Html coding questions" 

SEARCH_INPUT_ID = "searchbar"  
SEARCH_BUTTON_XPATH = "//input[@type='submit']"

REGRESSION_META_URL_FIELD_ID = "id_visual_regression_metadata_str"  
SAVE_BUTTON_XPATH = "//input[@type='submit']"

WAIT_TIME = 10

def read_csv(file_path):
    """Read CSV file and return list of (question_id, meta_url) tuples"""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file, delimiter=',')
            next(csv_reader)  # Skip header row
            for row in csv_reader:
                if len(row) >= 2:
                    question_id = row[0].strip()
                    meta_url = row[1].strip()
                    data.append((question_id, meta_url))
        print(f"✓ Loaded {len(data)} rows from CSV")
        return data
    except Exception as e:
        print(f"✗ Error reading CSV: {e}")
        return []


def login(driver, wait):
    """Login to Django backend"""
    try:
        print("\n→ Logging in...")
        driver.get(LOGIN_URL)
        username_field = wait.until(
            EC.presence_of_element_located((By.ID, LOGIN_USERNAME_FIELD))
        )
        username_field.clear()
        username_field.send_keys(USERNAME)
        password_field = driver.find_element(By.ID, LOGIN_PASSWORD_FIELD)
        password_field.clear()
        password_field.send_keys(PASSWORD)
        login_button = driver.find_element(By.XPATH, LOGIN_BUTTON_XPATH)
        login_button.click()
        
        time.sleep(3)  
        print("✓ Login successful")
        return True
    except Exception as e:
        print(f"✗ Login failed: {e}")
        return False


def navigate_to_html_questions(driver, wait):
    """Navigate to HTML coding questions section from home page"""
    try:
        print("\n→ Navigating to HTML Coding Questions...")
        try:
            html_link = wait.until(
                EC.element_to_be_clickable((By.LINK_TEXT, HTML_CODING_QUESTIONS_LINK_TEXT))
            )
            html_link.click()
        except:
            html_link = wait.until(
                EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "HTML"))
            )
            html_link.click()
        
        time.sleep(2)  
        print("✓ Navigated to HTML Coding Questions page")
        return True
    except Exception as e:
        print(f"✗ Failed to navigate to HTML questions: {e}")
        return False


def search_question(driver, wait, question_id):
    """Search for a specific question ID"""
    try:
        print(f"\n→ Searching for Question ID: {question_id}")
        search_input = wait.until(
            EC.presence_of_element_located((By.ID, SEARCH_INPUT_ID))
        )
        search_input.clear()
        search_input.send_keys(question_id)
        search_button = driver.find_element(By.XPATH, SEARCH_BUTTON_XPATH)
        search_button.click()
        
        time.sleep(2)  
        question_link_xpath = f"//a[contains(text(), '{question_id}')]"
        question_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, question_link_xpath))
        )
        question_link.click()
        
        time.sleep(2) 
        print(f"✓ Opened Question ID: {question_id}")
        return True
    except Exception as e:
        print(f"✗ Failed to search/open question {question_id}: {e}")
        return False


def update_regression_meta_url(driver, wait, meta_url):
    """Update the regression meta URL field and save"""
    try:
        print(f"→ Updating regression meta URL...")
        meta_url_field = wait.until(
            EC.presence_of_element_located((By.ID, REGRESSION_META_URL_FIELD_ID))
        )
        meta_url_field.clear()
        meta_url_field.send_keys(meta_url)
        save_button = driver.find_element(By.XPATH, SAVE_BUTTON_XPATH)
        save_button.click()
        
        time.sleep(2) 
        print(f"✓ Successfully updated with: {meta_url}")
        return True
    except Exception as e:
        print(f"✗ Failed to update meta URL: {e}")
        return False


def main():
    """Main automation function"""
    csv_data = read_csv(CSV_FILE_PATH)
    if not csv_data:
        print("No data to process. Exiting.")
        return

    print("\n→ Starting Chrome browser...")
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    wait = WebDriverWait(driver, WAIT_TIME)
    
    try:
        if not login(driver, wait):
            print("Cannot proceed without successful login.")
            return
        if not navigate_to_html_questions(driver, wait):
            print("Cannot proceed without accessing HTML questions page.")
            return

        success_count = 0
        fail_count = 0
        
        for idx, (question_id, meta_url) in enumerate(csv_data, 1):
            print(f"\n{'='*60}")
            print(f"Processing {idx}/{len(csv_data)}: Question ID = {question_id}")
            print(f"{'='*60}")

            if search_question(driver, wait, question_id):
                if update_regression_meta_url(driver, wait, meta_url):
                    success_count += 1
                else:
                    fail_count += 1
            else:
                fail_count += 1
            driver.back()  
            time.sleep(1)
            driver.back() 
            time.sleep(1)
        print(f"\n{'='*60}")
        print(f"SUMMARY")
        print(f"{'='*60}")
        print(f"Total processed: {len(csv_data)}")
        print(f"✓ Successful: {success_count}")
        print(f"✗ Failed: {fail_count}")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
    
    finally:
        print("\n→ Closing browser in 5 seconds...")
        time.sleep(5)
        driver.quit()
        print("✓ Done!")


if __name__ == "__main__":
    main()
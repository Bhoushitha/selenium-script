import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ============== CONFIGURATION - MODIFY THESE ==============
LOGIN_URL = ""
USERNAME = ""
PASSWORD = ""

INPUT_CSV_FILE_PATH = "questions.csv"  
OUTPUT_CSV_FILE_PATH = "questions_output.csv"

LOGIN_USERNAME_FIELD = "id_username"  
LOGIN_PASSWORD_FIELD = "id_password"  
LOGIN_BUTTON_XPATH = "//input[@type='submit']"  

QUESTIONS_LINK_TEXT = "Questions" 

SEARCH_INPUT_ID = "searchbar"  
SEARCH_BUTTON_XPATH = "//input[@type='submit']"

# Field IDs for data extraction
QUESTION_CONTENT_ID = "id_content"
OPTION_1_ID = "id_option_set-0-content"
OPTION_2_ID = "id_option_set-1-content"
OPTION_3_ID = "id_option_set-2-content"
OPTION_4_ID = "id_option_set-3-content"

WAIT_TIME = 10


def read_csv(file_path):
    """Read CSV file and return list of question IDs"""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file, delimiter=',')
            next(csv_reader)  # Skip header row
            for row in csv_reader:
                if len(row) >= 1:
                    question_id = row[0].strip()
                    data.append(question_id)
        print(f"✓ Loaded {len(data)} question IDs from CSV")
        return data
    except Exception as e:
        print(f"✗ Error reading CSV: {e}")
        return []


def write_csv_header(file_path):
    """Write header row to output CSV"""
    try:
        with open(file_path, 'w', encoding='utf-8', newline='') as file:
            csv_writer = csv.writer(file)
            csv_writer.writerow(['Question ID', 'Question Content', 'Option 1', 'Option 2', 'Option 3', 'Option 4'])
        return True
    except Exception as e:
        print(f"✗ Error writing CSV header: {e}")
        return False


def write_csv_row(file_path, data):
    """Write a data row to output CSV"""
    try:
        with open(file_path, 'a', encoding='utf-8', newline='') as file:
            csv_writer = csv.writer(file)
            csv_writer.writerow(data)
        return True
    except Exception as e:
        print(f"✗ Error writing CSV row: {e}")
        return False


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


def navigate_to_questions(driver, wait):
    """Navigate to Questions section from home page"""
    try:
        print("\n→ Navigating to Questions...")
        try:
            questions_link = wait.until(
                EC.element_to_be_clickable((By.LINK_TEXT, QUESTIONS_LINK_TEXT))
            )
            questions_link.click()
        except:
            questions_link = wait.until(
                EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Question"))
            )
            questions_link.click()
        
        time.sleep(2)  
        print("✓ Navigated to Questions page")
        return True
    except Exception as e:
        print(f"✗ Failed to navigate to Questions: {e}")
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


def extract_question_data(driver, wait, question_id):
    """Extract question content and options from the page"""
    try:
        print(f"→ Extracting question data...")
        
        # Extract question content
        question_content = ""
        try:
            content_field = wait.until(
                EC.presence_of_element_located((By.ID, QUESTION_CONTENT_ID))
            )
            # Try to get value from textarea/input or text content
            question_content = content_field.get_attribute('value') or content_field.text
            if question_content:
                print(f"✓ Found question content ({len(question_content)} chars)")
        except Exception as e:
            print(f"⚠ Could not find question content: {e}")
        
        # Extract options
        options = []
        option_ids = [OPTION_1_ID, OPTION_2_ID, OPTION_3_ID, OPTION_4_ID]
        
        for idx, option_id in enumerate(option_ids, 1):
            try:
                option_field = driver.find_element(By.ID, option_id)
                option_value = option_field.get_attribute('value') or option_field.text
                options.append(option_value if option_value else "")
                if option_value:
                    print(f"✓ Found Option {idx} ({len(option_value)} chars)")
            except Exception as e:
                print(f"⚠ Could not find Option {idx}: {e}")
                options.append("")
        
        # Ensure we have exactly 4 options
        while len(options) < 4:
            options.append("")
        
        print(f"✓ Successfully extracted data for Question ID: {question_id}")
        return [question_id, question_content] + options[:4]
        
    except Exception as e:
        print(f"✗ Failed to extract question data: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main automation function"""
    # Validate configuration
    if not LOGIN_URL or not USERNAME or not PASSWORD:
        print("✗ Please configure LOGIN_URL, USERNAME, and PASSWORD in the script")
        return
    
    question_ids = read_csv(INPUT_CSV_FILE_PATH)
    if not question_ids:
        print("No question IDs to process. Exiting.")
        return

    # Initialize output CSV with headers
    if not write_csv_header(OUTPUT_CSV_FILE_PATH):
        print("Failed to create output CSV file. Exiting.")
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
        
        if not navigate_to_questions(driver, wait):
            print("Cannot proceed without accessing Questions page.")
            return

        success_count = 0
        fail_count = 0
        
        for idx, question_id in enumerate(question_ids, 1):
            print(f"\n{'='*60}")
            print(f"Processing {idx}/{len(question_ids)}: Question ID = {question_id}")
            print(f"{'='*60}")

            if search_question(driver, wait, question_id):
                question_data = extract_question_data(driver, wait, question_id)
                if question_data:
                    if write_csv_row(OUTPUT_CSV_FILE_PATH, question_data):
                        success_count += 1
                        print(f"✓ Data written to CSV successfully")
                    else:
                        fail_count += 1
                else:
                    fail_count += 1
                    # Write row with empty data to track failed extractions
                    write_csv_row(OUTPUT_CSV_FILE_PATH, [question_id, "", "", "", "", ""])
            else:
                fail_count += 1
                # Write row with empty data to track failed searches
                write_csv_row(OUTPUT_CSV_FILE_PATH, [question_id, "", "", "", "", ""])
            
            # Navigate back to questions list
            driver.back()  
            time.sleep(1)
            driver.back() 
            time.sleep(1)
        
        print(f"\n{'='*60}")
        print(f"SUMMARY")
        print(f"{'='*60}")
        print(f"Total processed: {len(question_ids)}")
        print(f"✓ Successful: {success_count}")
        print(f"✗ Failed: {fail_count}")
        print(f"Output saved to: {OUTPUT_CSV_FILE_PATH}")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n→ Closing browser in 5 seconds...")
        time.sleep(5)
        driver.quit()
        print("✓ Done!")


if __name__ == "__main__":
    main()
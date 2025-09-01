# Instagram Login Automation using Selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import pandas as pd

# Example usage
# if __name__ == "__main__":
#     username = input("Enter Instagram username: ")
#     password = input("Enter Instagram password: ")
#     instagram_login(username, password)
# Instagram Web Scraping with Selenium using XPath
# WARNING: Use responsibly and in compliance with ToS and local laws

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import re
from datetime import datetime

# Method 1: XPath-based hashtag scraping with Selenium
def scrape_hashtag_xpath(hashtag, num_posts=20, debug=True):
    """
    Scrape hashtag posts using Selenium with XPath selectors
    """
    chrome_options = Options()
    if not debug:
      chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--enable-unsafe-swiftshader')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

    username_ig = input("Enter Instagram username: ")
    password_ig = input("Enter Instagram password: ")
    
    # Setup driver with automatic management
    try:
        # Try Selenium 4 approach
        from selenium.webdriver.chrome.service import Service
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
    except (TypeError, ImportError):
        # Fallback to Selenium 3
        driver_path = ChromeDriverManager().install()
        driver = webdriver.Chrome(executable_path=driver_path, options=chrome_options)
    
    wait = WebDriverWait(driver, 20)
    
    try:
        # url = f"https://www.instagram.com/explore/tags/{hashtag}/"
        url = f"https://www.instagram.com/explore/search/keyword/?q={hashtag}"
        print(f"Navigating to: {url}")
        
        driver.get(url)
        time.sleep(5)
        
        if debug:
            driver.save_screenshot(f"./selenium_debug_{hashtag}.png")
            print(f"Screenshot saved: selenium_debug_{hashtag}.png")
        
        # Check for login wall
        try:
            login_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Log in') or contains(text(), 'Sign up')]")
            if login_elements:
                print("⚠️  Login wall detected - results may be limited")
                try:
                    # accept_btn = driver.find_element(By.XPATH, '//button[contains(text(), "Allow essential and optional cookies")]')
                    # accept_btn.click()
                    time.sleep(2)
                     # Fill in username
                    user_input = driver.find_element(By.NAME, 'username')
                    user_input.clear()
                    user_input.send_keys(username_ig)

                    # Fill in password
                    pass_input = driver.find_element(By.NAME, 'password')
                    pass_input.clear()
                    pass_input.send_keys(password_ig)

                    # Click login button
                    login_btn = driver.find_element(By.XPATH, '//button[@type="submit"]')
                    login_btn.click()
                    time.sleep(5)  # Wait for login

                    driver.get(url)
                    time.sleep(5)

                except Exception:
                    print(f"Login attempt failed")
                    pass

           

        except:
            print("No login wall detected")
            pass
        
        # scroll to bottom to load posts
        body = driver.find_element(By.TAG_NAME, 'body')
        for _ in range(20):  # Adjust the range for more/less scrolling
            body.send_keys(Keys.END)
            time.sleep(2)  # Wait for new content to load

        # Progressive XPath strategies for finding posts
        post_urls = set()
        
        xpath_strategies = [
            # Strategy 1: Direct post links
            "//a[contains(@href, '/p/')]",
            # Strategy 2: Posts within articles
            "//article//a[contains(@href, '/p/')]",
            # Strategy 3: Main content posts
            "//main//a[contains(@href, '/p/')]",
            # Strategy 4: Grid posts
            "//div[contains(@style, 'grid')]//a[contains(@href, '/p/')]",
            # Strategy 5: Section posts
            "//section//a[contains(@href, '/p/')]",
            # Strategy 6: Role-based posts
            "//*[@role='button' or @role='link']//a[contains(@href, '/p/')]"
        ]
        
        for i, xpath in enumerate(xpath_strategies):
            print(f"Strategy {i+1}: {xpath}")
            
            try:
                elements = driver.find_elements(By.XPATH, xpath)
                print(f"Found {len(elements)} elements")
                
                if elements:
                    for element in elements[:num_posts]:
                        try:
                            href = element.get_attribute('href')
                            if href:
                                post_urls.add(href)
                        except:
                            continue
                    
                    if post_urls:
                        print(f"✅ Success with strategy {i+1}: {len(post_urls)} posts")
                        break
                        
            except Exception as e:
                print(f"❌ Strategy {i+1} failed: {e}")
                continue
        
        # If no posts found, try scrolling
        if not post_urls:
            print("No posts found, trying scrolling approach...")
            
            for scroll in range(5):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)
                
                # Try finding posts after scroll
                try:
                    elements = driver.find_elements(By.XPATH, "//a[contains(@href, '/p/')]")
                    print(f"After scroll {scroll+1}: {len(elements)} elements")
                    
                    for element in elements:
                        href = element.get_attribute('href')
                        if href:
                            post_urls.add(href)
                    
                    if len(post_urls) >= num_posts:
                        break
                        
                except Exception as e:
                    print(f"Scroll {scroll+1} error: {e}")
        
        # Convert to list and limit
        final_urls = list(post_urls)[:num_posts]
        print(f"Total unique posts found: {len(final_urls)}")
        
        # Extract detailed data for each post
        posts_data = []
        
        for i, post_url in enumerate(final_urls):
            try:
                print(f"Processing post {i+1}/{len(final_urls)}")
                driver.get(post_url)
                time.sleep(3)
                
                post_data = extract_post_data_xpath_selenium(driver, post_url, hashtag)
                posts_data.append(post_data)
                
                # Rate limiting
                time.sleep(2)
                
            except Exception as e:
                print(f"Error processing post {i+1}: {e}")
                continue
        
        # Sort by engagement score
        posts_data.sort(key=lambda x: x.get('engagement_score', 0), reverse=True)
        return posts_data
        
    finally:
        driver.quit()

def extract_post_data_xpath_selenium(driver, post_url, hashtag):
    """
    Extract post data using Selenium XPath
    """
    post_data = {
        'hashtag': hashtag,
        'url': post_url,
        'likes': 0,
        'comments': 0,
        'caption': '',
        'timestamp': '',
        'hashtags': [],
        'engagement_score': 0
    }
    
    wait = WebDriverWait(driver, 10)
    
    try:
        # XPath for likes - multiple strategies
        like_xpaths = [
            "//button[contains(@aria-label, 'like')]//span[re:match(text(), '^[0-9,]+$')]",
            "//span[contains(text(), 'like')]//preceding::span[re:match(text(), '^[0-9,]+$')][1]",
            "//span[contains(text(), 'like')]//following::span[re:match(text(), '^[0-9,]+$')][1]",
            "//button//span[re:match(text(), '^[0-9,]+$')]",
            "//*[contains(@aria-label, 'like')]//span[string-length(text()) > 0 and string-length(text()) < 10]"
        ]
        
        for xpath in like_xpaths:
            try:
                # Selenium doesn't support regex in XPath, so we'll modify approach
                if 're:match' in xpath:
                    # Use simpler XPath and filter with Python
                    simple_xpath = xpath.replace("[re:match(text(), '^[0-9,]+$')]", "[text()]")
                    elements = driver.find_elements(By.XPATH, simple_xpath)
                    
                    for element in elements:
                        text = element.text.strip()
                        if re.match(r'^[\d,]+$', text):
                            post_data['likes'] = int(text.replace(',', ''))
                            break
                else:
                    element = driver.find_element(By.XPATH, xpath)
                    if element:
                        text = element.text.strip()
                        numbers = re.findall(r'[\d,]+', text)
                        if numbers:
                            post_data['likes'] = int(numbers[0].replace(',', ''))
                            break
            except NoSuchElementException:
                continue
            except Exception as e:
                continue
        
        # XPath for comments
        comment_xpaths = [
            "//a[contains(@href, '/comments/')]//span",
            "//*[contains(text(), 'comment')]//span",
            "//*[contains(text(), 'View all')]//span",
            "//span[contains(text(), 'comment')]"
        ]
        
        for xpath in comment_xpaths:
            try:
                elements = driver.find_elements(By.XPATH, xpath)
                for element in elements:
                    text = element.text.strip()
                    if 'comment' in text.lower():
                        numbers = re.findall(r'[\d,]+', text)
                        if numbers:
                            post_data['comments'] = int(numbers[0].replace(',', ''))
                            break
                if post_data['comments'] > 0:
                    break
            except:
                continue
        
        # XPath for caption
        caption_xpaths = [
            "//meta[@property='og:description']",
            "//article//h1//following-sibling::div//span[string-length(text()) > 10]",
            "//article//span[string-length(text()) > 20]",
            "//div[contains(@data-testid, 'post-caption')]//span"
        ]
        
        for xpath in caption_xpaths:
            try:
                if 'meta' in xpath:
                    element = driver.find_element(By.XPATH, xpath)
                    caption = element.get_attribute('content')
                else:
                    element = driver.find_element(By.XPATH, xpath)
                    caption = element.text
                
                if caption and len(caption) > 10:
                    post_data['caption'] = caption
                    # Extract hashtags
                    post_data['hashtags'] = re.findall(r'#\w+', caption)
                    break
                    
            except:
                continue
        
        # XPath for timestamp
        time_xpaths = [
            "//time[@datetime]",
            "//time[@title]",
            "//article//time"
        ]
        
        for xpath in time_xpaths:
            try:
                element = driver.find_element(By.XPATH, xpath)
                timestamp = element.get_attribute('datetime') or element.get_attribute('title') or element.text
                if timestamp:
                    post_data['timestamp'] = timestamp
                    break
            except:
                continue
        
        # Calculate engagement score
        post_data['engagement_score'] = post_data['likes'] + (post_data['comments'] * 5)
        
    except Exception as e:
        print(f"Error extracting post data: {e}")
    
    return post_data

# Simple function to test specific hashtag
def test_single_hashtag(hashtag):
    """
    Simple test function for a single hashtag
    """
    print(f"Testing #{hashtag} with Selenium XPath...")
    
    # Try different methods
    methods = [
        ("Standard XPath", lambda: scrape_hashtag_xpath(hashtag, 100, debug=False)),
    ]
    
    for method_name, method_func in methods:
        try:
            print(f"\n--- {method_name} ---")
            result = method_func()
            print(f"✅ {method_name}: {len(result)} posts")

            df = pd.DataFrame(result)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            df.to_excel(f'results-{hashtag}-{timestamp}.xlsx', sheet_name=hashtag)
            
            if result and isinstance(result[0], dict):
                # Show engagement stats
                total_likes = sum(post.get('likes', 0) for post in result)
                total_comments = sum(post.get('comments', 0) for post in result)
                print(f"   Total engagement: {total_likes} likes, {total_comments} comments")
            
        except Exception as e:
            print(f"❌ {method_name}: {e}")

# Example execution
if __name__ == "__main__":
    # Quick single hashtag test
    test_single_hashtag("aksi")

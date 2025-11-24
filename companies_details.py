"""
LogiMAT Exhibitor Scraper

A web scraper that extracts exhibitor information from the LogiMAT trade fair directory.
Collects company details including contact information and product categories.

Author: Your Name
License: MIT
"""

import csv
import time
from playwright.sync_api import sync_playwright


def scrape_companies(num_items):
    """
    Scrape exhibitor information from LogiMAT trade fair directory.
    
    Args:
        num_items (int): Number of companies to scrape
        
    Returns:
        None. Writes results to 'companies.csv' in the current directory.
        
    The function will:
    - Navigate to the LogiMAT exhibitor directory
    - Load the specified number of companies
    - Extract contact details and categories
    - Save data to CSV format
    """
    with sync_playwright() as p:
        # Configure browser with anti-detection measures
        browser = p.firefox.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                '--window-size=1366,768'
            ],
            slow_mo=100  # Add slight delay between actions
        )

        context = browser.new_context(
            java_script_enabled=True,
            ignore_https_errors=True,
            viewport={'width': 1366, 'height': 768}
        )

        page = context.new_page()
        
        try:
            # Navigate with extended timeout and different wait strategy
            print("Navigating to page...")
            page.goto(
                'https://www.logimat-messe.de/en/fair/exhibitor-directory#/search/f=h-entity_orga;v_sg=0;v_fg=0;v_fpa=ALL:',
                timeout=120000,
                wait_until="networkidle"
            )

            # Check for anti-bot challenges
            if "challenge" in page.url.lower():
                raise Exception("Anti-bot challenge detected!")

            # Wait for main content with retry logic
            print("Waiting for page content...")
            try:
                page.wait_for_selector('.EWP5KKC-e-I', state="attached", timeout=40000)
            except Exception as e:
                page.screenshot(path='page_error.png')
                print("Failed to load main content. Possible reasons:")
                print("- Website structure changed")
                print("- Anti-bot protection triggered")
                print("- Network issues")
                print("Saved screenshot: page_error.png")
                return

            # Load all companies
            print("Loading all companies...")
            show_more_selector = 'div.EWP5KKC-u-c:has-text("Show more")'
            loaded_count = 0
            
            while True:
                current_items = page.query_selector_all('.EWP5KKC-w-Q')
                if len(current_items) >= num_items or len(current_items) == loaded_count:
                    break
                
                loaded_count = len(current_items)
                show_more = page.query_selector(show_more_selector)
                
                if show_more:
                    try:
                        show_more.click()
                        page.wait_for_function(
                            f"document.querySelectorAll('.EWP5KKC-w-Q').length > {loaded_count}",
                            timeout=10000
                        )
                        time.sleep(1)  # Add short delay
                    except:
                        break
                else:
                    break

            # Get company elements
            companies = page.query_selector_all('.EWP5KKC-w-Q')[:num_items]
            print(f"Found {len(companies)} companies to scrape")
            
            data = []
            
            for index, company in enumerate(companies):
                try:
                    print(f"Processing company {index+1}/{len(companies)}")
                    # Extract name
                    name = company.inner_text().strip()
                    
                    # Open detail view
                    company.click()
                    page.wait_for_selector('#onlineGuidePopup', state='visible', timeout=10000)
                    
                    # Wait for content to load
                    time.sleep(1)
                    
                    # Extract details with improved selectors
                    contact_block = page.query_selector('.EWP5KKC-y-Gb')
                    
                    # Check if contact block exists, skip if not
                    if not contact_block:
                        print(f"  Warning: No contact information found for company {index+1}, skipping...")
                        continue
                    
                    # Street Address
                    street_element = contact_block.query_selector('[itemprop="streetAddress"] .gwt-Label')
                    street = street_element.inner_text().strip() if street_element else ''
                    
                    # Zip Code
                    zip_element = contact_block.query_selector('[itemprop="postalCode"]')
                    zip_code = zip_element.inner_text().strip() if zip_element else ''
                    
                    # City
                    city_element = contact_block.query_selector('[itemprop="addressLocality"]')
                    city = city_element.inner_text().strip() if city_element else ''
                    
                    # Country
                    country_element = contact_block.query_selector('[itemprop="addressCountry"]')
                    country = country_element.inner_text().strip() if country_element else ''
                    
                    # Email - check both href and text content
                    email = ''
                    email_element = contact_block.query_selector('a[href^="mailto:"]')
                    if email_element:
                        email = email_element.get_attribute('href').replace('mailto:', '')
                    else:
                        # Try finding email by text (handles format like: info<span>@</span>1atapes.de)
                        email_link = contact_block.query_selector('.EWP5KKC-y-nb:has-text("Email:") a.gwt-Anchor')
                        if email_link:
                            email = email_link.inner_text().strip()
                    
                    # Categories - extract just the category names
                    category_elements = page.query_selector_all('.EWP5KKC-y-oc+ .EWP5KKC-y-oc .EWP5KKC-y-H')
                    categories = ', '.join([cat.inner_text().strip() for cat in category_elements]) if category_elements else ''

                    data.append({
                        'Company Name': name,
                        'Street Address': street,
                        'Zip Code': zip_code,
                        'City': city,
                        'Country': country,
                        'Email': email,
                        'Categories': categories
                    })

                except Exception as e:
                    print(f"Error processing company {index+1}: {str(e)}")
                    page.screenshot(path=f'error_company_{index+1}.png')
                finally:
                    # Close popup with multiple attempts
                    try:
                        # Try clicking close button first
                        close_button = page.query_selector('.EWP5KKC-y-l')
                        if close_button:
                            close_button.click()
                        else:
                            # Fallback to Escape key
                            page.keyboard.press('Escape')
                        
                        # Wait for popup to hide with extended timeout
                        page.wait_for_selector('#onlineGuidePopup', state='hidden', timeout=5000)
                    except Exception as close_error:
                        print(f"Warning: Popup didn't close properly, attempting to continue anyway...")
                        # Force close by pressing Escape multiple times
                        for _ in range(3):
                            page.keyboard.press('Escape')
                            time.sleep(0.3)
                    
                    time.sleep(0.5)

            # Save results
            print("Saving results to CSV...")
            with open('companies.csv', 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['Company Name', 'Street Address', 'Zip Code', 'City', 'Country', 'Email', 'Categories']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)

            print("Scraping completed successfully!")

        except Exception as e:
            print(f"Critical error: {str(e)}")
            page.screenshot(path='fatal_error.png')
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    try:
        num_items = int(input("Enter number of items to scrape: "))
        scrape_companies(num_items)
    except ValueError:
        print("Please enter a valid number")
# LogiMAT Exhibitor Scraper

A Python web scraper that extracts exhibitor information from the LogiMAT trade fair directory. Built with Playwright for reliable browser automation and data extraction.

## Features

- 🎯 Extracts company contact information (name, address, email)
- 🏷️ Captures product categories for each exhibitor
- 💾 Exports data to CSV format
- 🔄 Handles popup dialogs and dynamic content
- 🛡️ Includes anti-detection measures
- ⚠️ Robust error handling and logging

## Data Extracted

For each company, the scraper collects:

- Company Name
- Street Address
- Zip Code
- City
- Country
- Email
- Product Categories

## Prerequisites

- Python 3.8 or higher
- Firefox browser (used by Playwright)

## Installation

1. Clone this repository:

```bash
git clone https://github.com/yourusername/logimat-scraper.git
cd logimat-scraper
```

2. Install required packages:

```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:

```bash
playwright install firefox
```

## Usage

Run the scraper:

```bash
python companies_details.py
```

You'll be prompted to enter the number of companies to scrape:

```
Enter number of items to scrape: 10
```

The scraper will:

1. Navigate to the LogiMAT exhibitor directory
2. Load the specified number of companies
3. Extract details from each company's profile
4. Save results to `companies.csv`

## Output

The script generates a `companies.csv` file with the following columns:

| Column         | Description                                  |
| -------------- | -------------------------------------------- |
| Company Name   | Legal name of the exhibitor                  |
| Street Address | Street address                               |
| Zip Code       | Postal code                                  |
| City           | City name                                    |
| Country        | Country                                      |
| Email          | Contact email address                        |
| Categories     | Product/service categories (comma-separated) |

## Configuration

You can modify these settings in the script:

- **Browser visibility**: Change `headless=False` to `headless=True` for background execution
- **Timeout values**: Adjust timeout parameters for slower connections
- **Delay between actions**: Modify `slow_mo=100` value

## Error Handling

The scraper includes:

- Screenshots on errors (saved as `error_company_X.png`)
- Automatic retry mechanism for popup closing
- Graceful handling of missing data fields
- Detailed console logging

## Limitations

- Requires active internet connection
- Scraping speed depends on network performance
- Website structure changes may require selector updates
- Respects website's loading times with built-in delays

## Acknowledgments

- Built with [Playwright](https://playwright.dev/)
- Data structure follows schema.org standards

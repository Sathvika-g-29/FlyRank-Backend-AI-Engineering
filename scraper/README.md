# A9 - The Polite Scraper

A polite Python scraping pipeline for Books to Scrape.

## 1. Target Classification

**Target Website:** https://books.toscrape.com/

**Purpose:** Books to Scrape is a public practice sandbox designed for people learning and testing web scraping.

**Scraping Scope:** Only the first three catalogue pages will be processed. These pages contain 20 books each, giving us 60 book detail pages.

**Data to Collect:**
- Book title
- Product URL
- Price
- Availability
- Star rating
- Description
- Source catalogue page
- Fetch timestamp

**Robots.txt Check:**

Requested: https://books.toscrape.com/robots.txt

Result: HTTP 404 Not Found (no robots file found).

A missing robots.txt file is not automatic permission to scrape. The target's stated purpose as a practice sandbox is also considered.

**Politeness:** Requests will use an identifying User-Agent, a timeout, caching during development, and at least 500 ms between real requests.

I will not reuse this code on another site without checking its rules and terms first.

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import time

DELHI_HIGH_COURT_URL = "https://delhihighcourt.nic.in/app/case-number"

def fetch_case_data(case_type, case_number, filing_year):
    """
    Opens the Delhi High Court case-number search page, fills fields,
    waits for the user to solve captcha manually, then extracts the first result row.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # visible so user can solve captcha
        page = browser.new_page()
        page.goto(DELHI_HIGH_COURT_URL, timeout=60000)

        # Select case type: use the visible text match
        # The select box is standard <select>, so we can set its value by matching option text.
        try:
            # Wait for the case type dropdown
            page.wait_for_selector("select[name='case_type']", timeout=10000)
        except PlaywrightTimeoutError:
            browser.close()
            raise Exception("Case type dropdown not found on the page (layout may have changed).")

        # Choose case type by visible text.
        # We'll look up the option whose innerText contains the provided case_type (case-insensitive).
        options = page.query_selector_all("select[name='case_type'] option")
        matched_value = None
        for opt in options:
            txt = opt.inner_text().strip()
            if case_type.strip().lower() in txt.lower():
                matched_value = opt.get_attribute("value")
                break
        if not matched_value:
            browser.close()
            raise Exception(f"Case type '{case_type}' not found in dropdown (you can use abbreviations like WP, CA, etc.).")
        page.select_option("select[name='case_type']", matched_value)

        # Fill case number
        page.fill("input[name='case_no']", case_number)

        # Select year
        page.select_option("select[name='year']", filing_year)

        # At this point captcha is visible. Pause to let user solve it manually.
        print("\n=== ACTION REQUIRED ===")
        print("A browser window has opened. Please manually enter the CAPTCHA and click Submit on the Delhi High Court page.")
        print("After submitting, wait until results appear, then come back here and press ENTER to continue extraction.")
        input("Press ENTER after you've solved CAPTCHA and the result row is visible in the browser...")

        # Wait briefly for the result to load (adjust if needed)
        try:
            # The results show up in a table; wait for first result row
            page.wait_for_selector("table tbody tr", timeout=15000)
        except PlaywrightTimeoutError:
            browser.close()
            raise Exception("No result row appeared after CAPTCHA submission. Check case details or site availability.")

        # Grab the first row
        first_row = page.query_selector("table tbody tr")
        if not first_row:
            browser.close()
            raise Exception("No case found / result row missing.")

        # Extract columns (example: Case No, Date of Judgment/Order, Party)
        cells = first_row.query_selector_all("td")
        def safe_text(el):
            return el.inner_text().strip() if el else ""

        case_no = safe_text(cells[1]) if len(cells) > 1 else ""
        judgment_date = safe_text(cells[2]) if len(cells) > 2 else ""
        party_info = safe_text(cells[3]) if len(cells) > 3 else ""

        # Try to find link to view details or order (if exists)
        latest_order_pdf = None
        # Sometimes there's a view button or link in first row
        view_button = first_row.query_selector("a")
        if view_button:
            # Click and then try to find PDF link on the detail pane
            view_button.click()
            time.sleep(1.5)  # small wait for detail panel
            # Look for PDF links (e.g., orders/judgments)
            pdf_link = page.query_selector("a[href$='.pdf']")
            if pdf_link:
                latest_order_pdf = pdf_link.get_attribute("href")

        # Fallback: if no PDF found, leave as None or placeholder
        if not latest_order_pdf:
            latest_order_pdf = "N/A (no PDF link detected or needs deeper navigation)"

        browser.close()

        return {
            'case_type': case_type,
            'case_number': case_number,
            'filing_year': filing_year,
            'parties': party_info,
            'filing_date': judgment_date,
            'next_hearing': "N/A (not on this listing)",
            'latest_order_pdf': latest_order_pdf
        }

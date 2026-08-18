import time
import argparse
from selenium import webdriver
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.common.exceptions import WebDriverException


def scan_spa_routes():
    parser = argparse.ArgumentParser(description="Python Directory Enumerator (Selenium)")
    parser.add_argument('-w', required=True, help="Path to the word list (e.g., common.txt)")
    parser.add_argument('-url', required=True, help="Destination URL (e.g., http://localhost:3000)")
    parser.add_argument('-spa', action='store_true', help="Enables hash routing (/#/) for SPAs such as the Juice Shop")
    parser.add_argument('-o', help="Optional output file for found routes (e.g., successful.txt)")

    args = parser.parse_args()

    successful_routes = []

    # Configuring Firefox Options for Headless Mode
    # firefox_options = FirefoxOptions()
    # firefox_options.add_argument("--headless")

    # Initialize WebDriver
    driver = webdriver.Firefox()

    print(f"[*] Starte Enumeration für: {args.url}")
    print(f"[*] Lese Wordlist: {args.w}\n")

    # Define ANSI color codes for the terminal
    ROT = "\033[91m"
    GRUEN = "\033[92m"
    BLAU = "\033[94m"
    STANDARD = "\033[0m"

    try:
        with open(args.w, "r", encoding="utf-8") as file:
            routes = [line.strip() for line in file if line.strip() and not line.startswith("#")]

        for route in routes:
            # route
            if not route.startswith("/"):
                route = "/" + route

            # Dynamic URL generation based on the -spa flag
            if args.spa:
                full_url = f"{args.url.rstrip('/')}/#{route}"
            else:
                full_url = f"{args.url.rstrip('/')}{route}"

            print(f"{BLAU}➜{STANDARD} Teste: {full_url}", end="\r", flush=True)

            try:
                driver.get(full_url)
                # Give the page's JavaScript time to finish rendering
                time.sleep(0.8)

                # Check if the criterion exists
                current_url = driver.current_url.lower()
                page_source = driver.page_source.lower()
                page_title = driver.title.lower()

                # Indicators of an Invalid Route
                error_indicators = ["page not found", "404", "could not be found", "fehler 404", "not found"]

                # Check whether an error message appears on the page
                has_error_text = any(indicator in page_source or indicator in page_title for indicator in error_indicators)

                # Differentiate Between Angular Sites Like Juice Shop and Others
                if args.spa:
                    # SPA mode (e.g., Juice Shop): A route is INCORRECT if it forces to the home page or search page
                    # We check whether the original route is still included in the current browser URL
                    if route.lower() not in current_url and route.lower() not in ["/", "/search"]:
                        # Overwrites the test line with the red cross on the same line
                        print(f"{ROT}✖ Incorrect:{STANDARD} {full_url}", flush=True)
                    elif has_error_text:
                        print(f"{ROT}✖ Incorrect (error message):{STANDARD} {full_url}", flush=True)
                    else:
                        # Overwrites the test line with the green check mark on the same line
                        print(f"{GRUEN}✔ OK - The SPA route exists:{STANDARD} {full_url}", flush=True)
                        successful_routes.append(full_url)
                else:
                    # NORMAL MODE (Standard Web Pages):
                    # A route is INCORRECT if a typical 404 message is found
                    if has_error_text:
                        print(f"{ROT}✖ Incorrect:{STANDARD} {full_url}", flush=True)
                    else:
                        print(f"{GRUEN}✔ OK - Route exists:{STANDARD} {full_url}", flush=True)
                        successful_routes.append(full_url)

            except WebDriverException:
                print(f"{ROT}✖ Error during execution: {STANDARD} {full_url}", flush=True)

    except FileNotFoundError:
        print(f"[!] Error: The word list at '{args.w}' was not found.")
    finally:
        # Close the browser session properly
        driver.quit()
        print("\n[*] Scan complete.")

        # Displaying and Storing Results
        print(f"\n[*] A total of {len(successful_routes)} valid routes were found.")

        output_file = args.o if args.o else "found_routes.tx"

        if successful_routes:
            try:
                with open(output_file, "w", encoding="utf-8") as out:
                    for r in successful_routes:
                        out.write(r + "\n")
                print(f"[+] All successful routes have been saved to '{output_file}'!")
            except Exception as e:
                print(f"[!] Error writing the file: {e}")


if __name__ == "__main__":
    scan_spa_routes()

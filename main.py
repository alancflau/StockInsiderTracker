from scraper import scrape_ceo_insiders  # Imports the function
import pandas as pd

def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


# Test call
if __name__ == "__main__":
    df = scrape_ceo_insiders('TOU')
    print(df)
    df.to_csv('wcp_insiders.csv', index=False)
# See PyCharm help at https://www.jetbrains.com/help/pycharm/



# Summary: This module contains the user interface and logic for a console-based version of the stock manager program.

from datetime import datetime
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart
from os import path
import stock_data


#main menu loop
def main_menu(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer ---")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Add Daily Stock Data (Date, Price, Volume)")
        print("3 - Show Report")
        print("4 - Show Chart")
        print("5 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "5", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Stock Analyzer ---")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            add_stock_data(stock_list)
        elif option == "3":
            display_report(stock_list)
        elif option == "4":
            display_chart(stock_list)
        elif option == "5":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")


#sub menu for stock list actions
def manage_stocks(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Stocks ---")
        print("1 - Add Stock")
        print("2 - Update Shares (Buy/Sell)")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Return to Main Menu")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Manage Stocks ---")
            print("1 - Add Stock")
            print("2 - Update Shares (Buy/Sell)")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Return to Main Menu")
            option = input("Enter Menu Option: ")
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("\nReturning to Main Menu...")
            input("\nPress Enter to continue...")


#add new stock entry
def add_stock(stock_list):
    clear_screen()
    print("Add Stock ---")
    symbol = input("Enter stock symbol (0 to cancel): ").upper()
    if symbol == "0":
        return
    name = input("Enter stock name: ")
    try:
        shares = float(input("Enter number of shares: "))
    except ValueError:
        print("\nInvalid number of shares.")
        input("\nPress Enter to continue...")
        return

    #check for duplicate symbol
    for s in stock_list:
        if s.symbol == symbol:
            print("\nStock already exists in list.")
            input("\nPress Enter to continue...")
            return

    new_stock = Stock(symbol, name, shares)
    stock_list.append(new_stock)
    print(f"\nStock {symbol} added.")
    input("\nPress Enter to continue...")


#menu for buy/sell share updates
def update_shares(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Update Shares ---")
        print("1 - Buy Shares")
        print("2 - Sell Shares")
        print("0 - Return to Manage Stocks")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("1 - Buy Shares")
            print("2 - Sell Shares")
            print("0 - Return to Manage Stocks")
            option = input("Enter Menu Option: ")
        if option == "1":
            buy_stock(stock_list)
        elif option == "2":
            sell_stock(stock_list)
        else:
            return


#buy more shares for a symbol
def buy_stock(stock_list):
    clear_screen()
    print("Buy Shares ---")
    if not stock_list:
        print("\nNo stocks in list. Add stocks first.")
        input("\nPress Enter to continue...")
        return

    print("Stock List: [", end="")
    print(", ".join([s.symbol for s in stock_list]), end="")
    print("]")
    symbol = input("Enter stock symbol to buy: ").upper()

    target = None
    for stock in stock_list:
        if stock.symbol == symbol:
            target = stock
            break

    if not target:
        print("\nSymbol not found.")
        input("\nPress Enter to continue...")
        return

    try:
        qty = float(input("Enter number of shares to buy: "))
    except ValueError:
        print("\nInvalid number of shares.")
        input("\nPress Enter to continue...")
        return

    target.buy(qty)
    print(f"\nBought {qty} shares of {symbol}. Total shares: {target.shares}")
    input("\nPress Enter to continue...")


#sell existing shares
def sell_stock(stock_list):
    clear_screen()
    print("Sell Shares ---")
    if not stock_list:
        print("\nNo stocks in list. Add stocks first.")
        input("\nPress Enter to continue...")
        return

    print("Stock List: [", end="")
    print(", ".join([s.symbol for s in stock_list]), end="")
    print("]")
    symbol = input("Enter stock symbol to sell: ").upper()

    target = None
    for stock in stock_list:
        if stock.symbol == symbol:
            target = stock
            break

    if not target:
        print("\nSymbol not found.")
        input("\nPress Enter to continue...")
        return

    try:
        qty = float(input("Enter number of shares to sell: "))
    except ValueError:
        print("\nInvalid number of shares.")
        input("\nPress Enter to continue...")
        return

    target.sell(qty)
    print(f"\nSold {qty} shares of {symbol}. Total shares: {target.shares}")
    input("\nPress Enter to continue...")


#remove stock and its history
def delete_stock(stock_list):
    clear_screen()
    print("Delete Stock ---")
    if not stock_list:
        print("\nNo stocks in list.")
        input("\nPress Enter to continue...")
        return

    print("Stock List: [", end="")
    print(", ".join([s.symbol for s in stock_list]), end="")
    print("]")
    symbol = input("Enter stock symbol to delete: ").upper()

    for i, stock in enumerate(stock_list):
        if stock.symbol == symbol:
            del stock_list[i]
            print(f"\nStock {symbol} deleted.")
            input("\nPress Enter to continue...")
            return

    print("\nSymbol not found.")
    input("\nPress Enter to continue...")


#show list of tracked stocks
def list_stocks(stock_list):
    clear_screen()
    print("Stocks Being Tracked ---")
    if not stock_list:
        print("\nNo stocks in list.")
    else:
        for stock in stock_list:
            print(f"{stock.symbol} - {stock.name} - {stock.shares} shares")
    input("\nPress Enter to continue...")


#manually add daily history row
def add_stock_data(stock_list):
    clear_screen()
    print("Add Daily Stock Data ---")
    if not stock_list:
        print("\nNo stocks in list. Add stocks first.")
        input("\nPress Enter to continue...")
        return

    print("Stock List: [", end="")
    print(", ".join([s.symbol for s in stock_list]), end="")
    print("]")
    symbol = input("Enter stock symbol: ").upper()

    target = None
    for stock in stock_list:
        if stock.symbol == symbol:
            target = stock
            break

    if not target:
        print("\nSymbol not found.")
        input("\nPress Enter to continue...")
        return

    date_str = input("Enter date (m/d/yy): ")
    try:
        price = float(input("Enter closing price: "))
        volume = float(input("Enter volume: "))
    except ValueError:
        print("\nInvalid price or volume.")
        input("\nPress Enter to continue...")
        return

    try:
        date_obj = datetime.strptime(date_str, "%m/%d/%y")
    except ValueError:
        print("\nInvalid date format.")
        input("\nPress Enter to continue...")
        return

    daily = DailyData(date_obj, price, volume)
    target.add_data(daily)
    print(f"\nDaily data added for {symbol}.")
    input("\nPress Enter to continue...")


#text report for all stocks
def display_report(stock_list):
    clear_screen()
    print("Stock Report ---")
    if not stock_list:
        print("\nNo stocks in list.")
    else:
        for stock in stock_list:
            print("\n----------------------------------------")
            print(f"Symbol: {stock.symbol}")
            print(f"Name:   {stock.name}")
            print(f"Shares: {stock.shares}")
            if stock.DataList:
                #assume DataList is sorted oldest->newest
                latest = stock.DataList[-1]
                print(f"Last Date:   {latest.date.strftime('%m/%d/%y')}")
                print(f"Last Price:  ${latest.close:0,.2f}")
                print(f"Last Volume: {latest.volume:0,.0f}")
                value = stock.shares * latest.close
                print(f"Position Value: ${value:0,.2f}")
            else:
                print("No price history available.")
    print("\n----------------------------------------")
    input("\nPress Enter to continue...")


#show matplotlib chart
def display_chart(stock_list):
    clear_screen()
    print("Show Chart ---")

    if not stock_list:
        print("\nNo stocks in list. Add stocks first.")
        input("\nPress Enter to continue...")
        return

    print("Stock List: [", end="")
    print(", ".join([s.symbol for s in stock_list]), end="")
    print("]")

    symbol = input("Enter stock symbol to chart: ").upper()

    #find matching symbol
    match = [s for s in stock_list if s.symbol == symbol]
    if not match:
        print("\nSymbol not found.")
        input("\nPress Enter to continue...")
        return

    try:
        display_stock_chart(stock_list, symbol)
    except Exception as e:
        print("\nERROR: Could not display chart.")
        print("Details:", e)

    input("\nPress Enter to continue...")


#menu for database/web/csv options
def manage_data(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Data ---")
        print("1 - Save Data to Database")
        print("2 - Load Data from Database")
        print("3 - Retrieve Data from Web")
        print("4 - Import from CSV File")
        print("0 - Return to Main Menu")
        option = input("Enter Menu Option: ")

        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Manage Data ---")
            print("1 - Save Data to Database")
            print("2 - Load Data from Database")
            print("3 - Retrieve Data from Web")
            print("4 - Import from CSV File")
            print("0 - Return to Main Menu")
            option = input("Enter Menu Option: ")

        if option == "1":
            stock_data.save_stock_data(stock_list)
            print("\nData saved to database.")
            input("\nPress Enter to continue...")
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            print("\nData loaded from database.")
            input("\nPress Enter to continue...")
        elif option == "3":
            retrieve_from_web(stock_list)
        elif option == "4":
            import_csv(stock_list)
        else:
            print("\nReturning to Main Menu...")
            input("\nPress Enter to continue...")


#web scraping for all stocks in list
def retrieve_from_web(stock_list):
    clear_screen()
    print("Retrieving Stock Data from Yahoo! Finance ---")
    print("This will retrieve data from all stocks in your stock list.")

    if not stock_list:
        print("\nNo stocks in list. Add stocks first in 'Manage Stocks'.")
        input("\nPress Enter to Continue")
        return

    dateStart = input("Enter starting date: (MM/DD/YY): ")
    dateEnd = input("Enter ending date: (MM/DD/YY): ")

    try:
        count = stock_data.retrieve_stock_web(dateStart, dateEnd, stock_list)
        print(f"Records Retrieved:  {count}")
    except Exception as e:
        print("\nERROR: Could not retrieve data. Check Chrome Driver path.")
        print("Details:", e)

    input("Press Enter to Continue")


#csv import using shared stock_data helper
def import_csv(stock_list):
    clear_screen()
    print("Import Stock Data from CSV ---")

    if not stock_list:
        print("\nNo stocks in list. Add stocks first in 'Manage Stocks'.")
        input("\nPress Enter to continue...")
        return

    print("Stocks being tracked: ", end="")
    print(", ".join([s.symbol for s in stock_list]))

    symbol = input("Enter stock symbol to import for: ").upper()
    filename = input("Enter CSV filename with full path: ")

    match = [s for s in stock_list if s.symbol == symbol]
    if not match:
        print("\nSymbol not found in current stock list.")
        input("\nPress Enter to continue...")
        return

    try:
        stock_data.import_stock_web_csv(stock_list, symbol, filename)
        print(f"\nImport complete for {symbol}.")
    except FileNotFoundError:
        print("\nERROR: File not found. Check the filename and path.")
    except Exception as e:
        print("\nERROR: Could not import CSV.")
        print("Details:", e)

    input("\nPress Enter to continue...")


#entry point for console program
def main():
    #create db file if needed
    if not path.exists("stocks.db"):
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)


if __name__ == "__main__":
    main()

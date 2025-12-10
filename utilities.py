#helper functions

import matplotlib.pyplot as plt
from os import system, name

#clears console window
def clear_screen():
    if name == "nt":  #windows
        _ = system("cls")
    else:  #linux / mac
        _ = system("clear")


#sorts stock list alphabetically by symbol
def sortStocks(stock_list):
    stock_list.sort(key=lambda s: s.symbol)


#sorts daily data (oldest to newest) for every stock
def sortDailyData(stock_list):
    for stock in stock_list:
        stock.DataList.sort(key=lambda d: d.date)


#creates price chart for a single stock
def display_stock_chart(stock_list, symbol):
    #find matching stock object
    target = None
    for s in stock_list:
        if s.symbol == symbol:
            target = s
            break

    if target is None:
        print("display_stock_chart: symbol not found:", symbol)
        return

    if not target.DataList:
        print("display_stock_chart: no data for", symbol)
        return

    #make sure data is in date order
    target.DataList.sort(key=lambda d: d.date)

    dates = [d.date for d in target.DataList]
    closes = [d.close for d in target.DataList]

    if not dates:
        print("display_stock_chart: empty data for", symbol)
        return

    #plot closing prices over time
    plt.figure(figsize=(10, 5))
    plt.plot(dates, closes, marker="o", linestyle="-")
    plt.title(f"{symbol} closing prices")
    plt.xlabel("date")
    plt.ylabel("price")
    plt.grid(True)
    plt.gcf().autofmt_xdate()
    plt.tight_layout()
    plt.show()

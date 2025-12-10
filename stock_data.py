# Summary: This module contains the functions used by both console and GUI programs to manage stock data.


import sqlite3
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import re
import pandas as pd
import os
import csv
import time
from datetime import datetime
from utilities import clear_screen
from utilities import sortDailyData
from stock_class import Stock, DailyData


#creates sqlite database and tables
def create_database():
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""   
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)
    conn.commit()
    conn.close()


#saves stock and daily data into database
def save_stock_data(stock_list):
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    insertStockCmd = """INSERT OR REPLACE INTO stocks
                            (symbol, name, shares)
                            VALUES
                            (?, ?, ?); """
    insertDailyDataCmd = """INSERT OR REPLACE INTO dailyData
                                    (symbol, date, price, volume)
                                    VALUES
                                    (?, ?, ?, ?);"""
    for stock in stock_list:
        insertValues = (stock.symbol, stock.name, stock.shares)
        cur.execute(insertStockCmd, insertValues)
        for daily_data in stock.DataList: 
            insertValues = (
                stock.symbol,
                daily_data.date.strftime("%m/%d/%y"),
                daily_data.close,
                daily_data.volume
            )
            cur.execute(insertDailyDataCmd, insertValues)
    conn.commit()
    conn.close()


#loads stocks and daily data from database
def load_stock_data(stock_list):
    stock_list.clear()
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    stockCur = conn.cursor()
    stockSelectCmd = """SELECT symbol, name, shares
                        FROM stocks; """
    stockCur.execute(stockSelectCmd)
    stockRows = stockCur.fetchall()
    for row in stockRows:
        new_stock = Stock(row[0], row[1], row[2])
        dailyDataCur = conn.cursor()
        dailyDataCmd = """SELECT date, price, volume
                          FROM dailyData
                          WHERE symbol=?; """
        selectValue = (new_stock.symbol,)
        dailyDataCur.execute(dailyDataCmd, selectValue)
        dailyDataRows = dailyDataCur.fetchall()
        for dailyRow in dailyDataRows:
            daily_data = DailyData(
                datetime.strptime(dailyRow[0], "%m/%d/%y"),
                float(dailyRow[1]),
                float(dailyRow[2])
            )
            new_stock.add_data(daily_data)
        stock_list.append(new_stock)
    conn.close()
    sortDailyData(stock_list)


#scrapes yahoo finance history and fills datalist
def retrieve_stock_web(dateStart, dateEnd, stock_list):
    #convert user dates to epoch seconds for yahoo url
    dateFrom = str(int(time.mktime(time.strptime(dateStart, "%m/%d/%y"))))
    dateTo = str(int(time.mktime(time.strptime(dateEnd, "%m/%d/%y"))))
    recordCount = 0

    for stock in stock_list:
        stockSymbol = stock.symbol
        url = (
            "https://finance.yahoo.com/quote/"
            + stockSymbol
            + "/history?period1="
            + dateFrom
            + "&period2="
            + dateTo
            + "&interval=1d&filter=history&frequency=1d"
        )

        options = webdriver.ChromeOptions()
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        #javascript left enabled so yahoo can render table

        driver = None
        try:
            driver = webdriver.Chrome(options=options)
            driver.implicitly_wait(10)
            driver.get(url)

            soup = BeautifulSoup(driver.page_source, "html.parser")

            #try new yahoo table id first
            table = soup.find("table", attrs={"data-test": "historical-prices"})
            if table is None:
                #fallback: first table on page
                table = soup.find("table")

            if table is None:
                continue

            rows = table.find_all("tr")
            for row in rows:
                cells = row.find_all("td")
                #data rows usually have at least 6 cells
                if len(cells) < 6:
                    continue

                texts = [c.text.replace(",", "").strip() for c in cells]

                #first column is date like "Nov 12, 2024"
                try:
                    dt = datetime.strptime(texts[0], "%b %d, %Y")
                except ValueError:
                    #skip header/dividend rows
                    continue

                #close normally at index 4, volume at last cell
                try:
                    close_val = float(texts[4])
                    volume_val = float(texts[-1])
                except ValueError:
                    #skip non-numeric rows
                    continue

                daily_data = DailyData(dt, close_val, volume_val)
                stock.add_data(daily_data)
                recordCount += 1

        except Exception as e:
            print("webdriver error in retrieve_stock_web:", e)
            raise RuntimeWarning("chrome driver or yahoo page issue")
        finally:
            if driver is not None:
                try:
                    driver.quit()
                except:
                    pass

    #sort all daily data once after scraping
    sortDailyData(stock_list)
    return recordCount


#imports history from csv (yahoo or stooq)
def import_stock_web_csv(stock_list, symbol, filename):
    for stock in stock_list:
        if stock.symbol == symbol:
            with open(filename, newline='') as stockdata:
                datareader = csv.reader(stockdata, delimiter=',')
                #skip header
                next(datareader, None)

                for row in datareader:
                    #skip blank rows
                    if not row:
                        continue

                    try:
                        #date column in both yahoo and stooq
                        date_obj = datetime.strptime(row[0], "%Y-%m-%d")

                        #yahoo: 7+ columns, stooq: 6 columns
                        if len(row) >= 7:
                            close_price = float(row[4])   #close
                            volume = float(row[6])        #volume
                        elif len(row) >= 6:
                            close_price = float(row[4])   #close
                            volume = float(row[5])        #volume
                        else:
                            continue

                        daily_data = DailyData(date_obj, close_price, volume)
                        stock.add_data(daily_data)
                    except Exception as e:
                        #skip bad lines but keep going
                        print("error reading row in csv import:", row, "->", e)
                        continue

    #sort once after import
    sortDailyData(stock_list)


def main():
    clear_screen()
    print("data module handles storage, csv import, and web scraping")


if __name__ == "__main__":
    main()
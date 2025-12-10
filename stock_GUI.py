# Summary: This module contains the user interface and logic for a graphical user interface version of the stock manager program.

from datetime import datetime
from os import path
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
import stock_data
from stock_class import Stock, DailyData
from utilities import display_stock_chart, sortStocks, sortDailyData

class StockApp:
    def __init__(self):
        #in-memory stock list to hold portfolio
        self.stock_list = []

        #create database file once if missing
        if not path.exists("stocks.db"):
            stock_data.create_database()

        #main window setup
        self.root = Tk()
        self.root.title("Vrishin Stock Manager")

        self.build_menubar()     #builds menu bar structure
        self.build_layout()      #creates stock list + tabs

        self.root.mainloop()

    #menubar creation
    def build_menubar(self):
        self.menubar = Menu(self.root)

        #file menu (save/load db)
        file_menu = Menu(self.menubar, tearoff=0)
        file_menu.add_command(label="load data", command=self.load)
        file_menu.add_command(label="save data", command=self.save)
        file_menu.add_separator()
        file_menu.add_command(label="exit", command=self.root.destroy)
        self.menubar.add_cascade(label="file", menu=file_menu)

        #web menu for scraping and csv importing
        web_menu = Menu(self.menubar, tearoff=0)
        web_menu.add_command(label="scrape web data", command=self.scrape_web_data)
        web_menu.add_command(label="import csv file", command=self.importCSV_web_data)  #csv import
        self.menubar.add_cascade(label="web", menu=web_menu)

        #chart display menu
        chart_menu = Menu(self.menubar, tearoff=0)
        chart_menu.add_command(label="show chart", command=self.display_chart)
        self.menubar.add_cascade(label="chart", menu=chart_menu)

        self.root.config(menu=self.menubar)

    #creates frames, listbox, and tab layout
    def build_layout(self):
        #heading for active stock
        self.headingLabel = Label(self.root, text="no stock selected", font=("Arial", 14))
        self.headingLabel.pack(pady=5)

        #main layout split
        main_frame = Frame(self.root)
        main_frame.pack(fill=BOTH, expand=1)

        #left list for stock symbols
        list_frame = Frame(main_frame)
        list_frame.pack(side=LEFT, fill=Y, padx=5, pady=5)

        Label(list_frame, text="stocks").pack()
        self.stockList = Listbox(list_frame, height=18)
        self.stockList.pack(side=LEFT, fill=Y)
        self.stockList.bind("<<ListboxSelect>>", self.update_data)  #refresh display when clicked

        sb = Scrollbar(list_frame, orient=VERTICAL, command=self.stockList.yview)
        sb.pack(side=RIGHT, fill=Y)
        self.stockList.config(yscrollcommand=sb.set)

        #right side tab view
        tabs_frame = Frame(main_frame)
        tabs_frame.pack(side=LEFT, fill=BOTH, expand=1)

        self.tabControl = ttk.Notebook(tabs_frame)
        self.mainTab = ttk.Frame(self.tabControl)
        self.historyTab = ttk.Frame(self.tabControl)
        self.reportTab = ttk.Frame(self.tabControl)

        self.tabControl.add(self.mainTab, text="main")
        self.tabControl.add(self.historyTab, text="history")
        self.tabControl.add(self.reportTab, text="report")
        self.tabControl.pack(expand=1, fill="both")

        self.build_main_tab()     #setup add/update screens
        self.build_history_tab()  #textarea for daily rows
        self.build_report_tab()   #summary info

    #main tab widgets
    def build_main_tab(self):
        #add stock controls
        add_frame = ttk.LabelFrame(self.mainTab, text="add stock")
        add_frame.pack(fill="x", padx=10, pady=5)

        Label(add_frame, text="symbol:").grid(row=0, column=0, sticky=E)
        self.addSymbolEntry = Entry(add_frame, width=10)
        self.addSymbolEntry.grid(row=0, column=1, padx=5, pady=2)

        Label(add_frame, text="name:").grid(row=1, column=0, sticky=E)
        self.addNameEntry = Entry(add_frame, width=20)
        self.addNameEntry.grid(row=1, column=1, padx=5, pady=2)

        Label(add_frame, text="shares:").grid(row=2, column=0, sticky=E)
        self.addSharesEntry = Entry(add_frame, width=10)
        self.addSharesEntry.grid(row=2, column=1, padx=5, pady=2)

        Button(add_frame, text="add stock", command=self.add_stock).grid(row=3, column=0, columnspan=2, pady=5)

        #update shares section
        upd_frame = ttk.LabelFrame(self.mainTab, text="update shares")
        upd_frame.pack(fill="x", padx=10, pady=5)

        Label(upd_frame, text="amount (+/-):").grid(row=0, column=0, sticky=E)
        self.updateSharesEntry = Entry(upd_frame, width=10)
        self.updateSharesEntry.grid(row=0, column=1, padx=5, pady=2)

        Button(upd_frame, text="buy", command=self.buy_shares).grid(row=1, column=0, padx=5, pady=5)
        Button(upd_frame, text="sell", command=self.sell_shares).grid(row=1, column=1, padx=5, pady=5)
        Button(upd_frame, text="delete stock", command=self.delete_stock).grid(row=2, column=0, columnspan=2, pady=5)

    #history tab (text list)
    def build_history_tab(self):
        self.dailyDataList = Text(self.historyTab, width=70, height=22)
        self.dailyDataList.pack(fill=BOTH, expand=1, padx=10, pady=10)

    #report summary tab
    def build_report_tab(self):
        self.stockReport = Text(self.reportTab, width=70, height=22)
        self.stockReport.pack(fill=BOTH, expand=1, padx=10, pady=10)

    #load database
    def load(self):
        self.stockList.delete(0, END)
        self.stock_list.clear()

        stock_data.load_stock_data(self.stock_list)
        sortStocks(self.stock_list)   #alphabetical order

        for s in self.stock_list:
            self.stockList.insert(END, s.symbol)

        messagebox.showinfo("load data", "data loaded")

    #save database
    def save(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("save data", "data saved")

    #list selection changed
    def update_data(self, evt):
        if not self.stockList.curselection():
            return
        self.display_stock_data()   #refresh right panel

    #display history + report
    def display_stock_data(self):
        if not self.stockList.curselection():
            return

        symbol = self.stockList.get(self.stockList.curselection())
        current = None

        for s in self.stock_list:
            if s.symbol == symbol:
                current = s
                break

        if not current:
            return

        self.headingLabel["text"] = f"{current.name} - {current.shares} shares"

        #history build
        self.dailyDataList.delete("1.0", END)
        self.dailyDataList.insert(END, "-date-   -price-   -volume-\n")
        self.dailyDataList.insert(END, "=============================\n")

        for d in current.DataList:
            self.dailyDataList.insert(
                END,
                f"{d.date.strftime('%m/%d/%y')}   ${d.close:,.2f}   {d.volume}\n"
            )

        #report build (only latest day)
        self.stockReport.delete("1.0", END)
        if current.DataList:
            sortDailyData([current])  #ensure sorted
            last = current.DataList[-1]
            value = last.close * current.shares

            self.stockReport.insert(END, f"symbol: {current.symbol}\n")
            self.stockReport.insert(END, f"name:   {current.name}\n")
            self.stockReport.insert(END, f"shares: {current.shares}\n\n")
            self.stockReport.insert(END, f"last date:   {last.date.strftime('%m/%d/%y')}\n")
            self.stockReport.insert(END, f"last price:  ${last.close:,.2f}\n")
            self.stockReport.insert(END, f"last volume: {last.volume}\n\n")
            self.stockReport.insert(END, f"position value: ${value:,.2f}\n")
        else:
            self.stockReport.insert(END, "no history available\n")

    #add stock to list
    def add_stock(self):
        sym = self.addSymbolEntry.get().strip().upper()
        name = self.addNameEntry.get().strip()
        sh = self.addSharesEntry.get().strip()

        if not sym or not name or not sh:
            messagebox.showwarning("add stock", "enter all fields")
            return

        try:
            shares = float(sh)
        except:
            messagebox.showwarning("add stock", "shares must be number")
            return

        for s in self.stock_list:
            if s.symbol == sym:
                messagebox.showwarning("add stock", "symbol exists")
                return

        new = Stock(sym, name, shares)
        self.stock_list.append(new)
        self.stockList.insert(END, sym)

        self.addSymbolEntry.delete(0, END)
        self.addNameEntry.delete(0, END)
        self.addSharesEntry.delete(0, END)

    #buy shares
    def buy_shares(self):
        if not self.stockList.curselection():
            messagebox.showwarning("buy", "select stock")
            return

        sym = self.stockList.get(self.stockList.curselection())
        amt = self.updateSharesEntry.get().strip()

        try:
            amt = float(amt)
        except:
            messagebox.showwarning("buy", "invalid amount")
            return

        for s in self.stock_list:
            if s.symbol == sym:
                s.buy(amt)
                self.headingLabel["text"] = f"{s.name} - {s.shares} shares"
                break

        messagebox.showinfo("buy", "shares added")
        self.updateSharesEntry.delete(0, END)

    #sell shares
    def sell_shares(self):
        if not self.stockList.curselection():
            messagebox.showwarning("sell", "select stock")
            return

        sym = self.stockList.get(self.stockList.curselection())
        amt = self.updateSharesEntry.get().strip()

        try:
            amt = float(amt)
        except:
            messagebox.showwarning("sell", "invalid amount")
            return

        for s in self.stock_list:
            if s.symbol == sym:
                s.sell(amt)
                self.headingLabel["text"] = f"{s.name} - {s.shares} shares"
                break

        messagebox.showinfo("sell", "shares removed")
        self.updateSharesEntry.delete(0, END)

    #delete stock
    def delete_stock(self):
        if not self.stockList.curselection():
            messagebox.showwarning("delete", "select stock")
            return

        idx = self.stockList.curselection()[0]
        sym = self.stockList.get(idx)

        self.stockList.delete(idx)  #remove from visible list
        self.stock_list = [s for s in self.stock_list if s.symbol != sym]  #remove from memory

        self.headingLabel["text"] = "no stock selected"
        self.dailyDataList.delete("1.0", END)
        self.stockReport.delete("1.0", END)

    #scrape web using selenium backend
    def scrape_web_data(self):
        if not self.stock_list:
            messagebox.showwarning("scrape", "no stocks")
            return

        d1 = simpledialog.askstring("start date", "mm/dd/yy")
        d2 = simpledialog.askstring("end date", "mm/dd/yy")
        if not d1 or not d2:
            return

        try:
            stock_data.retrieve_stock_web(d1, d2, self.stock_list)
        except:
            messagebox.showerror("scrape", "chrome driver error")
            return

        self.display_stock_data()
        messagebox.showinfo("scrape", "data retrieved")

    #csv import
    def importCSV_web_data(self):
        if not self.stockList.curselection():
            messagebox.showwarning("import", "select stock")
            return

        sym = self.stockList.get(self.stockList.curselection())
        fname = filedialog.askopenfilename(
            title=f"select CSV for {sym}",
            filetypes=[("CSV files", "*.csv")]
        )

        if not fname:
            return

        try:
            stock_data.import_stock_web_csv(self.stock_list, sym, fname)
        except Exception as e:
            messagebox.showerror("import", f"error:\n{e}")
            return

        self.display_stock_data()
        messagebox.showinfo("import", f"{sym} data imported")

    #chart display
    def display_chart(self):
        if not self.stockList.curselection():
            messagebox.showwarning("chart", "select stock")
            return

        symbol = self.stockList.get(self.stockList.curselection())

        #find the stock object
        target = None
        for s in self.stock_list:
            if s.symbol == symbol:
                target = s
                break

        if not target:
            messagebox.showerror("chart", "stock not found")
            return

        if not target.DataList:
            messagebox.showwarning("chart", "no history data available for this stock")
            return

        try:
            display_stock_chart(self.stock_list, symbol)
        except Exception as e:
            messagebox.showerror("chart", f"chart error:\n{e}")



def main():
    StockApp()


if __name__ == "__main__":
    main()
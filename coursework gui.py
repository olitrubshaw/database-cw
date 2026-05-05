import psycopg2
import tkinter as tk
from tkinter import ttk, messagebox

def get_connection():
    pwFile = open("pw.txt", "r")
    pw = pwFile.read().strip()
    pwFile.close()
    return psycopg2.connect(
        host="localhost",
        port="5432",
        database="coursework",
        user="postgres",
        password=pw
    )

def make_title(parent, text):
    tk.Label(parent, text=text, font=("Arial", 16, "bold"),
             bg="#0f3460", fg="white").pack(pady=15, anchor="w", padx=20)

def make_label(parent, text):
    tk.Label(parent, text=text, font=("Arial", 12),
             bg="#0f3460", fg="white").pack(anchor="w", padx=20, pady=2)
    
def make_entry(parent):
    e = tk.Entry(parent, font=("Arial", 11), bg="#16213e", fg="white",
                 insertbackground="white", relief=tk.FLAT, bd=5)
    e.pack(anchor="w", padx=20, pady=2, ipadx=5, ipady=4)
    return e

def make_result_label(parent):
    lbl = tk.Label(parent, text="", font=("Arial", 10),
                   bg="#0f3460", fg="#00ff88", wraplength=800, justify="left")
    lbl.pack(anchor="w", padx=20, pady=5)
    return lbl   
    

def make_button(parent, text, command):
    tk.Button(
        parent, text=text, command=command, font=("Arial", 12), bg="#333846", fg="white", activebackground="#44495a",  
        relief=tk.FLAT, padx=15, pady=6, cursor="hand2"
    ).pack(anchor="w", padx=20, pady=10)

def make_table(parent, columns):
    frame = tk.Frame(parent, bg="#1c7bef")
    frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", background="#16213e", foreground="white",
                    fieldbackground="#16213e", font=("Arial", 12), rowheight=22)
    style.configure("Treeview.Heading", background="#595959", foreground="white", font=("Arial", 12, "bold"))
    scroll_y = ttk.Scrollbar(frame,orient=tk.VERTICAL)
    scroll_x = ttk.Scrollbar(frame, orient=tk.HORIZONTAL)
    tree = ttk.Treeview(frame, columns=columns, show="headings", 
                        yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
    scroll_y.config(command=tree.yview)
    scroll_x.config(command=tree.xview)
    scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
    scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
    tree.pack(fill=tk.BOTH, expand=True)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=130, anchor="center")
    return tree

def populate_table(tree, rows):
    for item in tree.get_children():
        tree.delete(item)
    for row in rows:
        tree.insert("", tk.END, values=row)

class HomeFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "Welcome to the Database GUI!")
        tk.Label(self, text="Select a transaction from the sidebar to get started.", font=("Arial", 14),
                  bg="#0f3460", fg="white").pack(pady=10)

class Q1Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "1.) Insert Category")
        make_label(self, "category id: ")
        self.cat_id = make_entry(self)
        make_label(self, "category name: ")
        self.name = make_entry(self)
        make_label(self, "category type: ")
        self.type = make_entry(self)
        make_button(self, "insert category", self.run)
        self.result = make_result_label(self)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO Category (CategoryID, Name, CategoryType) VALUES (%s, %s, %s)",
                       (self.cat_id.get(), self.name.get(), self.type.get()))
            conn.commit()
            self.result.config(text="Category inserted successfully.")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q2Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "2.) Delete Category")
        make_label(self, "category id: ")
        self.cat_id = make_entry(self)
        make_button(self, "delete category", self.run)
        self.result = make_result_label(self)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM Category WHERE CategoryID = %s", (self.cat_id.get(),))
            rows = cur.rowcount
            conn.commit()
            self.result.config(text="Category deleted successfully.")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q3Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "book summary report")
        make_button(self, "Generate Report", self.run)
        self.summary_label = make_result_label(self)
 
        cols = ("CategoryID", "Category", "Type", "Total Titles", "Avg Price")
        self.tree = make_table(self, cols)
 
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT c.CategoryID, c.Name, c.CategoryType,
                       COUNT(b.BookID) AS TotalTitles,
                       TO_CHAR(AVG(b.Price), 'FM£999,990.00') AS AveragePrice
                FROM Category c LEFT JOIN Book b ON b.CategoryID = c.CategoryID
                GROUP BY c.CategoryID, c.Name, c.CategoryType
                ORDER BY c.Name
            """)
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            cur.execute("""
                SELECT COUNT(BookID), TO_CHAR(AVG(Price), 'FM£999,990.00') FROM Book
            """)
            total = cur.fetchone()
            self.summary_label.config(
                text=f"total: {total[0]} titles, overall avg price: {total[1]}")
        except Exception as e:
            self.summary_label.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q4Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "4.) Books By Publisher")
        make_label(self, "publisher name: ")
        self.publisher = make_entry(self)
        make_button(self, "generate report", self.run)
        self.result = make_result_label(self)
        cols = ("Year", "Month", "BookID", "Title", "Total Orders", "Total Qty", "Selling Value", "Retail Value")
        self.tree = make_table(self, cols)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT EXTRACT(YEAR FROM so.OrderDate) AS OrderYear,
                       EXTRACT(MONTH FROM so.OrderDate) AS OrderMonth,
                       b.BookID, b.Title,
                       COUNT(DISTINCT so.ShopOrderID) AS TotalOrders,
                       SUM(ol.Quantity) AS TotalQuantity,
                       TO_CHAR(SUM(ol.Quantity * ol.UnitSellingPrice), 'FM£9,999,990.00') AS TotalSellingValue,
                       TO_CHAR(SUM(ol.Quantity * b.Price), 'FM£9,999,990.00') AS TotalRetailValue
                FROM Orderline ol
                JOIN ShopOrder so ON so.ShopOrderID = ol.ShopOrderID
                JOIN Book b ON b.BookID = ol.BookID
                JOIN Publisher p ON p.PublisherID = b.PublisherID
                WHERE UPPER(p.Name) = UPPER(%s)
                GROUP BY EXTRACT(YEAR FROM so.OrderDate), EXTRACT(MONTH FROM so.OrderDate), b.BookID, b.Title
                ORDER BY OrderYear, OrderMonth, b.BookID
            """, (self.publisher.get(),))
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            if not rows:
                self.result.config(text="No data found for the given publisher.")
            else:
                self.result.config(text=f"Report generated for publisher: {self.publisher.get()}")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q5Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "5.) Order History by Book")
        make_label(self, "book id: ")
        self.book_id = make_entry(self)
        make_button(self, "generate report", self.run)
        self.result = make_result_label(self)
        cols = ("Order Date", "Title", "List Price", "Unit Selling Price", "Quantity", "Order Value", "Shop")
        self.tree = make_table(self, cols)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT so.OrderDate, b.Title,
                       TO_CHAR(b.Price, 'FM£9,999,990.00') AS ListPrice,
                       TO_CHAR(ol.UnitSellingPrice, 'FM£9,999,990.00') AS UnitSellingPrice,
                       ol.Quantity,
                       TO_CHAR(ol.Quantity * ol.UnitSellingPrice, 'FM£9,999,990.00') AS OrderValue,
                       sh.Name AS ShopName
                FROM Orderline ol
                JOIN ShopOrder so ON so.ShopOrderID = ol.ShopOrderID
                JOIN Book b ON b.BookID = ol.BookID
                JOIN Shop sh ON sh.ShopID = so.ShopID
                WHERE b.BookID = %s
                ORDER BY so.OrderDate
            """, (self.book_id.get(),))
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            cur.execute("""
                SELECT SUM(ol.Quantity),
                       TO_CHAR(SUM(ol.Quantity * ol.UnitSellingPrice), 'FM£9,999,990.00')
                FROM Orderline ol WHERE ol.BookID = %s
            """, (self.book_id.get(),))
            total = cur.fetchone()
            self.result.config(
                text=f"total: {total[0]} units sold, total sales value: {total[1]}")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q6Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "6.) Sales Rep Performance")
        make_label(self, "start date (YYYY-MM-DD): ")
        self.start_date = make_entry(self)
        make_label(self, "end date (YYYY-MM-DD): ")
        self.end_date = make_entry(self)
        make_button(self, "generate report", self.run)
        self.result = make_result_label(self)
        cols = ("Rep ID", "Name", "Total Orders", "Units Sold", "Total Order Value")
        self.tree = make_table(self, cols)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT sr.SalesRepID, sr.Name,
                       COUNT(DISTINCT so.ShopOrderID) AS TotalOrders,
                       COALESCE(SUM(ol.Quantity), 0) AS TotalUnitsSold,
                       TO_CHAR(COALESCE(SUM(ol.Quantity * ol.UnitSellingPrice), 0), 'FM£9,999,990.00') AS TotalOrderValue
                FROM SalesRep sr
                LEFT JOIN ShopOrder so ON so.SalesRepID = sr.SalesRepID
                    AND so.OrderDate BETWEEN %s AND %s
                LEFT JOIN Orderline ol ON ol.ShopOrderID = so.ShopOrderID
                GROUP BY sr.SalesRepID, sr.Name
                ORDER BY COALESCE(SUM(ol.Quantity * ol.UnitSellingPrice), 0) DESC
            """, (self.start_date.get(), self.end_date.get()))
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            self.result.config(text=f"Report generated for period: {self.start_date.get()} to {self.end_date.get()}")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q7Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "7.) Category Discount")
        make_label(self, "category id: ")
        self.cat_id = make_entry(self)
        make_label(self, "discount percentage: ")
        self.discount = make_entry(self)
        make_button(self, "apply discount", self.run)
        self.result = make_result_label(self)
        cols = ("BookID", "Title", "Category", "Publisher", "Standard Price", "Discount %", "Discounted Price")
        self.tree = make_table(self, cols)
    def run(self):
        try:
            discount = float(self.discount.get())
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT b.BookID, b.Title, c.Name AS Category, p.Name AS Publisher,
                       TO_CHAR(b.Price, 'FM£9,999,990.00') AS StandardPrice,
                       %s AS Discount,
                       TO_CHAR(b.Price * (1 - %s / 100.0), 'FM£9,999,990.00') AS DiscountedPrice
                FROM Book b
                JOIN Category c ON c.CategoryID = b.CategoryID
                JOIN Publisher p ON p.PublisherID = b.PublisherID
                WHERE b.CategoryID = %s
                ORDER BY b.Title
            """, (discount, discount, self.cat_id.get()))
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            if not rows:
                self.result.config(text="No books found for the given category.")
            else:
                self.result.config(text=f"Discount of {discount}% applied to category ID: {self.cat_id.get()}")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()
    
class Q8Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "8.) Add Order Line")
        make_label(self, "order id: ")
        self.order_id = make_entry(self)
        make_label(self, "book id: ")
        self.book_id = make_entry(self)
        make_label(self, "quantity: ")
        self.quantity = make_entry(self)
        make_label(self, "unit selling price: ")
        self.unit_price = make_entry(self)
        make_button(self, "add order line", self.run)
        self.result = make_result_label(self)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Orderline (ShopOrderID, BookID, Quantity, UnitSellingPrice)
                VALUES (%s, %s, %s, %s)
            """, (self.order_id.get(), self.book_id.get(), self.quantity.get(), self.unit_price.get()))
            conn.commit()
            self.result.config(text="Order line added successfully.")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q9Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "9.) Dispatch Order")
        make_label(self, "order id: ")
        self.order_line_id = make_entry(self)
        make_button(self, "dispatch order", self.run)
        self.result = make_result_label(self)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                UPDATE ShopOrder SET Status = 'Dispatched' WHERE ShopOrderID = %s
            """, (self.order_line_id.get(),))
            conn.commit()
            if cur.rowcount == 0:
                self.result.config(text="No order found with the given ID.")
            else:
                self.result.config(text="Order dispatched successfully.")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q10Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "Transaction 10 — Attempt Insert on Dispatched Order")
        make_label(self, "order id: ")
        self.order_id = make_entry(self)
        make_label(self, "book id: ")
        self.book_id = make_entry(self)
        make_label(self, "quantity: ")
        self.quantity = make_entry(self)
        make_label(self, "unit selling price: ")
        self.price = make_entry(self)
        make_button(self, "attempt insert", self.run)
        self.result = make_result_label(self)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Orderline (ShopOrderID, BookID, Quantity, UnitSellingPrice)
                VALUES (%s, %s, %s, %s)
            """, (self.order_id.get(), self.book_id.get(), self.quantity.get(), self.price.get()))
            conn.commit()
            self.result.config(text="Order line added.")
        except Exception as e:
            self.result.config(text=f"Blocked as expected — {e}")
        finally:
            conn.close()
            cur.close()

class Q11Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "11.) View ShopOrders")
        make_button(self, "load orders", self.run)
        self.result = make_result_label(self)
        cols = ("Order ID", "Date", "Shop", "Sales Rep", "Status")
        self.tree = make_table(self, cols)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT so.ShopOrderID, so.OrderDate, sh.Name AS ShopName,
                       sr.Name AS SalesRepName, so.Status
                FROM ShopOrder so
                JOIN Shop sh ON sh.ShopID = so.ShopID
                JOIN SalesRep sr ON sr.SalesRepID = so.SalesRepID
                ORDER BY so.ShopOrderID
            """)
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            self.result.config(text=f"{len(rows)} orders loaded.")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class Q12Frame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#0f3460")
        make_title(self, "12.) View Categories")
        make_button(self, "load categories", self.run)
        self.result = make_result_label(self)
        cols = ("Category ID", "Name", "Type")
        self.tree = make_table(self, cols)
    def run(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT CategoryID, Name, CategoryType FROM Category ORDER BY CategoryID")
            rows = cur.fetchall()
            populate_table(self.tree, rows)
            self.result.config(text=f"{len(rows)} categories loaded.")
        except Exception as e:
            self.result.config(text=f"Error: {e}")
        finally:
            cur.close()
            conn.close()

class DatabaseGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Database GUI")
        self.geometry("1200x700")
        self.configure(bg="#1a1a2e")
        self.resizable(True, True)
        self.sidebar = tk.Frame(self, bg="#16213e", width=260)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        self.content = tk.Frame(self, bg="#0f3460")
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_sidebar()
        self.current_frame = None
        self.show_frame(HomeFrame)
    def _build_sidebar(self):
        tk.Label(self.sidebar, text="Database GUI", bg="#16213e", fg="white", font=("Arial", 18, "bold")).pack(pady=20, fill=tk.X)
        transactions = [
            ("Home", HomeFrame),
            ("1.) Insert Category", Q1Frame),
            ("2.) Delete Category", Q2Frame),
            ("3.) Book Summary", Q3Frame),
            ("4.) Books By Publisher", Q4Frame),
            ("5.) Order History by Book", Q5Frame),
            ("6.) Sales Rep Performance", Q6Frame),
            ("7.) Category Discount", Q7Frame),
            ("8.) Add Order Line", Q8Frame),
            ("9.) Dispatch Order", Q9Frame),
            ("10.) Insert Dispatched Order", Q10Frame),
            ("11.) View ShopOrders", Q11Frame),
            ("12. View Categories", Q12Frame),
        ]
        for label, frame_class in transactions:
            btn = tk.Button(
                self.sidebar, text=label, anchor="w", font=("Arial", 14),bg="#22242a", fg="white",
                activebackground="#333846",  
                activeforeground="white",
                relief=tk.FLAT, padx=15, pady=6, cursor="hand2",
                command=lambda fc=frame_class: self.show_frame(fc)
            )
            btn.pack(fill=tk.X)

    def show_frame(self, frame_class):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = frame_class(self.content)
        self.current_frame.pack(fill=tk.BOTH, expand=True)

if __name__ == "__main__":
    app = DatabaseGUI()
    app.mainloop()
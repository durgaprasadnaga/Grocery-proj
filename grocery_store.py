import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ========================= DATABASE SETUP =========================
def init_db():
    conn = sqlite3.connect('grocery_store.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    category TEXT,
                    price REAL,
                    stock INTEGER
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sales (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER,
                    quantity INTEGER,
                    total_price REAL,
                    sale_date TEXT,
                    FOREIGN KEY(product_id) REFERENCES products(id)
                )''')
    conn.commit()
    conn.close()

# ========================= MAIN APPLICATION =========================
class GroceryStoreApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Grocery Store Management System")
        self.root.geometry("1000x600")
        self.root.configure(bg="#f0f0f0")

        init_db()

        # Title
        title = tk.Label(root, text="Grocery Store Management System", font=("Helvetica", 20, "bold"), bg="#f0f0f0", fg="#2c3e50")
        title.pack(pady=10)

        # Tabs
        tab_control = ttk.Notebook(root)
        self.tab_products = ttk.Frame(tab_control)
        self.tab_sell = ttk.Frame(tab_control)
        self.tab_sales = ttk.Frame(tab_control)

        tab_control.add(self.tab_products, text="Manage Products")
        tab_control.add(self.tab_sell, text="Sell Products")
        tab_control.add(self.tab_sales, text="Sales History")
        tab_control.pack(expand=1, fill="both", padx=10, pady=10)

        self.setup_products_tab()
        self.setup_sell_tab()
        self.setup_sales_tab()

    # ======================== PRODUCTS TAB ========================
    def setup_products_tab(self):
        # Form Frame
        form_frame = tk.Frame(self.tab_products, bg="#ecf0f1", padx=20, pady=20)
        form_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(form_frame, text="Product Name:", bg="#ecf0f1", font=("Arial", 11)).grid(row=0, column=0, sticky="w", pady=5)
        self.entry_name = tk.Entry(form_frame, width=30)
        self.entry_name.grid(row=0, column=1, pady=5)

        tk.Label(form_frame, text="Category:", bg="#ecf0f1", font=("Arial", 11)).grid(row=1, column=0, sticky="w", pady=5)
        self.entry_category = tk.Entry(form_frame, width=30)
        self.entry_category.grid(row=1, column=1, pady=5)

        tk.Label(form_frame, text="Price (₹):", bg="#ecf0f1", font=("Arial", 11)).grid(row=2, column=0, sticky="w", pady=5)
        self.entry_price = tk.Entry(form_frame, width=30)
        self.entry_price.grid(row=2, column=1, pady=5)

        tk.Label(form_frame, text="Stock:", bg="#ecf0f1", font=("Arial", 11)).grid(row=3, column=0, sticky="w", pady=5)
        self.entry_stock = tk.Entry(form_frame, width=30)
        self.entry_stock.grid(row=3, column=1, pady=5)

        btn_frame = tk.Frame(form_frame, bg="#ecf0f1")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)

        tk.Button(btn_frame, text="Add Product", bg="#27ae60", fg="white", width=15, command=self.add_product).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update Selected", bg="#2980b9", fg="white", width=15, command=self.update_product).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete Selected", bg="#c0392b", fg="white", width=15, command=self.delete_product).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear Fields", bg="#7f8c8d", fg="white", width=15, command=self.clear_product_fields).pack(side="left", padx=5)

        # Treeview
        columns = ("ID", "Name", "Category", "Price", "Stock")
        self.tree = ttk.Treeview(self.tab_products, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        self.tree.pack(padx=20, pady=10, fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_product_select)

        # Search
        search_frame = tk.Frame(self.tab_products)
        search_frame.pack(fill="x", padx=20, pady=5)
        tk.Label(search_frame, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=self.search_var).pack(side="left", padx=5)
        tk.Button(search_frame, text="Search", command=self.search_products).pack(side="left")

        self.load_products()

    def load_products(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        conn = sqlite3.connect('grocery_store.db')
        c = conn.cursor()
        c.execute("SELECT id, name, category, price, stock FROM products")
        rows = c.fetchall()
        for row in rows:
            stock = row[4]
            tag = "low_stock" if stock < 10 else ""
            self.tree.insert("", "end", values=row, tags=(tag,))
        self.tree.tag_configure("low_stock", background="#ffeaa7")
        conn.close()

    def add_product(self):
        name = self.entry_name.get().strip()
        category = self.entry_category.get().strip()
        try:
            price = float(self.entry_price.get())
            stock = int(self.entry_stock.get())
        except ValueError:
            messagebox.showerror("Error", "Price and Stock must be numbers!")
            return

        if not name or price < 0 or stock < 0:
            messagebox.showerror("Error", "Please fill all fields correctly!")
            return

        conn = sqlite3.connect('grocery_store.db')
        c = conn.cursor()
        c.execute("INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
                  (name, category, price, stock))
        conn.commit()
        conn.close()
        self.clear_product_fields()
        self.load_products()
        messagebox.showinfo("Success", "Product added successfully!")

    def on_product_select(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, "values")
            self.clear_product_fields()
            self.entry_name.insert(0, values[1])
            self.entry_category.insert(0, values[2])
            self.entry_price.insert(0, values[3])
            self.entry_stock.insert(0, values[4])
            self.selected_product_id = values[0]

    def update_product(self):
        if not hasattr(self, "selected_product_id"):
            messagebox.showwarning("Select", "Please select a product to update!")
            return

        name = self.entry_name.get().strip()
        category = self.entry_category.get().strip()
        try:
            price = float(self.entry_price.get())
            stock = int(self.entry_stock.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid price or stock!")
            return

        conn = sqlite3.connect('grocery_store.db')
        c = conn.cursor()
        c.execute("UPDATE products SET name=?, category=?, price=?, stock=? WHERE id=?",
                  (name, category, price, stock, self.selected_product_id))
        conn.commit()
        conn.close()
        self.load_products()
        self.clear_product_fields()
        messagebox.showinfo("Success", "Product updated!")

    def delete_product(self):
        if not hasattr(self, "selected_product_id"):
            messagebox.showwarning("Select", "Please select a product to delete!")
            return

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            conn = sqlite3.connect('grocery_store.db')
            c = conn.cursor()
            c.execute("DELETE FROM products WHERE id=?", (self.selected_product_id,))
            conn.commit()
            conn.close()
            self.load_products()
            self.clear_product_fields()

    def clear_product_fields(self):
        self.entry_name.delete(0, tk.END)
        self.entry_category.delete(0, tk.END)
        self.entry_price.delete(0, tk.END)
        self.entry_stock.delete(0, tk.END)
        if hasattr(self, "selected_product_id"):
            del self.selected_product_id

    def search_products(self):
        search_term = self.search_var.get().lower()
        for i in self.tree.get_children():
            self.tree.delete(i)
        conn = sqlite3.connect('grocery_store.db')
        c = conn.cursor()
        c.execute("SELECT id, name, category, price, stock FROM products WHERE lower(name) LIKE ?", (f"%{search_term}%",))
        rows = c.fetchall()
        for row in rows:
            stock = row[4]
            tag = "low_stock" if stock < 10 else ""
            self.tree.insert("", "end", values=row, tags=(tag,))
        conn.close()

    # ======================== SELL TAB ========================
    def setup_sell_tab(self):
        tk.Label(self.tab_sell, text="Sell Products", font=("Helvetica", 16, "bold")).pack(pady=10)

        sell_frame = tk.Frame(self.tab_sell)
        sell_frame.pack(pady=20)

        tk.Label(sell_frame, text="Product Name:").grid(row=0, column=0, padx=10, pady=5)
        self.sell_name = tk.Entry(sell_frame, width=30)
        self.sell_name.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(sell_frame, text="Quantity:").grid(row=1, column=0, padx=10, pady=5)
        self.sell_qty = tk.Entry(sell_frame, width=30)
        self.sell_qty.grid(row=1, column=1, padx=10, pady=5)

        tk.Button(sell_frame, text="Sell", bg="#e74c3c", fg="white", font=("Arial", 12, "bold"),
                  command=self.process_sale).grid(row=2, column=0, columnspan=2, pady=15)

    def process_sale(self):
        name = self.sell_name.get().strip()
        try:
            qty = int(self.sell_qty.get())
        except:
            messagebox.showerror("Error", "Quantity must be a number!")
            return

        if qty <= 0:
            messagebox.showerror("Error", "Quantity must be positive!")
            return

        conn = sqlite3.connect('grocery_store.db')
        c = conn.cursor()
        c.execute("SELECT id, price, stock FROM products WHERE lower(name) LIKE ?", (f"%{name.lower()}%",))
        product = c.fetchone()

        if not product:
            messagebox.showerror("Not Found", "Product not found!")
            conn.close()
            return

        prod_id, price, stock = product
        if stock < qty:
            messagebox.showerror("Out of Stock", f"Only {stock} units available!")
            conn.close()
            return

        total = price * qty
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        c.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, prod_id))
        c.execute("INSERT INTO sales (product_id, quantity, total_price, sale_date) VALUES (?, ?, ?, ?)",
                  (prod_id, qty, total, now))
        conn.commit()
        conn.close()

        messagebox.showinfo("Sale Success", f"Sold {qty} x {name}\nTotal: ₹{total:.2f}")
        self.sell_name.delete(0, tk.END)
        self.sell_qty.delete(0, tk.END)
        self.load_products()

    # ======================== SALES HISTORY TAB ========================
    def setup_sales_tab(self):
        tk.Label(self.tab_sales, text="Sales History", font=("Helvetica", 16, "bold")).pack(pady=10)

        columns = ("Sale ID", "Product", "Qty", "Total (₹)", "Date")
        self.sales_tree = ttk.Treeview(self.tab_sales, columns=columns, show="headings")
        for col in columns:
            self.sales_tree.heading(col, text=col)
            self.sales_tree.column(col, width=180, anchor="center")
        self.sales_tree.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Button(self.tab_sales, text="Refresh Sales", command=self.load_sales).pack(pady=5)

        self.load_sales()

    def load_sales(self):
        for i in self.sales_tree.get_children():
            self.sales_tree.delete(i)
        conn = sqlite3.connect('grocery_store.db')
        c = conn.cursor()
        c.execute('''SELECT s.sale_id, p.name, s.quantity, s.total_price, s.sale_date
                     FROM sales s JOIN products p ON s.product_id = p.id
                     ORDER BY s.sale_date DESC''')
        for row in c.fetchall():
            self.sales_tree.insert("", "end", values=row)
        conn.close()

# ========================= RUN APP =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = GroceryStoreApp(root)
    root.mainloop()
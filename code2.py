import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit,
    QLabel, QListWidget, QHBoxLayout, QMessageBox, QStackedWidget,
    QFormLayout, QListWidgetItem, QTabWidget
)
from PyQt5.QtCore import Qt

# ==========================================
#              GLOBAL DATA (DATABASE)
# ==========================================

# قائمة الطعام
menu_items = {
    "Pizza": 80,
    "Burger": 50,
    "Pasta": 70,
    "Cola": 20
}

# قائمة الطلبات (Global)
# Status: "Pending" or "Completed"
all_orders = []
order_counter = 1

# ==========================================
#           CLASS 1: LOGIN SCREEN
# ==========================================
class LoginScreen(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Restaurant Super System")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #333;")
        layout.addWidget(title)

        form_layout = QFormLayout()
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username")
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.Password)
        
        form_layout.addRow("Username:", self.user_input)
        form_layout.addRow("Password:", self.pass_input)
        
        container = QWidget()
        container.setLayout(form_layout)
        container.setFixedWidth(300)
        layout.addWidget(container)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.check_login)
        login_btn.setStyleSheet("background-color: #007BFF; color: white; padding: 8px;")
        login_btn.setFixedWidth(300)
        layout.addWidget(login_btn)

        guest_btn = QPushButton("Enter as Customer")
        guest_btn.clicked.connect(lambda: self.main_app.switch_to("customer"))
        guest_btn.setStyleSheet("background-color: #28a745; color: white; padding: 8px;")
        guest_btn.setFixedWidth(300)
        layout.addWidget(guest_btn)

        self.setLayout(layout)

    def check_login(self):
        u = self.user_input.text()
        p = self.pass_input.text()

        if u == "admin" and p == "admin":
            self.main_app.switch_to("owner")
        elif u == "service" and p == "123":
            self.main_app.switch_to("service")
        elif u == "cashier" and p == "123":
            self.main_app.switch_to("cashier")
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid Credentials")

# ==========================================
#           CLASS 2: OWNER VIEW (SUPER ADMIN)
# ==========================================
class OwnerView(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        
        # Main Layout
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        # --- Header ---
        header = QHBoxLayout()
        title = QLabel("Admin Super Dashboard")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #6f42c1;")
        logout = QPushButton("Logout")
        logout.clicked.connect(lambda: self.main_app.switch_to("login"))
        header.addWidget(title)
        header.addStretch()
        header.addWidget(logout)
        self.layout.addLayout(header)

        # --- Tabs System ---
        self.tabs = QTabWidget()
        self.layout.addWidget(self.tabs)

        # Tab 1: Menu Editor
        self.tab_menu = QWidget()
        self.setup_menu_tab()
        self.tabs.addTab(self.tab_menu, "🛠 Manage Menu")

        # Tab 2: Kitchen Control
        self.tab_kitchen = QWidget()
        self.setup_kitchen_tab()
        self.tabs.addTab(self.tab_kitchen, "🔥 Kitchen Monitor")

        # Tab 3: Financials
        self.tab_stats = QWidget()
        self.setup_stats_tab()
        self.tabs.addTab(self.tab_stats, "💰 Financial Stats")

    # ---------------- TAB 1: MENU LOGIC ----------------
    def setup_menu_tab(self):
        layout = QVBoxLayout()
        
        input_layout = QHBoxLayout()
        self.name_in = QLineEdit()
        self.name_in.setPlaceholderText("Item Name")
        self.price_in = QLineEdit()
        self.price_in.setPlaceholderText("Price")
        
        btn_add = QPushButton("Add / Update")
        btn_add.clicked.connect(self.add_item)
        btn_add.setStyleSheet("background-color: #007bff; color: white;")

        # --- زر الحذف الجديد ---
        btn_del = QPushButton("Delete Selected")
        btn_del.clicked.connect(self.delete_item)
        btn_del.setStyleSheet("background-color: #dc3545; color: white;") # لون أحمر
        
        input_layout.addWidget(self.name_in)
        input_layout.addWidget(self.price_in)
        input_layout.addWidget(btn_add)
        input_layout.addWidget(btn_del) # إضافة الزر للتصميم
        layout.addLayout(input_layout)

        self.menu_list = QListWidget()
        layout.addWidget(self.menu_list)
        self.tab_menu.setLayout(layout)

    def refresh_menu_list(self):
        self.menu_list.clear()
        for k, v in menu_items.items():
            self.menu_list.addItem(f"{k} : {v} EGP")

    def add_item(self):
        name = self.name_in.text()
        price = self.price_in.text()
        if name and price.isdigit():
            menu_items[name] = int(price)
            self.refresh_menu_list()
            self.name_in.clear()
            self.price_in.clear()
            QMessageBox.information(self, "Success", "Menu Updated!")
        else:
            QMessageBox.warning(self, "Error", "Invalid Input")

    def delete_item(self):
        # الحصول على العنصر المختار حالياً
        current_item = self.menu_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select an item to delete!")
            return
        
        # النص يكون: "Pizza : 80 EGP"
        # نقوم بفصل الاسم عن السعر
        item_text = current_item.text()
        item_name = item_text.split(" :")[0].strip()
        
        if item_name in menu_items:
            del menu_items[item_name] # حذف من القاموس
            self.refresh_menu_list()  # تحديث القائمة
            QMessageBox.information(self, "Deleted", f"Item '{item_name}' removed successfully.")

    # ---------------- TAB 2: KITCHEN LOGIC ----------------
    def setup_kitchen_tab(self):
        layout = QVBoxLayout()
        self.kitchen_list = QListWidget()
        layout.addWidget(self.kitchen_list)
        
        btn_box = QHBoxLayout()
        btn_deliver = QPushButton("Mark Selected as Done")
        btn_deliver.setStyleSheet("background-color: #17a2b8; color: white;")
        btn_deliver.clicked.connect(self.admin_deliver_order)
        
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.refresh_kitchen_list)
        
        btn_box.addWidget(btn_deliver)
        btn_box.addWidget(btn_refresh)
        layout.addLayout(btn_box)
        self.tab_kitchen.setLayout(layout)

    def refresh_kitchen_list(self):
        self.kitchen_list.clear()
        for order in all_orders:
            if order["status"] == "Pending":
                item_text = f"[ID: {order['id']}] {order['items']} (Total: {order['total']})"
                list_item = QListWidgetItem(item_text)
                list_item.setData(Qt.UserRole, order['id'])
                self.kitchen_list.addItem(list_item)

    def admin_deliver_order(self):
        current = self.kitchen_list.currentItem()
        if not current: return
        order_id = current.data(Qt.UserRole)
        for order in all_orders:
            if order['id'] == order_id:
                order['status'] = "Completed"
                break
        self.refresh_kitchen_list()
        self.refresh_stats_tab()

    # ---------------- TAB 3: STATS LOGIC ----------------
    def setup_stats_tab(self):
        layout = QVBoxLayout()
        self.stats_label = QLabel("Stats loading...")
        self.stats_label.setAlignment(Qt.AlignTop)
        self.stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        layout.addWidget(self.stats_label)
        
        btn_update = QPushButton("Update Statistics")
        btn_update.clicked.connect(self.refresh_stats_tab)
        layout.addWidget(btn_update)
        self.tab_stats.setLayout(layout)

    def refresh_stats_tab(self):
        total = sum(o['total'] for o in all_orders)
        pending = sum(1 for o in all_orders if o['status'] == "Pending")
        completed = sum(1 for o in all_orders if o['status'] == "Completed")
        
        txt = (f"=== ADMIN FINANCIAL REPORT ===\n\n"
               f"Total Revenue: {total} EGP\n"
               f"Total Orders: {len(all_orders)}\n"
               f"--------------------------\n"
               f"Pending Orders: {pending}\n"
               f"Completed Orders: {completed}")
        self.stats_label.setText(txt)

    def refresh_all(self):
        self.refresh_menu_list()
        self.refresh_kitchen_list()
        self.refresh_stats_tab()

# ==========================================
#           CLASS 3: SERVICE VIEW (Limited)
# ==========================================
class ServiceView(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        layout = QVBoxLayout()
        
        # Header
        h = QHBoxLayout()
        h.addWidget(QLabel("Kitchen Staff View"))
        logout = QPushButton("Logout")
        logout.clicked.connect(lambda: self.main_app.switch_to("login"))
        h.addWidget(logout)
        layout.addLayout(h)

        self.list = QListWidget()
        layout.addWidget(self.list)

        btn = QPushButton("Deliver Order")
        btn.setStyleSheet("background-color: orange;")
        btn.clicked.connect(self.deliver)
        layout.addWidget(btn)
        
        ref = QPushButton("Refresh")
        ref.clicked.connect(self.refresh_orders)
        layout.addWidget(ref)
        self.setLayout(layout)

    def refresh_orders(self):
        self.list.clear()
        for order in all_orders:
            if order["status"] == "Pending":
                item = QListWidgetItem(f"[ID: {order['id']}] {order['items']}")
                item.setData(Qt.UserRole, order['id'])
                self.list.addItem(item)

    def deliver(self):
        curr = self.list.currentItem()
        if curr:
            oid = curr.data(Qt.UserRole)
            for o in all_orders:
                if o['id'] == oid: o['status'] = "Completed"
            self.refresh_orders()

# ==========================================
#           CLASS 4: CASHIER VIEW (Limited)
# ==========================================
class CashierView(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        layout = QVBoxLayout()
        
        h = QHBoxLayout()
        h.addWidget(QLabel("Cashier View"))
        logout = QPushButton("Logout")
        logout.clicked.connect(lambda: self.main_app.switch_to("login"))
        h.addWidget(logout)
        layout.addLayout(h)

        self.lbl = QLabel()
        layout.addWidget(self.lbl)
        
        btn = QPushButton("Refresh Stats")
        btn.clicked.connect(self.calc_stats)
        layout.addWidget(btn)
        self.setLayout(layout)

    def calc_stats(self):
        tot = sum(o['total'] for o in all_orders)
        self.lbl.setText(f"Total Revenue: {tot} EGP\nOrders: {len(all_orders)}")

# ==========================================
#           CLASS 5: CUSTOMER VIEW
# ==========================================
class CustomerView(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.cart = {}
        
        layout = QHBoxLayout()
        self.setLayout(layout)

        # Left: Menu
        left = QVBoxLayout()
        left.addWidget(QLabel("Menu"))
        back = QPushButton("Back")
        back.clicked.connect(lambda: self.main_app.switch_to("login"))
        left.addWidget(back)
        
        self.menu_box = QVBoxLayout()
        left.addLayout(self.menu_box)
        left.addStretch()
        layout.addLayout(left)

        # Right: Cart
        right = QVBoxLayout()
        self.cart_list = QListWidget()
        right.addWidget(QLabel("Cart"))
        right.addWidget(self.cart_list)
        self.lbl_tot = QLabel("Total: 0")
        right.addWidget(self.lbl_tot)
        
        chk = QPushButton("Checkout")
        chk.setStyleSheet("background-color: green; color: white;")
        chk.clicked.connect(self.checkout)
        right.addWidget(chk)
        layout.addLayout(right)

    def refresh_menu(self):
        for i in reversed(range(self.menu_box.count())): 
            w = self.menu_box.itemAt(i).widget()
            if w: w.setParent(None)
            
        for k, v in menu_items.items():
            btn = QPushButton(f"{k} - {v} EGP")
            btn.clicked.connect(lambda c, x=k: self.add_cart(x))
            self.menu_box.addWidget(btn)

    def add_cart(self, item):
        if item in self.cart: self.cart[item]['qty']+=1
        else: self.cart[item] = {'price': menu_items[item], 'qty':1}
        self.update_ui()

    def update_ui(self):
        self.cart_list.clear()
        tot = 0
        for k,v in self.cart.items():
            sub = v['qty']*v['price']
            self.cart_list.addItem(f"{k} x{v['qty']} = {sub}")
            tot += sub
        self.lbl_tot.setText(f"Total: {tot}")

    def checkout(self):
        global order_counter
        if not self.cart: return
        tot = sum(v['qty']*v['price'] for v in self.cart.values())
        items = ", ".join([f"{k} x{v['qty']}" for k, v in self.cart.items()])
        all_orders.append({"id": order_counter, "items": items, "total": tot, "status": "Pending"})
        order_counter += 1
        QMessageBox.information(self, "Done", "Order Sent!")
        self.cart.clear()
        self.update_ui()

# ==========================================
#           MAIN CONTROLLER
# ==========================================
class MainApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Restaurant POS")
        self.setGeometry(200, 100, 900, 600)
        self.stack = QStackedWidget()
        
        self.pages = {
            "login": LoginScreen(self),
            "owner": OwnerView(self),
            "service": ServiceView(self),
            "cashier": CashierView(self),
            "customer": CustomerView(self)
        }
        
        for p in self.pages.values(): self.stack.addWidget(p)
            
        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

    def switch_to(self, name):
        if name == "owner": self.pages["owner"].refresh_all()
        if name == "customer": self.pages["customer"].refresh_menu()
        if name == "service": self.pages["service"].refresh_orders()
        if name == "cashier": self.pages["cashier"].calc_stats()
        
        self.stack.setCurrentWidget(self.pages[name])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec_())
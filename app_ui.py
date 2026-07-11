# app_ui.py
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import json
from database import Database
from settings import Settings, FONT_NAME


class RestaurantApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("🏪 سیستم هوشمند مدیریت زنجیره‌ای رستوران‌ها")
        self.geometry("1300x800")
        self.minsize(1100, 700)

        self.db = Database()
        self.settings = Settings()
        self.cart = []
        self.selected_restaurant_id = None
        self.selected_restaurant_name = ""

        self._build_ui()

    def _build_ui(self):

        self.header = ctk.CTkFrame(self, height=65, corner_radius=0, fg_color=self.settings.get("HEADER_BG"))
        self.header.pack(fill="x", side="top")

        self.title_label = ctk.CTkLabel(self.header, text="🏪 سامانه مدیریت رستوران و ثبت سفارش",
                                        font=(FONT_NAME, 18, "bold"), text_color="#3b8ed0")
        self.title_label.pack(side="right", padx=20, pady=15)

        self.time_label = ctk.CTkLabel(self.header, text=f"📅 {datetime.now().strftime('%Y/%m/%d')}",
                                       font=(FONT_NAME, 13))
        self.time_label.pack(side="left", padx=20, pady=15)

        self.main_body = ctk.CTkFrame(self, fg_color="transparent")
        self.main_body.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_right_sidebar()
        self._build_left_content()

    def _build_right_sidebar(self):
        self.right_panel = ctk.CTkFrame(self.main_body, width=280, fg_color=self.settings.get("HEADER_BG"))
        self.right_panel.pack(side="right", fill="y", padx=(10, 0))
        self.right_panel.pack_propagate(False)

        ctk.CTkLabel(self.right_panel, text="🏢 مدیریت شعبه‌ها", font=(FONT_NAME, 14, "bold")).pack(pady=15)

        add_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        add_frame.pack(fill="x", padx=10, pady=5)

        self.rest_entry = ctk.CTkEntry(add_frame, placeholder_text="نام شعبه جدید...", font=(FONT_NAME, 12),
                                       justify="right")
        self.rest_entry.pack(side="right", fill="x", expand=True, padx=(5, 0))

        btn_add_rest = ctk.CTkButton(add_frame, text="➕", width=40, fg_color="#2ecc71", hover_color="#27ae60",
                                     command=self.add_restaurant)
        btn_add_rest.pack(side="left")

        ctk.CTkLabel(self.right_panel, text="📍 لیست شعبات فعال (انتخاب کنید):", font=(FONT_NAME, 11),
                     text_color="gray").pack(anchor="e", padx=10, pady=(15, 5))

        self.rest_list_frame = ctk.CTkScrollableFrame(self.right_panel, fg_color=self.settings.get("LIST_BG"))
        self.rest_list_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.btn_delete_rest = ctk.CTkButton(self.right_panel, text="🗑️ حذف شعبه انتخاب شده", fg_color="#e74c3c",
                                             hover_color="#c0392b", font=(FONT_NAME, 12),
                                             command=self.delete_restaurant)
        self.btn_delete_rest.pack(fill="x", padx=10, pady=15)

        self.load_restaurants()

    def _build_left_content(self):
        self.left_panel = ctk.CTkFrame(self.main_body, fg_color="transparent")
        self.left_panel.pack(side="left", fill="both", expand=True)

        self.tab_view = ctk.CTkTabview(self.left_panel)
        self.tab_view.pack(fill="both", expand=True)

        self.tab_order = self.tab_view.add("🛒 ثبت سفارش")
        self.tab_products = self.tab_view.add("📋 مدیریت محصولات منو")
        self.tab_history = self.tab_view.add("📜 تاریخچه فروش")

        self._setup_order_tab()
        self._setup_products_tab()
        self._setup_history_tab()

    def _setup_products_tab(self):
        form_frame = ctk.CTkFrame(self.tab_products, fg_color=self.settings.get("HEADER_BG"))
        form_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(form_frame, text="➕ افزودن آیتم جدید به منوی این شعبه", font=(FONT_NAME, 14, "bold")).pack(
            anchor="e", padx=15, pady=10)

        input_row = ctk.CTkFrame(form_frame, fg_color="transparent")
        input_row.pack(fill="x", padx=15, pady=10)

        btn_submit = ctk.CTkButton(input_row, text="➕ ثبت در منو", fg_color="#2ecc71", hover_color="#27ae60",
                                   font=(FONT_NAME, 12, "bold"), command=self.add_product)
        btn_submit.pack(side="left", padx=5)

        self.prod_price_entry = ctk.CTkEntry(input_row, placeholder_text="مثال: 250000", justify="right",
                                             font=(FONT_NAME, 12))
        self.prod_price_entry.pack(side="left", padx=5, fill="x", expand=True)
        ctk.CTkLabel(input_row, text="قیمت (تومان):", font=(FONT_NAME, 12)).pack(side="left", padx=5)

        self.prod_name_entry = ctk.CTkEntry(input_row, placeholder_text="مثال: پیتزا مخلوط بزرگ", justify="right",
                                            font=(FONT_NAME, 12))
        self.prod_name_entry.pack(side="left", padx=5, fill="x", expand=True)
        ctk.CTkLabel(input_row, text="نام محصول:", font=(FONT_NAME, 12)).pack(side="left", padx=5)

        table_frame = ctk.CTkFrame(self.tab_products)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.prod_scroll_frame = ctk.CTkScrollableFrame(table_frame, fg_color=self.settings.get("LIST_BG"))
        self.prod_scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def _setup_order_tab(self):
        self.cart_panel = ctk.CTkFrame(self.tab_order, width=380, fg_color=self.settings.get("HEADER_BG"))
        self.cart_panel.pack(side="left", fill="y", padx=(0, 10), pady=10)
        self.cart_panel.pack_propagate(False)

        ctk.CTkLabel(self.cart_panel, text="🛒 سبد خرید مشتری", font=(FONT_NAME, 14, "bold")).pack(pady=10)

        self.cart_list = ctk.CTkScrollableFrame(self.cart_panel, fg_color=self.settings.get("LIST_BG"))
        self.cart_list.pack(fill="both", expand=True, padx=10, pady=5)

        self.total_label = ctk.CTkLabel(self.cart_panel, text="💰 جمع کل فاکتور: ۰ تومان", font=(FONT_NAME, 15, "bold"),
                                        text_color="#2ecc71")
        self.total_label.pack(pady=10)

        action_frame = ctk.CTkFrame(self.cart_panel, fg_color="transparent")
        action_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(action_frame, text="🗑️ خالی کردن", fg_color="#e74c3c", hover_color="#c0392b",
                      font=(FONT_NAME, 12), command=self.clear_cart).pack(side="left", fill="x", expand=True, padx=3)
        ctk.CTkButton(action_frame, text="🧾 ثبت و چاپ فاکتور", fg_color="#2ecc71", hover_color="#27ae60",
                      font=(FONT_NAME, 12, "bold"), command=self.save_invoice).pack(side="right", fill="x", expand=True,
                                                                                    padx=3)

        self.menu_panel = ctk.CTkFrame(self.tab_order, fg_color="transparent")
        self.menu_panel.pack(side="right", fill="both", expand=True, pady=10)

        self.active_branch_label = ctk.CTkLabel(self.menu_panel, text="شعبه‌ای انتخاب نشده است",
                                                font=(FONT_NAME, 13, "bold"), text_color="#3b8ed0")
        self.active_branch_label.pack(anchor="e", padx=15, pady=5)

        self.menu_scroll = ctk.CTkScrollableFrame(self.menu_panel, fg_color=self.settings.get("LIST_BG"))
        self.menu_scroll.pack(fill="both", expand=True, padx=5, pady=5)

    def _setup_history_tab(self):
        main_h_frame = ctk.CTkFrame(self.tab_history, fg_color="transparent")
        main_h_frame.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(main_h_frame, text="📜 آرشیو کل فاکتورهای صادر شده", font=(FONT_NAME, 14, "bold")).pack(anchor="e",
                                                                                                            pady=5)

        self.history_scroll = ctk.CTkScrollableFrame(main_h_frame, fg_color=self.settings.get("LIST_BG"))
        self.history_scroll.pack(fill="both", expand=True, pady=5)
        self.load_history()

    def load_restaurants(self):
        for widget in self.rest_list_frame.winfo_children():
            widget.destroy()

        res = self.db.get_restaurants()
        for r_id, r_name in res:
            btn = ctk.CTkButton(
                self.rest_list_frame,
                text=f"🏢 {r_name}",
                font=(FONT_NAME, 12),
                fg_color="#2a2d2e",
                hover_color="#3b8ed0",
                anchor="e",
                command=lambda rid=r_id, name=r_name: self.select_restaurant(rid, name)
            )
            btn.pack(fill="x", pady=4, padx=5)

    def select_restaurant(self, rid, name):
        self.selected_restaurant_id = rid
        self.selected_restaurant_name = name
        self.active_branch_label.configure(text=f"📍 منوی فعال شعبه: {name}")
        self.cart.clear()
        self.update_cart()
        self.load_products()

    def add_restaurant(self):
        name = self.rest_entry.get().strip()
        if not name:
            messagebox.showwarning("خطا", "لطفاً نام شعبه را وارد کنید")
            return
        if self.db.add_restaurant(name):
            self.rest_entry.delete(0, "end")
            self.load_restaurants()
        else:
            messagebox.showerror("خطا", "این نام شعبه تکراری است")

    def delete_restaurant(self):
        if not self.selected_restaurant_id:
            messagebox.showwarning("خطا", "ابتدا یک شعبه را انتخاب کنید")
            return
        if messagebox.askyesno("تایید حذف", f"آیا از حذف شعبه '{self.selected_restaurant_name}' مطمئن هستید؟"):
            self.db.delete_restaurant(self.selected_restaurant_id)
            self.selected_restaurant_id = None
            self.selected_restaurant_name = ""
            self.active_branch_label.configure(text="شعبه‌ای انتخاب نشده است")
            self.load_restaurants()
            self.load_products()

    def add_product(self):
        if not self.selected_restaurant_id:
            messagebox.showwarning("خطا", "لطفاً ابتدا از منوی سمت راست یک شعبه انتخاب کنید")
            return
        name = self.prod_name_entry.get().strip()
        price_str = self.prod_price_entry.get().strip()

        if not name or not price_str:
            messagebox.showwarning("خطا", "پر کردن تمامی فیلدها الزامی است")
            return
        try:
            price = float(price_str)
        except ValueError:
            messagebox.showerror("خطا", "قیمت وارد شده باید عدد باشد")
            return

        self.db.add_product(name, price, self.selected_restaurant_id)
        self.prod_name_entry.delete(0, "end")
        self.prod_price_entry.delete(0, "end")
        self.load_products()

    def delete_product(self, pid):
        self.db.delete_product(pid)
        self.load_products()

    def load_products(self):
        for widget in self.prod_scroll_frame.winfo_children():
            widget.destroy()
        for widget in self.menu_scroll.winfo_children():
            widget.destroy()

        if not self.selected_restaurant_id:
            return

        prods = self.db.get_products(self.selected_restaurant_id)

        for p_id, p_name, p_price in prods:
            item_f = ctk.CTkFrame(self.prod_scroll_frame, fg_color=self.settings.get("CARD_BG"))
            item_f.pack(fill="x", pady=4, padx=5)

            btn_del = ctk.CTkButton(item_f, text="🗑️ حذف", fg_color="#e74c3c", hover_color="#c0392b", width=70,
                                    font=(FONT_NAME, 11), command=lambda pid=p_id: self.delete_product(pid))
            btn_del.pack(side="left", padx=10, pady=5)

            lbl_info = ctk.CTkLabel(item_f, text=f"{p_name}  ◀  {p_price:,.0f} تومان", font=(FONT_NAME, 12))
            lbl_info.pack(side="right", padx=10, pady=5)

        for idx, (p_id, p_name, p_price) in enumerate(prods):
            card = ctk.CTkFrame(self.menu_scroll, fg_color=self.settings.get("CARD_BG"), border_width=1,
                                border_color="#2a2d2e")
            card.grid(row=idx // 3, column=2 - (idx % 3), padx=8, pady=8, sticky="nsew")

            lbl_title = ctk.CTkLabel(card, text=p_name, font=(FONT_NAME, 13, "bold"))
            lbl_title.pack(pady=(10, 2))

            lbl_price = ctk.CTkLabel(card, text=f"{p_price:,.0f} تومان", font=(FONT_NAME, 12), text_color="#3b8ed0")
            lbl_price.pack(pady=2)

            btn_add = ctk.CTkButton(card, text="🛒 افزودن به سبد", fg_color="#3b8ed0", hover_color="#1f538d",
                                    font=(FONT_NAME, 11),
                                    command=lambda name=p_name, price=p_price: self.add_to_cart(name, price))
            btn_add.pack(pady=(5, 10), padx=10)

    def add_to_cart(self, name, price):
        self.cart.append({"name": name, "price": price})
        self.update_cart()

    def remove_from_cart(self, index):
        del self.cart[index]
        self.update_cart()

    def clear_cart(self):
        self.cart.clear()
        self.update_cart()

    def update_cart(self):
        for widget in self.cart_list.winfo_children():
            widget.destroy()

        total = 0
        for idx, item in enumerate(self.cart):
            item_f = ctk.CTkFrame(self.cart_list, fg_color="#2a2d2e")
            item_f.pack(fill="x", pady=2, padx=2)

            btn_rem = ctk.CTkButton(item_f, text="❌", fg_color="transparent", text_color="#e74c3c", width=25,
                                    hover_color="#323232", command=lambda i=idx: self.remove_from_cart(i))
            btn_rem.pack(side="left", padx=5)

            lbl_details = ctk.CTkLabel(item_f, text=f"{item['name']} ({item['price']:,.0f})", font=(FONT_NAME, 11))
            lbl_details.pack(side="right", padx=5)

            total += item['price']

        self.total_label.configure(text=f"💰 جمع کل فاکتور: {total:,.0f} تومان")

    def save_invoice(self):
        if not self.cart:
            messagebox.showwarning("خطا", "سبد خرید شما خالی است")
            return

        total = sum(i['price'] for i in self.cart)
        inv = self.db.add_invoice(self.selected_restaurant_name, self.cart, total)

        messagebox.showinfo("ثبت موفق", f"فاکتور با شماره {inv['number']}\nبا موفقیت در دیتابیس دیسک ثبت شد.")
        self.clear_cart()
        self.load_history()

    def load_history(self):
        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        invoices = self.db.get_invoices()
        for inv_num, rest_name, total_price, created_at in invoices:
            h_frame = ctk.CTkFrame(self.history_scroll, fg_color=self.settings.get("CARD_BG"))
            h_frame.pack(fill="x", pady=4, padx=5)

            lbl_date = ctk.CTkLabel(h_frame, text=created_at, font=(FONT_NAME, 11), text_color="gray")
            lbl_date.pack(side="left", padx=15, pady=8)

            info_text = f"📄 {inv_num}  |  🏢 شعبهر: {rest_name}  |  💰 مبلغ کل: {total_price:,.0f} تومان"
            lbl_info = ctk.CTkLabel(h_frame, text=info_text, font=(FONT_NAME, 12))
            lbl_info.pack(side="right", padx=15, pady=8)
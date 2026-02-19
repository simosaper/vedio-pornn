import os
import hashlib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import queue
import time
import webbrowser
from datetime import datetime


import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import socks
import socket

# --- License Manager Code ---
class LicenseManager:
    def __init__(self):
        self.license_file = "license.key"
        self.license_server_url = "https://raw.githubusercontent.com/simosaper/simosaper11/refs/heads/main/lol.txt"
        self.valid_licenses = set()
        self.fetch_licenses_threaded()
    
    def fetch_licenses_threaded(self):
        def fetch():
            try:
                response = requests.get(self.license_server_url, timeout=15)
                if response.status_code == 200:
                    licenses = set(line.strip() for line in response.text.split('\n') if line.strip())
                    self.valid_licenses = licenses
            except Exception as e:
                pass
        
        thread = threading.Thread(target=fetch, daemon=True)
        thread.start()
    
    def hash_key(self, key):
        return hashlib.sha256(key.strip().encode()).hexdigest()
    
    def save_license(self, key):
        with open(self.license_file, 'w') as f:
            f.write(key.strip())
    
    def load_license(self):
        if os.path.exists(self.license_file):
            with open(self.license_file, 'r') as f:
                return f.read().strip()
        return None
    
    def validate_license(self, key=None):
        if key:
            user_key = key.strip()
            hashed_key = self.hash_key(user_key)
            
            
            start_time = time.time()
            while len(self.valid_licenses) == 0 and time.time() - start_time < 10:
                time.sleep(0.1)
            
            if hashed_key in self.valid_licenses:
                self.save_license(user_key)
                return True, "✓ License activated successfully!"
            else:
                return False, "✗ Invalid license key. Please contact: t.me/simosaper11"
        
        saved_key = self.load_license()
        if not saved_key:
            return False, "✗ No license found. Please activate your license."
        
        hashed_saved = self.hash_key(saved_key)
        
        start_time = time.time()
        while len(self.valid_licenses) == 0 and time.time() - start_time < 10:
            time.sleep(0.1)
        
        if hashed_saved in self.valid_licenses:
            return True, "✓ License is active!"
        else:
            return False, "✗ License expired or invalid. Please contact: t.me/simosaper11"
    
    def show_license_window(self, root, enable_callback):
        license_window = tk.Toplevel(root)
        license_window.title("License Activation")
        license_window.geometry("500x350")
        license_window.configure(bg="#1e1e1e")
        license_window.resizable(False, False)
        license_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        tk.Label(
            license_window, 
            text="🔐 LICENSE ACTIVATION", 
            font=("Segoe UI", 18, "bold"), 
            fg="#3498db", 
            bg="#1e1e1e"
        ).pack(pady=20)
        
        tk.Label(
            license_window, 
            text="Enter your license key to continue using the tool", 
            fg="#ecf0f1", 
            bg="#1e1e1e",
            font=("Segoe UI", 10)
        ).pack()
        
        license_entry = tk.Entry(
            license_window, 
            width=50, 
            font=("Segoe UI", 12), 
            justify="center",
            bg="#2c3e50",
            fg="#ecf0f1",
            insertbackground="white",
            bd=2,
            relief="flat"
        )
        license_entry.pack(pady=20)
        license_entry.focus()
        license_entry.insert(0, "your name to take lince")
        
        status_label = tk.Label(
            license_window, 
            text="", 
            fg="#e74c3c", 
            bg="#1e1e1e",
            font=("Segoe UI", 10),
            wraplength=400
        )
        status_label.pack()
        
        def activate():
            key = license_entry.get().strip()
            if not key or key == "your name to take lince":
                status_label.config(text="Please enter a license key")
                return
            
            is_valid, message = self.validate_license(key)
            
            if is_valid:
                status_label.config(text=message, fg="#2ecc71")
                license_window.after(1500, license_window.destroy)
                enable_callback()
            else:
                status_label.config(text=message, fg="#e74c3c")
        
        btn_frame = tk.Frame(license_window, bg="#1e1e1e")
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Activate License",
            command=activate,
            bg="#3498db",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            width=15,
            height=2,
            cursor="hand2",
            activebackground="#2980b9",
            bd=0
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="Contact Developer",
            command=lambda: webbrowser.open("https://t.me/simosaper11"),
            bg="#9b59b6",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            width=15,
            height=2,
            cursor="hand2",
            activebackground="#8e44ad",
            bd=0
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Label(
            license_window, 
            text="For license key, contact: t.me/simosaper11", 
            fg="#95a5a6", 
            bg="#1e1e1e",
            font=("Segoe UI", 9)
        ).pack(pady=10)

# --- الإعدادات ---
VERSION = "v2.0"
CHECKED_FILE_GOOD = "Roundcube_Cpanel.txt"
CHECKED_FILE_BAD = "Not_Roundcube_Cpanel.txt"
CHECKED_FILE_GOOD_WITH_URLS = "Roundcube_Cpanel_With_URLs.txt"
NUM_THREADS = 50

# --- كلاس الفاحص (Checker Class) ---
class CpanelJudger:
    def __init__(self):
        self.mails = []
        self.proxies = []
        self.use_proxy = False
        self.proxy_type = 'http'
        self.results = {"matched": 0, "not_matched": 0}
        self.checked_count = 0
        self.total_mails = 0
        self.is_running = False
        self.mail_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
        self.current_email = ""
        self.save_urls = False

    def load_mails(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                self.mails = [line.strip() for line in f if line.strip()]
            self.total_mails = len(self.mails)
            return True, f"Loaded {self.total_mails} emails"
        except Exception as e:
            return False, f"Error loading file: {e}"

    def load_proxies(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                self.proxies = [line.strip() for line in f if line.strip() and ':' in line]
            return True, f"Loaded {len(self.proxies)} proxies"
        except Exception as e:
            return False, f"Error loading proxies: {e}"

    def get_session_with_proxy(self, proxy_str):
        session = requests.Session()
        
        retries = Retry(total=2, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retries)
        session.mount('http://', adapter)
        session.mount('https://', adapter)

        if self.use_proxy and proxy_str:
            if self.proxy_type == 'http':
                session.proxies = {
                    'http': f'http://{proxy_str}',
                    'https': f'http://{proxy_str}'
                }
            elif self.proxy_type == 'socks4':
                ip, port = proxy_str.split(':')
                socks.set_default_proxy(socks.SOCKS4, ip, int(port))
                socket.socket = socks.socksocket
        else:
            session.proxies = {}
            
        session.timeout = 10
        return session

    def check_mail(self, email, proxy=None):
        if '@' not in email:
            return None
        
        domain = email.split('@')[1].lower()
        
        urls_to_check = [
            f"http://webmail.{domain}",
            f"http://{domain}:2095",
            f"http://mail.{domain}",
            f"http://{domain}/webmail",
            f"http://{domain}:2082"
        ]
        
        session = self.get_session_with_proxy(proxy)
        
        for url in urls_to_check:
            try:
                response = session.head(url, allow_redirects=True, timeout=8)
                
                if response.status_code < 400:
                    if response.status_code < 300:
                        try:
                            get_response = session.get(url, timeout=8)
                            content = get_response.text.lower()
                            if 'cpanel' in content or 'roundcube' in content or 'webmail' in content or 'mail' in content or 'login' in content:
                                return url
                        except:
                            return url
                    else:
                        return url
                        
            except:
                continue
        
        return None

    def save_result(self, email, url=None):
        """حفظ النتيجة حسب وضع الحفظ"""
        try:
            if self.save_urls and url:
                # لو في وضع حفظ الروابط، نحفظ في الملف المخصص بالصيغة email,url
                with open(CHECKED_FILE_GOOD_WITH_URLS, 'a', encoding='utf-8') as f:
                    f.write(f"{email},{url}\n")
            elif not self.save_urls and url:
                # لو مش في وضع حفظ الروابط، نحفظ في الملف العادي (ايميل بس)
                with open(CHECKED_FILE_GOOD, 'a', encoding='utf-8') as f:
                    f.write(email + '\n')
            else:
                # الفاشل دايمًا في ملفه الخاص
                with open(CHECKED_FILE_BAD, 'a', encoding='utf-8') as f:
                    f.write(email + '\n')
        except Exception as e:
            print(f"Error saving {email}: {e}")

    def worker(self):
        while not self.stop_event.is_set():
            try:
                email, proxy = self.mail_queue.get(timeout=1)
            except queue.Empty:
                break
            
            # تحديث الايميل الحالي
            with self.lock:
                self.current_email = email
            
            # فحص الايميل
            result_url = self.check_mail(email, proxy)
            
            # تحديث النتائج والحفظ
            with self.lock:
                self.checked_count += 1
                if result_url:
                    self.results["matched"] += 1
                    self.save_result(email, result_url)  # هنا بنمرر الرابط
                else:
                    self.results["not_matched"] += 1
                    self.save_result(email)  # هنا منمررش رابط
            
            self.mail_queue.task_done()

    def start_checking(self):
        if not self.mails:
            return "No emails to check"
        
        self.is_running = True
        self.stop_event.clear()
        self.checked_count = 0
        self.results = {"matched": 0, "not_matched": 0}
        
        # تنظيف الملفات القديمة (اختياري)
        for file in [CHECKED_FILE_GOOD, CHECKED_FILE_BAD, CHECKED_FILE_GOOD_WITH_URLS]:
            try:
                if os.path.exists(file):
                    os.remove(file)
            except:
                pass
        
        # ملء الطابور بالايميلات
        for email in self.mails:
            if self.proxies and self.use_proxy:
                proxy = self.proxies[self.checked_count % len(self.proxies)] if self.proxies else None
                self.mail_queue.put((email, proxy))
            else:
                self.mail_queue.put((email, None))
        
        # تشغيل الثريدات
        for _ in range(NUM_THREADS):
            t = threading.Thread(target=self.worker, daemon=True)
            t.start()
        
        return f"Started checking {self.total_mails} emails"

    def stop_checking(self):
        self.stop_event.set()
        self.is_running = False

# --- واجهة المستخدم (GUI) ---
class CpanelJudgerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Roundcube CPanel Judger {VERSION}")
        self.root.geometry("650x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#2b2b2b")
        
        self.judger = CpanelJudger()
        self.license_manager = LicenseManager()
        self.tool_buttons = []
        self.license_btn = None
        
        self.setup_menu()
        self.setup_ui()
        self.check_license_on_start()
        
    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Contact", command=lambda: webbrowser.open("https://t.me/simosaper11"))
        help_menu.add_command(label="About", command=self.show_about)
        
    def show_about(self):
        messagebox.showinfo("About", f"Roundcube CPanel Judger {VERSION}\nDeveloped by: t.me/simosaper11")
        
    def setup_ui(self):
        # الإطار الرئيسي
        main_frame = tk.Frame(self.root, bg="#2b2b2b", padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان البرنامج
        title_label = tk.Label(main_frame, text=f"Roundcube CPanel Judger {VERSION}", 
                               font=('Arial', 16, 'bold'), fg="#61afef", bg="#2b2b2b")
        title_label.pack(pady=5)
        
        # --- إطار الإحصائيات ---
        stats_frame = tk.LabelFrame(main_frame, text="State", fg="#61afef", bg="#2b2b2b", 
                                    font=('Arial', 10, 'bold'), padx=10, pady=10)
        stats_frame.pack(fill=tk.X, pady=10)
        
        # متغيرات للإحصائيات
        self.mails_loaded_var = tk.StringVar(value="0")
        self.mails_queue_var = tk.StringVar(value="0")
        self.mails_checked_var = tk.StringVar(value="0")
        self.matched_var = tk.StringVar(value="0")
        self.not_matched_var = tk.StringVar(value="0")
        self.percentage_var = tk.StringVar(value="0%")
        self.proxy_count_var = tk.StringVar(value="0")
        
        # الألوان
        self.matched_color = "#2ecc71"  # اخضر
        self.not_matched_color = "#e74c3c"  # احمر
        
        # صفوف الاحصائيات
        row1_frame = tk.Frame(stats_frame, bg="#2b2b2b")
        row1_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(row1_frame, text="Mails Loaded:", fg="#abb2bf", bg="#2b2b2b", width=15, anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(row1_frame, textvariable=self.mails_loaded_var, fg="#61afef", bg="#2b2b2b", width=10, anchor=tk.W).pack(side=tk.LEFT)
        
        tk.Label(row1_frame, text="Mails In Queue:", fg="#abb2bf", bg="#2b2b2b", width=15, anchor=tk.W).pack(side=tk.LEFT, padx=(20,0))
        tk.Label(row1_frame, textvariable=self.mails_queue_var, fg="#61afef", bg="#2b2b2b", width=10, anchor=tk.W).pack(side=tk.LEFT)
        
        row2_frame = tk.Frame(stats_frame, bg="#2b2b2b")
        row2_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(row2_frame, text="Mails Checked:", fg="#abb2bf", bg="#2b2b2b", width=15, anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(row2_frame, textvariable=self.mails_checked_var, fg="#61afef", bg="#2b2b2b", width=10, anchor=tk.W).pack(side=tk.LEFT)
        
        matched_frame = tk.Frame(row2_frame, bg="#2b2b2b")
        matched_frame.pack(side=tk.LEFT, padx=(20,0))
        tk.Label(matched_frame, text="Matched:", fg="#abb2bf", bg="#2b2b2b").pack(side=tk.LEFT)
        self.matched_label = tk.Label(matched_frame, textvariable=self.matched_var, fg=self.matched_color, bg="#2b2b2b", font=('Arial', 9, 'bold'))
        self.matched_label.pack(side=tk.LEFT, padx=(2,10))
        
        not_matched_frame = tk.Frame(row2_frame, bg="#2b2b2b")
        not_matched_frame.pack(side=tk.LEFT)
        tk.Label(not_matched_frame, text="Not Matched:", fg="#abb2bf", bg="#2b2b2b").pack(side=tk.LEFT)
        self.not_matched_label = tk.Label(not_matched_frame, textvariable=self.not_matched_var, fg=self.not_matched_color, bg="#2b2b2b", font=('Arial', 9, 'bold'))
        self.not_matched_label.pack(side=tk.LEFT, padx=(2,0))
        
        row3_frame = tk.Frame(stats_frame, bg="#2b2b2b")
        row3_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(row3_frame, text="Matched Percentage:", fg="#abb2bf", bg="#2b2b2b", width=15, anchor=tk.W).pack(side=tk.LEFT)
        self.percentage_label = tk.Label(row3_frame, textvariable=self.percentage_var, fg="#f1c40f", bg="#2b2b2b", font=('Arial', 9, 'bold'))
        self.percentage_label.pack(side=tk.LEFT)
        
        tk.Label(row3_frame, text="Proxy Count:", fg="#abb2bf", bg="#2b2b2b", width=15, anchor=tk.W).pack(side=tk.LEFT, padx=(20,0))
        tk.Label(row3_frame, textvariable=self.proxy_count_var, fg="#61afef", bg="#2b2b2b", width=10, anchor=tk.W).pack(side=tk.LEFT)
        
        # --- Thread Count ---
        thread_frame = tk.Frame(main_frame, bg="#2b2b2b")
        thread_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(thread_frame, text="Thread Count:", fg="#abb2bf", bg="#2b2b2b").pack(side=tk.LEFT)
        self.thread_var = tk.StringVar(value=str(NUM_THREADS))
        thread_entry = tk.Entry(thread_frame, textvariable=self.thread_var, width=10, bg="#3e4452", fg="white", bd=0, relief=tk.FLAT)
        thread_entry.pack(side=tk.LEFT, padx=10)
        
        # --- Select Mail List File ---
        file_frame = tk.Frame(main_frame, bg="#2b2b2b")
        file_frame.pack(fill=tk.X, pady=5)
        
        self.file_path_var = tk.StringVar(value="No file selected")
        tk.Label(file_frame, textvariable=self.file_path_var, fg="#abb2bf", bg="#2b2b2b").pack(side=tk.LEFT)
        
        select_btn = tk.Button(file_frame, text="Select Mail List File", command=self.select_mail_file,
                              bg="#3e4452", fg="white", bd=0, padx=10, pady=5, cursor="hand2")
        select_btn.pack(side=tk.RIGHT)
        self.tool_buttons.append(select_btn)
        
        # --- Current Email Display ---
        current_email_frame = tk.Frame(main_frame, bg="#2b2b2b")
        current_email_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(current_email_frame, text="Current Email:", fg="#abb2bf", bg="#2b2b2b").pack(side=tk.LEFT)
        self.current_email_var = tk.StringVar(value="Waiting...")
        current_email_label = tk.Label(current_email_frame, textvariable=self.current_email_var, 
                                      fg="#e5c07b", bg="#2b2b2b", font=('Arial', 9, 'bold'))
        current_email_label.pack(side=tk.LEFT, padx=10)
        
        # --- Proxy Section ---
        proxy_main_frame = tk.Frame(main_frame, bg="#2b2b2b")
        proxy_main_frame.pack(fill=tk.X, pady=5)
        
        self.proxy_status_var = tk.StringVar(value="No Proxy Loaded")
        tk.Label(proxy_main_frame, textvariable=self.proxy_status_var, fg="#abb2bf", bg="#2b2b2b").pack(side=tk.LEFT)
        
        load_proxy_btn = tk.Button(proxy_main_frame, text="Load Proxy List", command=self.load_proxy_file,
                                   bg="#3e4452", fg="white", bd=0, padx=10, pady=5, cursor="hand2")
        load_proxy_btn.pack(side=tk.RIGHT)
        self.tool_buttons.append(load_proxy_btn)
        
        # Proxy options
        proxy_options_frame = tk.Frame(main_frame, bg="#2b2b2b")
        proxy_options_frame.pack(fill=tk.X, pady=5)
        
        self.http_var = tk.BooleanVar(value=True)
        self.socks4_var = tk.BooleanVar(value=False)
        
        tk.Checkbutton(proxy_options_frame, text="Http Proxy", variable=self.http_var, 
                      command=self.update_proxy_type, bg="#2b2b2b", fg="#abb2bf",
                      selectcolor="#2b2b2b", activebackground="#2b2b2b").pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(proxy_options_frame, text="Socks4 Proxy", variable=self.socks4_var, 
                      command=self.update_proxy_type, bg="#2b2b2b", fg="#abb2bf",
                      selectcolor="#2b2b2b", activebackground="#2b2b2b").pack(side=tk.LEFT, padx=10)
        
        # --- Save Login URL Option ---
        save_url_frame = tk.Frame(main_frame, bg="#2b2b2b")
        save_url_frame.pack(fill=tk.X, pady=10)
        
        self.save_url_var = tk.BooleanVar(value=False)
        save_url_check = tk.Checkbutton(save_url_frame, text="Save Login URL (Format: email,url)", 
                                       variable=self.save_url_var, bg="#2b2b2b", fg="#abb2bf",
                                       selectcolor="#2b2b2b", activebackground="#2b2b2b",
                                       command=self.toggle_save_urls)
        save_url_check.pack(side=tk.LEFT)
        self.tool_buttons.append(save_url_check)
        
        # Developer link
        link_label = tk.Label(main_frame, text="t.me/simosaper11", 
                              fg="#61afef", bg="#2b2b2b", cursor="hand2", 
                              font=('Arial', 10, 'underline'))
        link_label.pack(pady=10)
        link_label.bind("<Button-1>", lambda e: webbrowser.open("https://t.me/simosaper11"))
        
        # --- Status Bar ---
        status_frame = tk.Frame(main_frame, bg="#2b2b2b")
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_var = tk.StringVar(value="Ready...")
        status_label = tk.Label(status_frame, textvariable=self.status_var, 
                               fg="#98c379", bg="#2b2b2b", font=('Arial', 9))
        status_label.pack(side=tk.LEFT)
        
        # Control buttons
        control_frame = tk.Frame(main_frame, bg="#2b2b2b")
        control_frame.pack(fill=tk.X, pady=10)
        
        self.start_button = tk.Button(control_frame, text="▶ Start", command=self.start_checking,
                                     bg="#98c379", fg="white", font=('Arial', 10, 'bold'),
                                     bd=0, padx=20, pady=8, cursor="hand2", state=tk.DISABLED)
        self.start_button.pack(side=tk.LEFT, padx=5)
        self.tool_buttons.append(self.start_button)
        
        self.stop_button = tk.Button(control_frame, text="⏹ Stop", command=self.stop_checking,
                                    bg="#e06c75", fg="white", font=('Arial', 10, 'bold'),
                                    bd=0, padx=20, pady=8, cursor="hand2", state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        self.tool_buttons.append(self.stop_button)
        
        # License button
        self.license_btn = tk.Button(control_frame, text="Activate License", command=self.show_license_window,
                                     bg="#e5c07b", fg="black", font=('Arial', 9),
                                     bd=0, padx=15, pady=5, cursor="hand2")
        self.license_btn.pack(side=tk.RIGHT, padx=5)
        
        # Example email
        example_label = tk.Label(main_frame, text="", 
                                fg="#4b5263", bg="#2b2b2b")
        example_label.pack(side=tk.BOTTOM, pady=5)
        
    def toggle_save_urls(self):
        self.judger.save_urls = self.save_url_var.get()
        if self.judger.save_urls:
            self.status_var.set("Save URLs mode: ON - Results will be saved with URLs")
        else:
            self.status_var.set("Save URLs mode: OFF - Results will be saved as emails only")
        
    def update_proxy_type(self):
        if self.http_var.get():
            self.judger.proxy_type = 'http'
            self.socks4_var.set(False)
        elif self.socks4_var.get():
            self.judger.proxy_type = 'socks4'
            self.http_var.set(False)
        
        if self.judger.proxies:
            self.judger.use_proxy = True
    
    def check_license_on_start(self):
        is_valid, message = self.license_manager.validate_license()
        if is_valid:
            self.enable_tools()
            self.status_var.set("License active - Ready")
        else:
            self.disable_tools()
            self.status_var.set("License required - Tools disabled")
            # Show license window after a short delay
            self.root.after(1000, self.show_license_window)
    
    def show_license_window(self):
        self.license_manager.show_license_window(self.root, self.enable_tools)
    
    def enable_tools(self):
        for btn in self.tool_buttons:
            btn.config(state=tk.NORMAL, bg="#3e4452" if btn != self.start_button else "#98c379")
        self.license_btn.config(text="✓ License Active", bg="#2ecc71", fg="white")
        self.status_var.set("License active - Ready")
    
    def disable_tools(self):
        for btn in self.tool_buttons:
            btn.config(state=tk.DISABLED, bg="#4b5263")
        self.start_button.config(state=tk.DISABLED, bg="#4b5263")
        self.stop_button.config(state=tk.DISABLED, bg="#4b5263")
        self.license_btn.config(text="Activate License", bg="#e5c07b", fg="black")
        self.status_var.set("License required - Tools disabled")
    
    def select_mail_file(self):
        filepath = filedialog.askopenfilename(
            title="Select Mail List File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = self.judger.load_mails(filepath)
            if success:
                self.file_path_var.set(os.path.basename(filepath))
                self.mails_loaded_var.set(str(self.judger.total_mails))
                self.mails_queue_var.set(str(self.judger.total_mails))
                self.status_var.set(msg)
            else:
                messagebox.showerror("Error", msg)
    
    def load_proxy_file(self):
        filepath = filedialog.askopenfilename(
            title="Select Proxy List File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            success, msg = self.judger.load_proxies(filepath)
            if success:
                self.proxy_status_var.set(f"Loaded {len(self.judger.proxies)} proxies")
                self.proxy_count_var.set(str(len(self.judger.proxies)))
                self.judger.use_proxy = True
                self.status_var.set(msg)
            else:
                messagebox.showerror("Error", msg)
    
    def start_checking(self):
        global NUM_THREADS
        try:
            NUM_THREADS = int(self.thread_var.get())
            if NUM_THREADS < 1:
                NUM_THREADS = 1
        except:
            NUM_THREADS = 50
        
        msg = self.judger.start_checking()
        self.status_var.set(msg)
        
        self.start_button.config(state=tk.DISABLED, bg="#4b5263")
        self.stop_button.config(state=tk.NORMAL, bg="#e06c75")
        
        self.update_stats()
        threading.Thread(target=self.monitor_completion, daemon=True).start()
    
    def stop_checking(self):
        self.judger.stop_checking()
        self.status_var.set("Stopped by user")
        self.start_button.config(state=tk.NORMAL, bg="#98c379")
        self.stop_button.config(state=tk.DISABLED, bg="#4b5263")
    
    def monitor_completion(self):
        self.judger.mail_queue.join()
        if self.judger.is_running:
            self.root.after(0, self.checking_finished)
    
    def checking_finished(self):
        self.judger.is_running = False
        self.status_var.set("Completed!")
        
        self.start_button.config(state=tk.NORMAL, bg="#98c379")
        self.stop_button.config(state=tk.DISABLED, bg="#4b5263")
        
        # رسالة تأكيد
        good_file = CHECKED_FILE_GOOD_WITH_URLS if self.judger.save_urls else CHECKED_FILE_GOOD
        messagebox.showinfo("Completed", 
                           f"Finished checking {self.judger.total_mails} emails!\n\n"
                           f"Matched: {self.judger.results['matched']} (saved in {good_file})\n"
                           f"Not Matched: {self.judger.results['not_matched']} (saved in {CHECKED_FILE_BAD})")
    
    def update_stats(self):
        if self.judger.is_running or self.judger.checked_count > 0:
            # تحديث الايميل الحالي
            self.current_email_var.set(self.judger.current_email)
            
            # تحديث الاحصائيات
            self.mails_checked_var.set(str(self.judger.checked_count))
            self.mails_queue_var.set(str(self.judger.total_mails - self.judger.checked_count))
            self.matched_var.set(str(self.judger.results['matched']))
            self.not_matched_var.set(str(self.judger.results['not_matched']))
            
            # تحديث النسبة المئوية
            if self.judger.checked_count > 0:
                percent = (self.judger.results['matched'] / self.judger.checked_count) * 100
                self.percentage_var.set(f"{percent:.1f}%")
        
        self.root.after(1000, self.update_stats)

# --- تشغيل البرنامج ---
if __name__ == "__main__":
    try:
        import requests
        import urllib3
    except ImportError:
        print("Please install required libraries: pip install requests urllib3 pysocks")
        exit(1)
    
    root = tk.Tk()
    app = CpanelJudgerGUI(root)
    root.mainloop()
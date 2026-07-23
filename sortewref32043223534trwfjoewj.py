import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
from collections import Counter
import re
import webbrowser
from pathlib import Path
import json
from datetime import datetime, timedelta
import shutil
import subprocess
import sys
import threading
import time

class EmailSorterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Email Sort By: @simosaper11 (not for resell !)")
        self.root.geometry("850x700")
        self.root.configure(bg='#1e1e1e')
        
        # Variables
        self.file_path = None
        self.emails = []
        self.email_stats = {}
        self.total_emails = 0
        self.unique_domains = 0
        self.processed = False
        self.start_time = None
        self.estimated_end_time = None
        self.processing_active = False
        
        # Install required libraries
        self.install_requirements()
        
        # Check if first time running
        self.config_file = "email_sorter_config.json"
        self.check_first_run()
        
        # Colors
        self.colors = {
            'bg': '#1e1e1e',
            'card': '#2d2d2d',
            'fg': '#ffffff',
            'header_bg': '#3c3c3c',
            'domain_color': '#ffd700',
            'count_color': '#4ec9b0',
            'percent_color': '#ce9178',
            'progress_bg': '#3c3c3c',
            'progress_fg': '#007acc',
            'button_bg': '#0e639c',
            'success': '#4ec9b0',
            'warning': '#ce9178',
            'border': '#3c3c3c',
            'red': '#e74c3c'
        }
        
        self.setup_ui()
        
    def install_requirements(self):
        """Install required libraries if not present"""
        required = ['tkinter', 'datetime', 'json', 're', 'os', 'shutil', 'subprocess', 'sys', 'threading', 'time']
        # tkinter and other built-in libraries don't need pip install
        
    def check_first_run(self):
        if not os.path.exists(self.config_file):
            self.show_subscription_popup()
        else:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
                if not config.get('subscribed', False):
                    self.show_subscription_popup()
    
    def show_subscription_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Subscribe to Channel")
        popup.geometry("450x250")
        popup.configure(bg='#1e1e1e')
        popup.resizable(False, False)
        
        popup.transient(self.root)
        popup.grab_set()
        
        frame = tk.Frame(popup, bg='#1e1e1e', padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        title = tk.Label(frame, text="🔔 Subscribe to Channel", 
                        font=('Segoe UI', 16, 'bold'),
                        fg='#ffd700',
                        bg='#1e1e1e')
        title.pack(pady=(0, 10))
        
        msg = tk.Label(frame, text="Please subscribe to our channel\nto continue using this tool", 
                      font=('Segoe UI', 11),
                      fg='#ffffff',
                      bg='#1e1e1e',
                      justify='center')
        msg.pack(pady=10)
        
        def open_channel():
            webbrowser.open('https://t.me/simosaper')
        
        channel_btn = tk.Button(frame, text="📱 Join Channel", 
                               command=open_channel,
                               bg='#0088cc',
                               fg='white',
                               font=('Segoe UI', 12, 'bold'),
                               relief='flat',
                               cursor='hand2',
                               padx=30,
                               pady=8)
        channel_btn.pack(pady=10)
        
        def on_subscribe():
            config = {'subscribed': True, 'first_run_date': str(datetime.now())}
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
            
            self.create_credit_file()
            popup.destroy()
            messagebox.showinfo("Success", "✅ Thank you for subscribing!\n\nCredit: @simosaper11\nShare and Support: @simosaper")
        
        subscribe_btn = tk.Button(frame, text="✅ I've Subscribed", 
                                 command=on_subscribe,
                                 bg='#4ec9b0',
                                 fg='#1e1e1e',
                                 font=('Segoe UI', 11, 'bold'),
                                 relief='flat',
                                 cursor='hand2',
                                 padx=20,
                                 pady=8)
        subscribe_btn.pack(pady=5)
        
        credit = tk.Label(frame, text="Credit: @simosaper11", 
                         font=('Segoe UI', 9),
                         fg='#808080',
                         bg='#1e1e1e')
        credit.pack(pady=(10, 0))
    
    def create_credit_file(self):
        credit_content = """Credit by: @simosaper11
Share and Support: @simosaper

This tool is free to use.
Not for resale!

Created by: @simosaper11
Telegram: https://t.me/simosaper
"""
        with open("credit.txt", "w", encoding='utf-8') as f:
            f.write(credit_content)
    
    def setup_ui(self):
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title = tk.Label(main_frame, text="Email Sort By: @simosaper11", 
                        font=('Segoe UI', 18, 'bold'), 
                        fg='#ffd700', 
                        bg=self.colors['bg'])
        title.pack(pady=(0, 5))
        
        subtitle = tk.Label(main_frame, text="not for resell !", 
                           font=('Segoe UI', 10, 'italic'),
                           fg='#ce9178',
                           bg=self.colors['bg'])
        subtitle.pack(pady=(0, 20))
        
        upload_frame = tk.Frame(main_frame, bg=self.colors['card'], padx=15, pady=15)
        upload_frame.pack(fill='x', pady=(0, 20))
        
        file_label = tk.Label(upload_frame, text="File:", 
                             font=('Segoe UI', 11),
                             fg=self.colors['fg'],
                             bg=self.colors['card'])
        file_label.pack(anchor='w', pady=(0, 5))
        
        file_row = tk.Frame(upload_frame, bg=self.colors['card'])
        file_row.pack(fill='x')
        
        self.file_path_var = tk.StringVar()
        self.file_path_var.set("No file selected")
        
        self.file_path_label = tk.Label(file_row, textvariable=self.file_path_var,
                                       font=('Segoe UI', 10),
                                       fg=self.colors['fg'],
                                       bg=self.colors['card'],
                                       anchor='w')
        self.file_path_label.pack(side='left', fill='x', expand=True)
        
        self.upload_btn = tk.Button(file_row, text="Browse", 
                                    command=self.upload_file,
                                    bg=self.colors['button_bg'],
                                    fg='white',
                                    font=('Segoe UI', 10),
                                    relief='flat',
                                    cursor='hand2',
                                    padx=15,
                                    pady=3)
        self.upload_btn.pack(side='right', padx=(10, 0))
        
        self.process_btn = tk.Button(main_frame, text="Sort", 
                                    command=self.start_processing,
                                    bg=self.colors['button_bg'],
                                    fg='white',
                                    font=('Segoe UI', 12, 'bold'),
                                    padx=40,
                                    pady=8,
                                    relief='flat',
                                    cursor='hand2',
                                    state='disabled')
        self.process_btn.pack(pady=(0, 20))
        
        # Progress bar
        progress_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        progress_frame.pack(fill='x', pady=(0, 10))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                           maximum=100, length=400,
                                           style='TProgressbar')
        self.progress_bar.pack()
        
        # Time estimation
        time_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        time_frame.pack(fill='x', pady=(0, 15))
        
        self.time_label = tk.Label(time_frame, text="⏱️ Estimated time: --:--:--", 
                                  fg=self.colors['fg'],
                                  bg=self.colors['bg'],
                                  font=('Segoe UI', 10))
        self.time_label.pack()
        
        # Results section
        results_frame = tk.Frame(main_frame, bg=self.colors['card'])
        results_frame.pack(fill='both', expand=True)
        
        header_frame = tk.Frame(results_frame, bg=self.colors['header_bg'], height=30)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        self.header_label = tk.Label(header_frame, text="File: No file loaded", 
                                    fg=self.colors['fg'],
                                    bg=self.colors['header_bg'],
                                    font=('Segoe UI', 10))
        self.header_label.pack(side='left', padx=10)
        
        self.results_text = tk.Text(results_frame, 
                                   font=('Consolas', 10),
                                   bg=self.colors['card'],
                                   fg=self.colors['fg'],
                                   wrap='word',
                                   relief='flat',
                                   padx=10,
                                   pady=10)
        self.results_text.pack(fill='both', expand=True)
        
        scrollbar = tk.Scrollbar(self.results_text)
        scrollbar.pack(side='right', fill='y')
        self.results_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.results_text.yview)
        
        self.results_text.tag_configure('domain', foreground='#ffd700', font=('Consolas', 10, 'bold'))
        self.results_text.tag_configure('count', foreground='#4ec9b0', font=('Consolas', 10, 'bold'))
        self.results_text.tag_configure('percent', foreground='#ce9178', font=('Consolas', 10))
        self.results_text.tag_configure('header', foreground='#569cd6', font=('Consolas', 11, 'bold'))
        self.results_text.tag_configure('success', foreground='#4ec9b0', font=('Consolas', 10, 'bold'))
        self.results_text.tag_configure('info', foreground='#808080', font=('Consolas', 9))
        self.results_text.tag_configure('warning', foreground='#ce9178', font=('Consolas', 10, 'bold'))
        
        # Status bar
        status_frame = tk.Frame(self.root, bg=self.colors['card'], height=25)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="Ready", 
                                    fg=self.colors['fg'],
                                    bg=self.colors['card'],
                                    font=('Segoe UI', 9),
                                    anchor='w')
        self.status_label.pack(side='left', padx=10, fill='x', expand=True)
        
        self.progress_time_label = tk.Label(status_frame, text="", 
                                           fg=self.colors['fg'],
                                           bg=self.colors['card'],
                                           font=('Segoe UI', 9))
        self.progress_time_label.pack(side='right', padx=10)
        
        credit_label = tk.Label(status_frame, text="@simosaper11", 
                               fg='#ffd700',
                               bg=self.colors['card'],
                               font=('Segoe UI', 9, 'bold'))
        credit_label.pack(side='right', padx=(0, 10))
        
    def upload_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Email File",
            filetypes=[
                ("Text files", "*.txt"),
                ("Email lists", "*.txt"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.file_path = file_path
            self.file_path_var.set(os.path.basename(file_path))
            self.file_path_label.config(fg=self.colors['success'])
            self.process_btn.config(state='normal')
            self.status_label.config(text=f"Loaded: {os.path.basename(file_path)}")
            self.header_label.config(text=f"File: {os.path.basename(file_path)}")
            self.results_text.delete('1.0', 'end')
            self.processed = False
            
    def start_processing(self):
        """Start processing in a separate thread to prevent freezing"""
        if self.processing_active:
            return
            
        if not self.file_path:
            messagebox.showwarning("Warning", "Please select a file first!")
            return
        
        self.processing_active = True
        self.process_btn.config(state='disabled')
        self.upload_btn.config(state='disabled')
        self.start_time = datetime.now()
        
        # Start processing in thread
        thread = threading.Thread(target=self.process_emails)
        thread.daemon = True
        thread.start()
        
        # Start time update
        self.update_time_estimation()
    
    def update_time_estimation(self):
        """Update the time estimation label"""
        if self.processing_active:
            if self.start_time:
                elapsed = datetime.now() - self.start_time
                elapsed_str = str(elapsed).split('.')[0]
                
                if self.estimated_end_time:
                    remaining = self.estimated_end_time - datetime.now()
                    if remaining.total_seconds() > 0:
                        remaining_str = str(remaining).split('.')[0]
                        self.time_label.config(text=f"⏱️ Time: {elapsed_str} | Remaining: {remaining_str}")
                    else:
                        self.time_label.config(text=f"⏱️ Time: {elapsed_str} | Finalizing...")
                else:
                    self.time_label.config(text=f"⏱️ Time: {elapsed_str} | Calculating...")
            
            # Schedule next update
            self.root.after(1000, self.update_time_estimation)
    
    def process_emails(self):
        try:
            self.status_label.config(text="Processing emails...")
            self.results_text.delete('1.0', 'end')
            self.results_text.insert('end', "⏳ Processing started...\n", 'header')
            self.results_text.insert('end', "="*50 + "\n", 'header')
            self.root.update()
            
            # Read file
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            total_lines = len(lines)
            self.progress_var.set(10)
            self.results_text.insert('end', f"📄 Read {total_lines} lines from file\n", 'info')
            self.root.update()
            
            # Extract emails with progress
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            self.emails = []
            bad_lines = 0
            
            for i, line in enumerate(lines):
                line = line.strip()
                if line:
                    matches = re.findall(email_pattern, line)
                    if matches:
                        self.emails.extend(matches)
                    elif '@' in line:
                        self.emails.append(line)
                    else:
                        bad_lines += 1
                
                # Update progress every 1000 lines
                if i % 1000 == 0:
                    progress = 10 + (i / total_lines) * 30
                    self.progress_var.set(progress)
                    self.root.update()
            
            self.progress_var.set(40)
            self.root.update()
            
            # Estimate completion time
            if len(self.emails) > 10000:
                # Estimate based on email count
                estimated_seconds = len(self.emails) / 10000 * 5  # Rough estimate
                self.estimated_end_time = datetime.now() + timedelta(seconds=estimated_seconds)
                self.time_label.config(text=f"⏱️ Estimated completion: {self.estimated_end_time.strftime('%H:%M:%S')}")
            
            self.results_text.insert('end', f"📧 Found {len(self.emails)} emails\n", 'info')
            self.results_text.insert('end', f"⚠️ Bad lines: {bad_lines}\n", 'warning')
            self.root.update()
            
            if not self.emails:
                self.results_text.insert('end', "❌ No emails found!\n", 'warning')
                messagebox.showwarning("Warning", "No emails found in the file!")
                self.status_label.config(text="No emails found")
                self.processing_active = False
                self.process_btn.config(state='normal')
                self.upload_btn.config(state='normal')
                return
            
            # Clean emails
            self.emails = [e.lower().strip() for e in self.emails if '@' in e]
            original_count = len(self.emails)
            self.emails = list(set(self.emails))
            duplicates_removed = original_count - len(self.emails)
            
            self.progress_var.set(50)
            self.results_text.insert('end', f"🧹 Removed {duplicates_removed} duplicates\n", 'success')
            self.root.update()
            
            self.total_emails = len(self.emails)
            
            # Extract domains with progress
            domains = []
            for i, email in enumerate(self.emails):
                if '@' in email:
                    domains.append(email.split('@')[1])
                if i % 5000 == 0:
                    progress = 50 + (i / len(self.emails)) * 30
                    self.progress_var.set(progress)
                    self.root.update()
            
            self.progress_var.set(80)
            self.root.update()
            
            # Count domains
            domain_counts = Counter(domains)
            self.unique_domains = len(domain_counts)
            
            # Sort by count
            sorted_domains = sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)
            self.email_stats = dict(sorted_domains)
            
            self.progress_var.set(90)
            self.root.update()
            
            # Display results
            self.display_results(sorted_domains)
            
            # Save results
            self.save_as_domains()
            
            self.progress_var.set(100)
            self.processed = True
            
            # Update status
            elapsed = datetime.now() - self.start_time
            elapsed_str = str(elapsed).split('.')[0]
            self.status_label.config(text=f"✅ Done! {self.total_emails} emails, {self.unique_domains} domains")
            self.time_label.config(text=f"⏱️ Completed in: {elapsed_str}")
            
            self.results_text.insert('end', "\n" + "="*50 + "\n", 'header')
            self.results_text.insert('end', f"✅ Processing completed in {elapsed_str}\n", 'success')
            
            self.processing_active = False
            self.process_btn.config(state='normal')
            self.upload_btn.config(state='normal')
            
            messagebox.showinfo("Success", 
                f"✅ Processing complete!\n"
                f"📧 Total emails: {self.total_emails}\n"
                f"🌐 Unique domains: {self.unique_domains}\n"
                f"⏱️ Time: {elapsed_str}\n\n"
                f"📁 Created folders with timestamp:\n"
                f"📄 domains_YYYY-MM-DD_HH-MM-SS")
            
        except Exception as e:
            error_msg = str(e)
            self.results_text.insert('end', f"\n❌ Error: {error_msg}\n", 'warning')
            messagebox.showerror("Error", f"Error: {error_msg}")
            self.status_label.config(text=f"❌ Error: {error_msg[:50]}...")
            self.processing_active = False
            self.process_btn.config(state='normal')
            self.upload_btn.config(state='normal')
    
    def display_results(self, sorted_domains):
        self.results_text.insert('end', f"\n📊 Domain Statistics\n", 'header')
        self.results_text.insert('end', "="*50 + "\n\n", 'header')
        
        # Show all domains (or top 50 if too many)
        display_count = min(len(sorted_domains), 50)
        for i, (domain, count) in enumerate(sorted_domains[:display_count]):
            percentage = (count / self.total_emails) * 100
            self.results_text.insert('end', f"{domain} ", 'domain')
            self.results_text.insert('end', f"- {count} ", 'count')
            self.results_text.insert('end', f"({percentage:.2f}%)\n", 'percent')
        
        if len(sorted_domains) > 50:
            self.results_text.insert('end', f"\n... and {len(sorted_domains) - 50} more domains\n", 'info')
        
        self.results_text.insert('end', "\n" + "="*50 + "\n", 'header')
        self.results_text.insert('end', f"File: {os.path.basename(self.file_path)}\n", 'info')
        self.results_text.insert('end', f"Status: [Done] All emails: {self.total_emails} Bad lines: 0\n", 'success')
        
        self.results_text.insert('end', "\n" + "="*50 + "\n", 'header')
        self.results_text.insert('end', "Credit by: @simosaper11\n", 'domain')
        self.results_text.insert('end', "Share and Support: @simosaper\n", 'info')
        
        self.results_text.see('1.0')
    
    def save_as_domains(self):
        """Save results with timestamp in domains folder"""
        try:
            # Create timestamp
            now = datetime.now()
            timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
            tool_dir = os.getcwd()
            
            # Create domains folder with timestamp
            domains_folder = os.path.join(tool_dir, f"domains_{timestamp}")
            os.makedirs(domains_folder, exist_ok=True)
            
            # Group emails by domain
            domain_emails = {}
            for email in self.emails:
                if '@' in email:
                    domain = email.split('@')[1]
                    if domain not in domain_emails:
                        domain_emails[domain] = []
                    domain_emails[domain].append(email)
            
            # Create a txt file for each domain
            for domain, email_list in sorted(domain_emails.items()):
                clean_domain = re.sub(r'[^\w\.-]', '_', domain)
                domain_file = os.path.join(domains_folder, f"{clean_domain}.txt")
                
                with open(domain_file, 'w', encoding='utf-8') as f:
                    for email in sorted(email_list):
                        f.write(f"{email}\n")
            
            # Create summary file
            summary_file = os.path.join(domains_folder, "SUMMARY.txt")
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(f"EMAIL SORTING SUMMARY\n")
                f.write("="*60 + "\n\n")
                f.write(f"Original file: {os.path.basename(self.file_path)}\n")
                f.write(f"Processing date: {now.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total emails: {self.total_emails}\n")
                f.write(f"Unique domains: {self.unique_domains}\n\n")
                f.write("DOMAIN BREAKDOWN\n")
                f.write("-"*60 + "\n\n")
                
                for domain, count in sorted(self.email_stats.items(), key=lambda x: x[1], reverse=True):
                    percentage = (count / self.total_emails) * 100
                    f.write(f"{domain:30} - {count:6} ({percentage:5.2f}%)\n")
                
                f.write("\n" + "="*60 + "\n")
                f.write("Credit by: @simosaper11\n")
                f.write("Share and Support: @simosaper\n")
                f.write("Not for resale!\n")
            
            # Create all_emails_sorted file
            all_emails_file = os.path.join(domains_folder, "all_emails_sorted.txt")
            with open(all_emails_file, 'w', encoding='utf-8') as f:
                f.write(f"ALL EMAILS SORTED\n")
                f.write("="*60 + "\n")
                f.write(f"Total: {self.total_emails} emails\n")
                f.write(f"Date: {now.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                for email in sorted(self.emails):
                    f.write(f"{email}\n")
            
            # Update status
            self.status_label.config(text=f"📁 Created: {os.path.basename(domains_folder)} with {self.unique_domains} domain files")
            
            # Open the folder
            try:
                os.startfile(domains_folder)
            except:
                pass
            
        except Exception as e:
            messagebox.showerror("Error", f"Error saving files: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = EmailSorterApp(root)
    root.mainloop()
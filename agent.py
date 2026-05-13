"""
AetherTrade AI - MT5 Agent Core
Version: 2.0.0
Lisensi: Terenkripsi
"""

import asyncio
import websockets
import json
import requests
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
from datetime import datetime
import threading
import sys
import os

# ==================== CONFIG ====================
VPS_URL = "ws://aethertrade.duckdns.org:8765"
EXECUTOR_URL = "http://localhost:5555"
APP_NAME = "AetherTrade AI"
APP_VERSION = "2.0.0"

# ==================== COLORS ====================
BG_DARK = "#0d1117"
BG_CARD = "#161b22"
BG_INPUT = "#21262d"
BORDER = "#30363d"
GREEN = "#3fb950"
RED = "#f85149"
GOLD = "#e2b04a"
WHITE = "#c9d1d9"
GRAY = "#8b949e"
BLUE = "#58a6ff"

class AgentCore:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} - MT5 Agent v{APP_VERSION}")
        self.root.geometry("520x520")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)
        
        # Icon (jika ada)
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass
        
        # ==================== HEADER ====================
        header = tk.Frame(self.root, bg=BG_CARD, height=90)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text=APP_NAME, font=("Segoe UI", 22, "bold"), bg=BG_CARD, fg=GOLD).pack(pady=(15, 0))
        tk.Label(header, text=f"MT5 Agent v{APP_VERSION}", font=("Segoe UI", 9), bg=BG_CARD, fg=GRAY).pack()
        
        # ==================== SEPARATOR ====================
        tk.Frame(self.root, height=2, bg=GOLD).pack(fill="x")
        
        # ==================== MAIN CONTENT ====================
        main = tk.Frame(self.root, bg=BG_DARK)
        main.pack(fill="both", expand=True, padx=20, pady=15)
        
        # License Section
        lic_frame = tk.Frame(main, bg=BG_CARD, relief="solid", bd=1, highlightbackground=BORDER, highlightthickness=1)
        lic_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(lic_frame, text=" LICENSE KEY", font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=WHITE).pack(anchor="w", padx=12, pady=(10, 2))
        
        self.key_entry = tk.Entry(lic_frame, font=("Consolas", 11), bg=BG_INPUT, fg=GREEN, insertbackground=GREEN,
                                   relief="flat", bd=5, show="•")
        self.key_entry.pack(fill="x", padx=12, pady=(0, 10))
        self.key_entry.insert(0, "Masukkan License Key...")
        self.key_entry.bind("<FocusIn>", self._clear_placeholder)
        self.key_entry.bind("<FocusOut>", self._add_placeholder)
        self.key_entry.config(fg=GRAY)
        
        # Button Section
        btn_frame = tk.Frame(main, bg=BG_DARK)
        btn_frame.pack(fill="x", pady=(0, 10))
        
        self.connect_btn = tk.Button(btn_frame, text="CONNECT", command=self.connect,
                                      bg=GREEN, fg=BG_DARK, font=("Segoe UI", 11, "bold"),
                                      relief="flat", padx=20, pady=5, cursor="hand2", width=14)
        self.connect_btn.pack(side="left", padx=(0, 5))
        
        self.disconnect_btn = tk.Button(btn_frame, text="DISCONNECT", command=self.disconnect,
                                         bg=RED, fg="white", font=("Segoe UI", 11, "bold"),
                                         relief="flat", padx=20, pady=5, cursor="hand2", width=14, state="disabled")
        self.disconnect_btn.pack(side="left")
        
        # Status Section
        status_frame = tk.Frame(main, bg=BG_CARD, relief="solid", bd=1, highlightbackground=BORDER, highlightthickness=1)
        status_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(status_frame, text=" STATUS", font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=WHITE).pack(anchor="w", padx=12, pady=(10, 2))
        
        status_row = tk.Frame(status_frame, bg=BG_CARD)
        status_row.pack(fill="x", padx=12, pady=(0, 5))
        
        self.status_dot = tk.Canvas(status_row, width=10, height=10, bg=BG_CARD, highlightthickness=0)
        self.status_dot.pack(side="left", padx=(0, 8))
        self.dot = self.status_dot.create_oval(0, 0, 10, 10, fill=GRAY, outline="")
        
        self.status_label = tk.Label(status_row, text="Disconnected", font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=GRAY)
        self.status_label.pack(side="left")
        
        self.license_info = tk.Label(status_frame, text="", font=("Segoe UI", 8), bg=BG_CARD, fg=GRAY)
        self.license_info.pack(anchor="w", padx=12, pady=(0, 5))
        
        self.executor_info = tk.Label(status_frame, text="Executor: Waiting...", font=("Segoe UI", 8), bg=BG_CARD, fg=GRAY)
        self.executor_info.pack(anchor="w", padx=12, pady=(0, 10))
        
        # Log Section
        log_frame = tk.Frame(main, bg=BG_CARD, relief="solid", bd=1, highlightbackground=BORDER, highlightthickness=1)
        log_frame.pack(fill="both", expand=True)
        
        tk.Label(log_frame, text=" LOG", font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=WHITE).pack(anchor="w", padx=12, pady=(10, 2))
        
        self.log = scrolledtext.ScrolledText(log_frame, height=10, bg=BG_INPUT, fg=GREEN,
                                              font=("Consolas", 9), relief="flat", bd=5, wrap=tk.WORD)
        self.log.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.log.insert("end", "  AetherTrade AI MT5 Agent Ready\n")
        self.log.insert("end", "  Masukkan License Key dan klik CONNECT\n")
        self.log.configure(state="disabled")
        
        # ==================== FOOTER ====================
        footer = tk.Frame(self.root, bg=BG_CARD, height=25)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer, text=f"© 2026 {APP_NAME} | Secure Connection | v{APP_VERSION}",
                font=("Segoe UI", 7), bg=BG_CARD, fg=GRAY).pack(pady=4)
        
        # ==================== STATE ====================
        self.running = False
        self.is_placeholder = True
    
    def _clear_placeholder(self, event):
        if self.is_placeholder:
            self.key_entry.delete(0, "end")
            self.key_entry.config(fg=GREEN, show="•")
            self.is_placeholder = False
    
    def _add_placeholder(self, event):
        if self.key_entry.get() == "":
            self.key_entry.insert(0, "Masukkan License Key...")
            self.key_entry.config(fg=GRAY, show="")
            self.is_placeholder = True
    
    def log_msg(self, msg, color=None):
        self.log.configure(state="normal")
        t = datetime.now().strftime('%H:%M:%S')
        prefix = "  "
        self.log.insert("end", f"{prefix}[{t}] {msg}\n")
        self.log.see("end")
        self.log.configure(state="disabled")
    
    def set_status(self, text, color):
        self.status_label.config(text=text, fg=color)
        self.status_dot.itemconfig(self.dot, fill=color)
    
    def check_executor(self):
        try:
            r = requests.get(f"{EXECUTOR_URL}/ping", timeout=2)
            if r.status_code == 200:
                self.executor_info.config(text="Executor: Connected ✓", fg=GREEN)
                return True
        except:
            pass
        self.executor_info.config(text="Executor: Not Found ✗", fg=RED)
        return False
    
    def connect(self):
        if self.is_placeholder:
            messagebox.showwarning("License Required", "Masukkan License Key terlebih dahulu!")
            return
        
        key = self.key_entry.get().strip()
        if not key:
            messagebox.showwarning("License Required", "Masukkan License Key!")
            return
        
        self.check_executor()
        
        self.key_entry.config(state="disabled")
        self.connect_btn.config(state="disabled")
        self.disconnect_btn.config(state="normal")
        self.set_status("Connecting...", GOLD)
        self.log_msg("Connecting to server...")
        self.running = True
        
        threading.Thread(target=self.run_ws, args=(key,), daemon=True).start()
    
    def disconnect(self):
        self.running = False
        self.set_status("Disconnected", GRAY)
        self.key_entry.config(state="normal")
        self.connect_btn.config(state="normal")
        self.disconnect_btn.config(state="disabled")
        self.log_msg("Disconnected")
    
    def run_ws(self, key):
        async def main_ws():
            try:
                async with websockets.connect(VPS_URL) as ws:
                    await ws.send(json.dumps({"action": "auth", "key": key}))
                    resp = json.loads(await asyncio.wait_for(ws.recv(), timeout=15))
                    
                    if resp.get("status") != "OK":
                        msg = resp.get("message", "Invalid License")
                        self.root.after(0, lambda: self.log_msg(f"Error: {msg}"))
                        self.root.after(0, lambda: self.set_status("License Invalid", RED))
                        self.root.after(0, self.disconnect)
                        return
                    
                    pkg = resp.get("package", "?").upper()
                    exp = resp.get("expires", "Unknown")
                    
                    self.root.after(0, lambda: self.set_status(f"Active ({pkg})", GREEN))
                    self.root.after(0, lambda: self.log_msg(f"Connected - Package: {pkg}"))
                    
                    if exp != "Unknown":
                        try:
                            exp_date = datetime.fromisoformat(exp)
                            d_left = (exp_date - datetime.now()).days
                            info = f"License: {pkg} | Expires: {exp[:10]} | {d_left} days left"
                            self.root.after(0, lambda: self.license_info.config(text=info, fg=BLUE))
                            
                            if exp_date < datetime.now():
                                self.root.after(0, lambda: self.log_msg("LICENSE EXPIRED!"))
                                self.root.after(0, lambda: messagebox.showwarning("License Expired",
                                    "Lisensi Anda sudah expired!\nHubungi admin untuk perpanjang."))
                                self.root.after(0, self.disconnect)
                                return
                        except:
                            pass
                    
                    self.check_executor()
                    self.root.after(0, lambda: self.log_msg("Waiting for trading signals..."))
                    
                    while self.running:
                        try:
                            msg = await asyncio.wait_for(ws.recv(), timeout=30)
                            data = json.loads(msg)
                            if data.get("action") == "trade_signal":
                                sig = data["signal"]
                                try:
                                    r = requests.post(f"{EXECUTOR_URL}/order", json=sig, timeout=5)
                                    ok = r.json().get("success", False) if r.status_code == 200 else False
                                    status = "OK" if ok else "FAIL"
                                    icon = "✓" if ok else "✗"
                                    self.root.after(0, lambda s=sig, st=status: 
                                        self.log_msg(f"[{st}] {s['pair']} {s['direction']} @ {s['entry']} Lot: {s.get('lot','?')}"))
                                except:
                                    self.root.after(0, lambda: self.log_msg("[FAIL] Executor not responding"))
                        except asyncio.TimeoutError:
                            continue
                        except:
                            break
            except Exception as e:
                self.root.after(0, lambda: self.log_msg(f"Connection error: {str(e)[:80]}"))
            finally:
                self.root.after(0, self.disconnect)
        
        asyncio.run(main_ws())
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", lambda: (setattr(self, 'running', False), self.root.destroy()))
        self.root.mainloop()

if __name__ == "__main__":
    AgentCore().run()
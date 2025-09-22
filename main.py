import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
import platform
import subprocess
from ai_engine import MultimodalSearchEngine

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class FileSeeQApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("FileSeeQ")
        self.geometry("1200x750")
        self.resizable(False, False)
        self.search_engine = MultimodalSearchEngine()
        self.folder_path = ""
        self.create_sidebar()
        self.create_dashboard()

    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=280, height=750, corner_radius=0)
        sidebar.place(x=0, y=0)

        logo = ctk.CTkLabel(sidebar, text="FileSeeQ", font=("Segoe UI Bold", 28), anchor="w")
        logo.place(x=40, y=30)

        # Section title
        sec = ctk.CTkLabel(sidebar, text="Folder search", font=("Segoe UI", 18), anchor="w")
        sec.place(x=40, y=95)

        fs_btn = ctk.CTkButton(sidebar, text="Duplicate finder", font=("Segoe UI", 14), fg_color="#31374a", width=170, hover_color="#293866")
        fs_btn.place(x=40, y=140)

        saved_btn = ctk.CTkButton(sidebar, text="Saved", font=("Segoe UI", 14), fg_color="#31374a", width=170, hover_color="#293866")
        saved_btn.place(x=40, y=185)

        # Devices
        devices_label = ctk.CTkLabel(sidebar, text="Devices", font=("Segoe UI", 16, "bold"), anchor="w")
        devices_label.place(x=40, y=260)
        devices = [("Work Laptop", "💻", True), ("Personal Phone", "📱", False), ("Gaming PC", "🖥", True)]
        for idx, (name, icon, active) in enumerate(devices):
            oval = ctk.CTkLabel(sidebar, text="●", font=("Arial", 14), text_color="#4482f8" if active else "#747788")
            oval.place(x=40, y=300+40*idx)
            dlabel = ctk.CTkLabel(sidebar, text=f"{icon} {name}", font=("Segoe UI", 15), anchor="w")
            dlabel.place(x=68, y=300+40*idx)

    def create_dashboard(self):
        self.dashboard = ctk.CTkFrame(self, width=920, height=730, corner_radius=12)
        self.dashboard.place(x=270, y=10)

        self.tabs = ctk.CTkTabview(self.dashboard, width=890, height=700, corner_radius=12)
        self.tabs.place(x=15, y=15)
        self.tabs.add("AI Assistant Search")
        self.tabs.add("Global File Search")
        self.tabs.add("Register Folder")

        # AI Assistant Search Tab
        ai_tab = self.tabs.tab("AI Assistant Search")
        self.aidesc = ctk.CTkTextbox(ai_tab, width=570, height=80, font=("Segoe UI", 15))
        self.aidesc.place(x=38, y=40)
        self.aidesc.insert("1.0", "")
        self.aidesc._textbox.insert("1.0", "Describe the file you need, and our AI will find the best matches for you.\n(e.g., 'Find the marketing presentation from last quarter' or 'Show me vacation photos from 2023')")

        self.ai_search_btn = ctk.CTkButton(ai_tab, text="Search with AI", command=self.start_ai_search, width=220, font=("Segoe UI", 18))
        self.ai_search_btn.place(x=660, y=58)

        relevant_label = ctk.CTkLabel(ai_tab, text="Relevant files", font=("Segoe UI", 19, "bold"))
        relevant_label.place(x=38, y=145)
        self.result_box = ctk.CTkFrame(ai_tab, width=800, height=350, corner_radius=10)
        self.result_box.place(x=38, y=180)
        self.result_items_widgets = []

        # Global File Search Tab
        gtab = self.tabs.tab("Global File Search")
        search_lbl = ctk.CTkLabel(gtab, text="Search for files...", font=("Segoe UI", 15))
        search_lbl.place(x=33, y=33)
        self.globalsearch_entry = ctk.CTkEntry(gtab, font=("Segoe UI", 15), width=340)
        self.globalsearch_entry.place(x=190, y=29)
        self.search_ret_box = ctk.CTkFrame(gtab, width=820, height=410, corner_radius=10)
        self.search_ret_box.place(x=33, y=108)

        # Register Folder Tab
        rtab = self.tabs.tab("Register Folder")
        folder_label = ctk.CTkLabel(rtab, text="Register a Folder", font=("Segoe UI", 18, "bold"))
        folder_label.place(x=40, y=38)
        self.folder_entry = ctk.CTkEntry(rtab, width=410, font=("Segoe UI", 15), placeholder_text="Choose Folder No folder chosen")
        self.folder_entry.place(x=40, y=95)
        browse_btn = ctk.CTkButton(rtab, text="...", command=self.browse_folder, width=38)
        browse_btn.place(x=460, y=95)
        associate_label = ctk.CTkLabel(rtab, text="Associate with Device", font=("Segoe UI", 14))
        associate_label.place(x=40, y=155)
        self.device_dropdown = ctk.CTkOptionMenu(rtab, values=["Work Laptop", "Personal Phone", "Gaming PC"], width=300)
        self.device_dropdown.place(x=40, y=185)
        reg_btn = ctk.CTkButton(rtab, text="Register Folder Metadata", font=("Segoe UI", 16, "bold"), command=self.start_indexing)
        reg_btn.place(x=40, y=255)

    def browse_folder(self):
        fpath = filedialog.askdirectory()
        if fpath:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, fpath)
            self.folder_path = fpath

    def start_indexing(self):
        if not self.folder_entry.get():
            messagebox.showerror("No folder", "Please select a folder.")
            return
        messagebox.showinfo("Indexing", f"Started indexing {self.folder_entry.get()}")
        threading.Thread(target=self.index_thread, args=(self.folder_entry.get(),), daemon=True).start()

    def index_thread(self, folder):
        self.search_engine.index_folder(folder)
        messagebox.showinfo("Indexing", f"Indexing complete: {len(self.search_engine.file_paths)} files indexed.")

    def start_ai_search(self):
        prompt = self.aidesc.get("1.0", "end").strip()
        if not prompt:
            messagebox.showerror("Query missing", "Please describe your file or need.")
            return
        threading.Thread(target=self.ai_search_thread, args=(prompt,), daemon=True).start()

    def ai_search_thread(self, prompt):
        results = self.search_engine.search(prompt, top_k=10)
        self.show_ai_results(results)

    def show_ai_results(self, res):
        # Remove previous
        for w in self.result_items_widgets:
            w.destroy()
        self.result_items_widgets = []
        y = 10
        for file in res:
            item = ctk.CTkFrame(self.result_box, width=765, height=58, fg_color="#232947", corner_radius=7)
            item.place(x=15, y=y)
            fname_lbl = ctk.CTkLabel(item, text=file['filename'], font=('Segoe UI', 17, "bold"), anchor='w', width=530)
            fname_lbl.place(x=18, y=12)
            s_lbl = ctk.CTkLabel(item, text=f"{file['similarity']:.1f}%", font=('Segoe UI', 16), anchor='w', fg_color="#1f65df", corner_radius=6, width=76)
            s_lbl.place(x=623, y=12)
            open_btn = ctk.CTkButton(item, text="View >", width=62, command=lambda p=file['path']: self.open_file(p))
            open_btn.place(x=710, y=10)
            self.result_items_widgets.append(item)
            y += 65

    def open_file(self, path):
        try:
            if platform.system() == "Windows":
                os.startfile(path)
            elif platform.system() == "Darwin":
                subprocess.call(["open", path])
            else:
                subprocess.call(["xdg-open", path])
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {e}")

if __name__ == "__main__":
    app = FileSeeQApp()
    app.mainloop()

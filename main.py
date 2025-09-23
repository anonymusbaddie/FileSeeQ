import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
import platform
import subprocess
from ai_engine import MultimodalSearchEngine
from PIL import Image, ImageTk
import time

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

        # Create the logo with the custom 'F' icon and text, using CTkLabel for better theme integration
        logo_f_label = ctk.CTkLabel(
            sidebar, 
            text="F", 
            font=("Segoe UI Bold", 20), 
            text_color="white", 
            fg_color="#4482f8",
            width=25,
            height=25,
            corner_radius=5
        )
        logo_f_label.place(x=40, y=20)
        
        logo_text = ctk.CTkLabel(sidebar, text="FileSeeQ", font=("Segoe UI Bold", 28), anchor="w")
        logo_text.place(x=78, y=20)

        # Section title
        sec = ctk.CTkLabel(sidebar, text="Folder search", font=("Segoe UI", 18), anchor="w")
        sec.place(x=40, y=95)

        fs_btn = ctk.CTkButton(sidebar, text="Duplicate finder", font=("Segoe UI", 14), fg_color="#31374a", width=170, hover_color="#293866", command=lambda: self.tabs.set("Duplicate Finder"))
        fs_btn.place(x=40, y=140)

        saved_btn = ctk.CTkButton(sidebar, text="Saved", font=("Segoe UI", 14), fg_color="#31374a", width=170, hover_color="#293866", command=lambda: self.tabs.set("Saved"))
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
        self.tabs.add("Duplicate Finder")
        self.tabs.add("Saved")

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
        
        self.result_box = ctk.CTkScrollableFrame(ai_tab, width=800, height=350, corner_radius=10)
        self.result_box.place(x=38, y=180)
        self.result_items_widgets = []

        # Global File Search Tab
        gtab = self.tabs.tab("Global File Search")
        search_lbl = ctk.CTkLabel(gtab, text="Search for files...", font=("Segoe UI", 15))
        search_lbl.place(x=33, y=33)
        self.globalsearch_entry = ctk.CTkEntry(gtab, font=("Segoe UI", 15), width=340)
        self.globalsearch_entry.place(x=190, y=29)
        self.gsearch_btn = ctk.CTkButton(gtab, text="Search", width=100, font=("Segoe UI", 16), command=self.start_global_search)
        self.gsearch_btn.place(x=540, y=29)

        self.global_result_box = ctk.CTkScrollableFrame(gtab, width=820, height=410, corner_radius=10)
        self.global_result_box.place(x=33, y=108)
        self.global_widgets = []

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

        # Add a progress bar and status label
        self.progress_bar = ctk.CTkProgressBar(rtab, orientation="horizontal", width=500)
        self.progress_bar.set(0)
        self.progress_bar.place(x=40, y=320)
        self.progress_label = ctk.CTkLabel(rtab, text="Indexing progress: 0%", font=("Segoe UI", 14))
        self.progress_label.place(x=40, y=345)
        
        # Duplicate Finder Tab
        dupe_tab = self.tabs.tab("Duplicate Finder")
        dupe_label = ctk.CTkLabel(dupe_tab, text="Find Duplicates", font=("Segoe UI", 18, "bold"))
        dupe_label.place(x=40, y=38)
        dupe_desc = ctk.CTkLabel(dupe_tab, text="This will find and list all duplicate files and images in your indexed folders.", font=("Segoe UI", 14), text_color="#747788")
        dupe_desc.place(x=40, y=68)
        self.dupe_btn = ctk.CTkButton(dupe_tab, text="Find Duplicates", font=("Segoe UI", 16), command=self.start_duplicate_finder)
        self.dupe_btn.place(x=40, y=110)
        
        self.dupe_result_box = ctk.CTkScrollableFrame(dupe_tab, width=800, height=450, corner_radius=10)
        self.dupe_result_box.place(x=40, y=170)
        self.dupe_widgets = []

        # Saved Tab
        saved_tab = self.tabs.tab("Saved")
        saved_label = ctk.CTkLabel(saved_tab, text="Saved Embeddings", font=("Segoe UI", 18, "bold"))
        saved_label.place(x=40, y=38)
        
        self.saved_list_box = ctk.CTkScrollableFrame(saved_tab, width=820, height=500, corner_radius=10)
        self.saved_list_box.place(x=33, y=108)
        self.saved_widgets = []
        self.show_saved_folders()


    def show_saved_folders(self):
        # Clear previous widgets
        for w in self.saved_widgets:
            w.destroy()
        self.saved_widgets = []

        saved_folders = self.search_engine.get_saved_folders()
        if not saved_folders:
            no_folders_lbl = ctk.CTkLabel(self.saved_list_box, text="No saved folders found.", font=('Segoe UI', 16), text_color="#747788")
            no_folders_lbl.pack(pady=20)
            self.saved_widgets.append(no_folders_lbl)
            return

        for folder_path in saved_folders:
            folder_frame = ctk.CTkFrame(self.saved_list_box, height=50, fg_color="#232947", corner_radius=7)
            folder_frame.pack(pady=5, fill="x")
            
            name_lbl = ctk.CTkLabel(folder_frame, text=os.path.basename(folder_path), font=('Segoe UI', 15, "bold"), anchor='w')
            name_lbl.pack(side="left", padx=10)

            path_lbl = ctk.CTkLabel(folder_frame, text=folder_path, font=('Segoe UI', 12), text_color="#747788", anchor='w')
            path_lbl.pack(side="left", padx=10)
            
            # Add a button to load the folder
            load_btn = ctk.CTkButton(folder_frame, text="Load", width=60, command=lambda p=folder_path: self.load_folder(p))
            load_btn.pack(side="right", padx=10)
            
            self.saved_widgets.append(folder_frame)

    def load_folder(self, folder_path):
        messagebox.showinfo("Loading", f"Loading embeddings for {os.path.basename(folder_path)}...")
        # The AI engine will handle loading from the saved file based on a specific folder
        # For simplicity, we can reload the whole thing. In a more complex app, we'd load only that specific folder's data.
        self.search_engine.load_embeddings_from_folder(folder_path)
        indexed_files_count = len(self.search_engine.indexed_items)
        messagebox.showinfo("Loaded", f"Loaded {indexed_files_count} items from {os.path.basename(folder_path)}.")
        self.tabs.set("AI Assistant Search") # Switch to the search tab after loading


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
        
        self.progress_bar.set(0)
        self.progress_label.configure(text="Indexing progress: 0%")
        threading.Thread(target=self.index_thread, args=(self.folder_entry.get(),), daemon=True).start()

    def index_thread(self, folder):
        self.search_engine.index_folder(folder, progress_callback=self.update_progress)
        indexed_files_count = len(set(item['path'] for item in self.search_engine.indexed_items))
        messagebox.showinfo("Indexing", f"Indexing complete: {indexed_files_count} files indexed. Embeddings have been saved for faster future searches.")
        # Reset progress bar and label after completion
        self.progress_bar.set(0)
        self.progress_label.configure(text="Indexing progress: 0%")

    def update_progress(self, current, total):
        # This function will be called from the indexing thread.
        # Use a safe way to update UI from a different thread.
        self.after(0, self.update_progress_ui, current, total)

    def update_progress_ui(self, current, total):
        progress = current / total if total > 0 else 0
        self.progress_bar.set(progress)
        self.progress_label.configure(text=f"Indexing progress: {int(progress * 100)}%")

    def start_ai_search(self):
        if not self.search_engine.indexed_items:
            messagebox.showerror("No Index", "Please index a folder first using the 'Register Folder' tab.")
            return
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
            item.pack(pady=5)
            fname_lbl = ctk.CTkLabel(item, text=file['filename'], font=('Segoe UI', 17, "bold"), anchor='w', width=530)
            fname_lbl.place(x=18, y=12)
            s_lbl = ctk.CTkLabel(item, text=f"{file['similarity']:.1f}%", font=('Segoe UI', 16), anchor='w', fg_color="#1f65df", corner_radius=6, width=76)
            s_lbl.place(x=623, y=12)
            open_btn = ctk.CTkButton(item, text="View >", width=62, command=lambda p=file['path']: self.open_file(p))
            open_btn.place(x=710, y=10)
            self.result_items_widgets.append(item)

    def start_duplicate_finder(self):
        threading.Thread(target=self.duplicate_finder_thread, daemon=True).start()

    def duplicate_finder_thread(self, progress_callback=None):
        messagebox.showinfo("Duplicate Finder", "Searching for duplicates...")
        duplicates = self.search_engine.find_duplicates()
        self.show_duplicates(duplicates)
        messagebox.showinfo("Duplicate Finder", f"Search complete: {len(duplicates)} duplicate groups found.")

    def show_duplicates(self, duplicates):
        # Remove previous results
        for w in self.dupe_widgets:
            w.destroy()
        self.dupe_widgets = []

        for group in duplicates:
            group_frame = ctk.CTkFrame(self.dupe_result_box, fg_color="#232947", corner_radius=7)
            group_frame.pack(pady=10, fill="x")

            for i, item in enumerate(group):
                item_frame = ctk.CTkFrame(group_frame, height=45, fg_color="transparent")
                item_frame.pack(pady=2, fill="x", padx=10)
                
                fname_lbl = ctk.CTkLabel(item_frame, text=os.path.basename(item["path"]), font=('Segoe UI', 14), anchor='w')
                fname_lbl.pack(side="left", padx=5)

                if i == 0:
                    badge_lbl = ctk.CTkLabel(item_frame, text="Original", text_color="#0f9d58", font=('Segoe UI', 14, "bold"))
                    badge_lbl.pack(side="left", padx=5)
                else:
                    delete_btn = ctk.CTkButton(item_frame, text="Delete", width=60, fg_color="#ea4335", hover_color="#c32d21", command=lambda p=item["path"]: self.delete_file(p))
                    delete_btn.pack(side="right", padx=5)
                
                open_btn = ctk.CTkButton(item_frame, text="View", width=50, command=lambda p=item["path"]: self.open_file(p))
                open_btn.pack(side="right", padx=5)

            self.dupe_widgets.append(group_frame)


    def delete_file(self, path):
        if messagebox.askyesno("Delete File", f"Are you sure you want to delete {os.path.basename(path)}? This cannot be undone."):
            try:
                os.remove(path)
                messagebox.showinfo("Success", f"File deleted: {os.path.basename(path)}")
                self.start_duplicate_finder() # Refresh the list
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete file: {e}")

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

    def start_global_search(self):
        query = self.globalsearch_entry.get().strip()
        if not query:
            messagebox.showerror("Query missing", "Please enter a file name or keyword to search.")
            return
        threading.Thread(target=self.global_search_thread, args=(query,), daemon=True).start()

    def global_search_thread(self, query):
        results = self.search_engine.search_by_keywords(query)
        self.show_global_results(results)
    
    def show_global_results(self, results):
        # Clear previous results
        for widget in self.global_widgets:
            widget.destroy()
        self.global_widgets = []
        
        if not results:
            no_results_lbl = ctk.CTkLabel(self.global_result_box, text="No files found with that name or keyword.", font=('Segoe UI', 16), text_color="#747788")
            no_results_lbl.pack(pady=20)
            self.global_widgets.append(no_results_lbl)
            return

        for item in results:
            item_frame = ctk.CTkFrame(self.global_result_box, fg_color="#232947", corner_radius=7, height=45)
            item_frame.pack(pady=5, fill="x")

            fname_lbl = ctk.CTkLabel(item_frame, text=os.path.basename(item["path"]), font=('Segoe UI', 15), anchor='w')
            fname_lbl.pack(side="left", padx=10)

            open_btn = ctk.CTkButton(item_frame, text="View", width=60, command=lambda p=item["path"]: self.open_file(p))
            open_btn.pack(side="right", padx=10)
            self.global_widgets.append(item_frame)

if __name__ == "__main__":
    app = FileSeeQApp()
    app.mainloop()

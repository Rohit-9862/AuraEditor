import sys
import os
import customtkinter as ctk
from tkinter import font as tkFont
from tkinter import filedialog
from tkinter import messagebox
from tkinter import colorchooser




class AuraEditor():
    def __init__(self):
        self._external_open_path = None
        self.possible_file = "NoFile"
        if len(sys.argv) > 1:
            self.possible_file = sys.argv[1]
        if os.path.isfile(self.possible_file):
            self._external_open_path = self.possible_file

        self.root = ctk.CTk()
        self.TRANSPARENT = "transparent"
        self._default_fontsize = 14
        self._fixed_font = ctk.CTkFont(family="Arial", size=19)
        self._menu_id = -1#-1: No id, 0: FileMenu,1: EditMenu ,2: ViewMenu
        ctk.set_appearance_mode("dark")#"system" || "Dark" || "Light"
        self._font = ctk.CTkFont(family="Comic San MS", size=self._default_fontsize)
        self.root.title("AuraEditor")
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.menue_frame = ctk.CTkFrame(self.root, 
                                        bg_color=self.TRANSPARENT, 
                                        fg_color=self.TRANSPARENT,)
        self.text_frame = ctk.CTkFrame(self.root,
                                        bg_color=self.TRANSPARENT,
                                        fg_color=self.TRANSPARENT)
        self._mode = ctk.get_appearance_mode()
        self.has_open_toplevel = False
        self._menu_id = -1
        self.menu = False
        if self._mode == "Dark":
            self.text_color = "#FFFFFF"
            self.hover_color = "#8287AD"
        else:
            self.text_color = "#000000"
            self.hover_color = "#C2C2C2"
        # --- Undo / Redo Stacks ---
        self.undo_stack = []
        self.redo_stack = []
        self.last_text_snapshot = ""
        self._recording_enabled = True

        self._padx = 3
        self._pady = 3
    
    

    def openMenu(self,event=0):
        if not(self.has_open_toplevel):
            self.root.after(100)
            self._menu_id = 0#menu id
            x = self._File_menu.winfo_rootx()
            y= self._File_menu.winfo_rooty()+self._File_menu.winfo_height()
            self.menu = ctk.CTkToplevel(self.root)
            self._frame_for_popup = ctk.CTkFrame(self.menu, corner_radius=5)
            self._frame_for_popup.pack(fill="both", expand=True, padx=self._padx)
            self.menu.wm_overrideredirect(True)
            self.menu.attributes("-topmost", True)
            self.menu.geometry(f'+{x}+{y}')
            ctk.CTkButton(self._frame_for_popup, 
                        text="New", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT, 
                        text_color=self.text_color, 
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.openMenu_new_command,#Have to give command 
                        anchor="w").pack(pady=self._pady)
            
            ctk.CTkButton(self._frame_for_popup, 
                        text="Open", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT, 
                        text_color=self.text_color, 
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.openMenu_Open_command,#Have to give command 
                        anchor="w").pack(pady=self._pady)
            
            ctk.CTkButton(self._frame_for_popup, 
                        text="Save", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT, 
                        text_color=self.text_color, 
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.openMenu_save_command,#Have to give command 
                        anchor="w").pack(pady=self._pady)
            
            ctk.CTkButton(self._frame_for_popup, 
                        text="Save As", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT, 
                        text_color=self.text_color, 
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.openMenu_save_as_command,#Have to give command 
                        anchor="w").pack(pady=self._pady)
            
            ctk.CTkButton(self._frame_for_popup, 
                        text="Exit", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT, 
                        text_color=self.text_color, 
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.openMenu_exit_command,#Have to give command 
                        anchor="w").pack(pady=self._pady)
            self.root.bind_all("<Button-1>", self.cheack_global)
            self.has_open_toplevel = True

    def openMenu_Open_command(self):
        self.selected_button()
        self._TextBox.delete("0.0", "end")
        self._file_name = filedialog.askopenfile(title="Select a file", filetypes=[("Python files", "*.py"),("Text files", "*txt"), ("All files", "*.*")])
        if (self._file_name):
            with open(self._file_name.name, "r") as content:
                self._TextBox.insert("0.0", text=content.read())
                content.close()
    
    def openMenu_new_command(self):
        self.selected_button()
        if self._TextBox.get("0.0", "end-1c"):
            user_response = messagebox.askyesno(title="Unsaved changes", message="You have unsaved changes. Do you want to save before creating a new file?")
            if user_response:
                self.openMenu_save_command()
                self._TextBox.delete("0.0", "end")
            else:
                self._TextBox.delete("0.0", "end")
    
    def openMenu_save_command(self):
        self.selected_button()
        if hasattr(self, '_file_name') and self._file_name:
            with open(self._file_name.name, "w") as content:
                content.write(self._TextBox.get("0.0", "end-1c"))
                content.close()
        else:
            self.openMenu_save_as_command()

    def openMenu_save_as_command(self):
        self.selected_button()
        self._file_name = filedialog.asksaveasfile(defaultextension=".txt", filetypes=[("Python files", "*.py"),("Text files", "*.txt"), ("All files", "*.*")])
        if self._file_name:
            with open(self._file_name.name, "w") as content:
                content.write(self._TextBox.get("0.0", "end-1c"))
                content.close()

    def openMenu_exit_command(self):
        self.selected_button()
        if self._TextBox.get("0.0", "end-1c"):
            user_response = messagebox.askyesno(title="Unsaved changes", message="You have unsaved changes. Do you want to save before exiting?")
            if user_response:
                self.openMenu_save_command()
                self.root.destroy()
            else:
                self.root.destroy()
        else:
            self.root.destroy()

    def EditMenu(self,event=0):
        if not(self.has_open_toplevel):
            self.root.after(100)
            x = self._Edit_menu.winfo_rootx()
            y= self._Edit_menu.winfo_rooty()+self._Edit_menu.winfo_height()
            self.menu = ctk.CTkToplevel(self.root)
            self._menu_id = 1#menu id
            self.menu.wm_overrideredirect(True)
            self.menu.attributes("-topmost", True)
            self.menu.geometry(f'+{x}+{y}')
            self._frame_for_popup = ctk.CTkFrame(self.menu, corner_radius=5)
            self._frame_for_popup.pack(fill="both", expand=True, padx=self._padx)

            ctk.CTkButton(self._frame_for_popup, 
                        text="Redo", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT,  
                        text_color=self.text_color,
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.redo, #have to give command
                        anchor="w").pack(pady=self._pady)
            ctk.CTkButton(self._frame_for_popup, 
                        text="Undo", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT,  
                        text_color=self.text_color,
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.undo, #have to give command
                        anchor="w").pack(pady=self._pady)
                 
            ctk.CTkButton(self._frame_for_popup, 
                        text="_______", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT,  
                        text_color=self.text_color,
                        hover_color=self.hover_color,
                        state="disabled", 
                        anchor="w").pack(pady=self._pady)  
                   
            ctk.CTkButton(self._frame_for_popup, 
                        text="Font", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT,  
                        text_color=self.text_color,
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.open_font_window, #have to give command
                        anchor="w").pack(pady=self._pady)
            ctk.CTkButton(self._frame_for_popup, 
                        text="Find", 
                        fg_color=self.TRANSPARENT, 
                        bg_color=self.TRANSPARENT,  
                        text_color=self.text_color,
                        hover_color=self.hover_color,
                        font= self._fixed_font,
                        command=self.open_find_window,
                        anchor="w").pack(pady=self._pady)
            self.root.bind_all("<Button-1>", self.cheack_global)
            self.has_open_toplevel = True
       

    def record_text_change(self, event=None):
        """Record text changes into undo stack, avoid duplicates."""
        if not self._recording_enabled:
            return

        current_text = self._TextBox.get("0.0", "end-1c")

        
        if current_text != self.last_text_snapshot:
            self.undo_stack.append(self.last_text_snapshot)
            self.last_text_snapshot = current_text
            self.redo_stack.clear() 


    def undo(self, event=None):
        if not event:
            self.selected_button()
        if not self.undo_stack:
            return

        self._recording_enabled = False

        previous = self.undo_stack.pop()
        current = self._TextBox.get("0.0", "end-1c")
        self.redo_stack.append(current)

        self._TextBox.delete("0.0", "end")
        self._TextBox.insert("0.0", previous)
        
        self.last_text_snapshot = previous

        self._recording_enabled = True


    def redo(self, event=None):
        if not event:
            self.selected_button()
        if not self.redo_stack:
            return

        self._recording_enabled = False

        next_state = self.redo_stack.pop()
        current = self._TextBox.get("0.0", "end-1c")
        self.undo_stack.append(current)

        self._TextBox.delete("0.0", "end")
        self._TextBox.insert("0.0", next_state)

        self.last_text_snapshot = next_state

        self._recording_enabled = True
    
    def _on_text_modified(self, event=None):
        self._TextBox.edit_modified(0)  # reset flag
        self.record_text_change()

    
    def open_find_window(self, event=0):
        """Open a small popup window for find/search."""
        self.selected_button()
        if hasattr(self, "_find_window") and self._find_window.winfo_exists():
            self._find_entry.focus()
            return
        
        x = self._Edit_menu.winfo_rootx()+100
        y= self._Edit_menu.winfo_rooty()+self._Edit_menu.winfo_height()
        self._find_window = ctk.CTkToplevel(self.root)
        self._find_window.grab_set()               # Disable main window
        self._find_window.focus_force()            # Force focus on popup
        self._find_window.protocol("WM_DELETE_WINDOW", self.clear_and_close)
        self._find_window.geometry(f"+{x}+{y}")
        self._find_window.attributes("-topmost", True)
        self._find_window.wm_overrideredirect(True)
        self._find_window.resizable(False, False)

        ctk.CTkLabel(self._find_window, text="Find text:").pack(pady=5)
        
        self._find_entry = ctk.CTkEntry(self._find_window, width=260)
        self._find_entry.pack(pady=5)
        self._find_entry.focus()

        btn_frame = ctk.CTkFrame(self._find_window, fg_color=self.TRANSPARENT)
        btn_frame.pack(pady=5)

        ctk.CTkButton(btn_frame, text="Find All", width=80,
                    command=self.find_all).grid(row=0, column=0, padx=5)

        ctk.CTkButton(btn_frame, text="Next", width=80,
                    command=self.find_next).grid(row=0, column=1, padx=5)

        ctk.CTkButton(btn_frame, text="Clear", width=80,
                    command=self.clear_highlight).grid(row=0, column=2, padx=5)

        ctk.CTkButton(btn_frame, text="Close", command=self.clear_and_close).grid(row= 0, column=3)

    def clear_and_close(self):
        self.clear_highlight()
        self._find_window.destroy()
    
    def clear_highlight(self):
        """Remove all search highlights."""
        try:
            self._TextBox.tag_delete("find_highlight")
        except:
            pass

    def find_all(self):
        """Highlight all occurrences."""
        self.clear_highlight()
        needle = self._find_entry.get()

        if not needle:
            return

        self._TextBox.tag_config("find_highlight", background="#FFCC00", foreground="#000000")

        start = "1.0"
        count = 0
        while True:
            pos = self._TextBox.search(needle, start, stopindex="end")
            if not pos:
                break
            end = f"{pos}+{len(needle)}c"
            self._TextBox.tag_add("find_highlight", pos, end)
            start = end
            count += 1

        if count > 0:
            first = self._TextBox.search(needle, "1.0", stopindex="end")
            self._TextBox.see(first)

    def find_next(self):
        """Jump to next match."""
        needle = self._find_entry.get()
        if not needle:
            return

        self._TextBox.tag_config("find_highlight", background="#FFCC00", foreground="#000000")

        # find current cursor position
        index = self._TextBox.index("insert")

        pos = self._TextBox.search(needle, index, stopindex="end")

        # wrap search
        if not pos:
            pos = self._TextBox.search(needle, "1.0", stopindex="end")
            if not pos:
                return

        end = f"{pos}+{len(needle)}c"

        # clear previous highlight
        self.clear_highlight()
        self._TextBox.tag_add("find_highlight", pos, end)

        self._TextBox.mark_set("insert", end)
        self._TextBox.see(pos)

    def close_font_window(self):
        """Close font window and restore control to main window."""
        try:
            self._font_window.grab_release()
        except:
            pass
        self._font_window.destroy()

    def open_font_window(self):
        """Font selection window with size slider, family picker, and color chooser."""
        
        self.selected_button()
        if hasattr(self, "_font_window") and self._font_window.winfo_exists():
            return
        self._font_window = ctk.CTkToplevel(self.root)
        #self._font_window.transient(self.root)     # Attach to main window
        self._font_window.grab_set()               # Disable main window
        self._font_window.focus_force()            # Force focus on popup
        self._font_window.protocol("WM_DELETE_WINDOW", self.close_font_window)
        x = self._Edit_menu.winfo_rootx()
        y= self._Edit_menu.winfo_rooty()+self._Edit_menu.winfo_height()
        
        self._font_window.geometry(f"+{x}+{y}")
        self._font_window.wm_overrideredirect(True)
        #self._font_window.attributes("-topmost", True)
        self._font_window.resizable(False, False)

        # ========== Font Family ==========
        ctk.CTkLabel(self._font_window, text="Font Family:").pack(pady=5)

        available_fonts = sorted(tkFont.families())
        self._font_family_var = ctk.StringVar(value=self._font.cget("family"))

        self._font_family_menu = ctk.CTkOptionMenu(
            self._font_window,
            variable=self._font_family_var,
            values=available_fonts,
            width=250,
            command=lambda x: self.update_font_preview()
        )
        self._font_family_menu.pack(pady=5)

        # ========== Font Size ==========
        ctk.CTkLabel(self._font_window, text="Font Size:").pack(pady=5)

        self._size_var = ctk.IntVar(value=self._default_fontsize)

        self._size_slider = ctk.CTkSlider(
            self._font_window,
            from_=5,
            to=50,
            number_of_steps=50,
            command=lambda x: self.update_font_preview()
        )
        self._size_slider.set(self._default_fontsize)
        self._size_slider.pack(pady=5)

        # Number indicator
        self._size_label = ctk.CTkLabel(self._font_window, text=str(self._default_fontsize))
        self._size_label.pack()

        # ========== Font Color ==========
        ctk.CTkLabel(self._font_window, text="Font Color:").pack(pady=8)

        self._font_color = self.text_color

        self._color_btn = ctk.CTkButton(
            self._font_window,
            text="Choose Color",
            fg_color=self.hover_color,
            command=self.choose_font_color
        )
        self._color_btn.pack(pady=5)

        # ========== Preview ==========
        ctk.CTkLabel(self._font_window, text="Preview:").pack(pady=8)

        self._preview = ctk.CTkTextbox(self._font_window, height=80)
        self._preview.pack(padx=10, pady=5)
        self._preview.insert("0.0", "The quick brown fox jumps over the lazy dog.")

        self.update_font_preview()

        # ========== Buttons ==========
        btn_frame = ctk.CTkFrame(self._font_window, fg_color=self.TRANSPARENT)
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Apply", width=120,
                    command=self.apply_font_settings).grid(row=0, column=0, padx=10)

        ctk.CTkButton(btn_frame, text="Cancel", width=120,
                    command=self._font_window.destroy).grid(row=0, column=1, padx=10)
    def choose_font_color(self):
        """Open color chooser dialog."""
        color = colorchooser.askcolor(initialcolor=self._font_color)[1]
        if color:
            self._font_color = color
        self.update_font_preview()


    def update_font_preview(self):
        """Update preview text using current selections."""
        size = int(self._size_slider.get())
        family = self._font_family_var.get()

        self._size_label.configure(text=str(size))

        preview_font = ctk.CTkFont(family=family, size=size)
        self._preview.configure(font=preview_font, text_color=self._font_color)


    def apply_font_settings(self):
        """Apply chosen font settings to editor."""
        self._default_fontsize = int(self._size_slider.get())
        family = self._font_family_var.get()

        self._font = ctk.CTkFont(family=family, size=self._default_fontsize)

        self._TextBox.configure(font=self._font, text_color=self._font_color)

        self._font_window.destroy()

    def viewMenu(self, event=0):
        if not(self.has_open_toplevel):
            self.root.after(100)
            x = self._View_menu.winfo_rootx()
            y= self._View_menu.winfo_rooty()+self._View_menu.winfo_height()
            self.menu = ctk.CTkToplevel(self.root)
            self._menu_id = 2#menu id
            self.menu.wm_overrideredirect(True)
            self.menu.attributes("-topmost", True)
            self.menu.geometry(f'+{x}+{y}')
            self._frame_for_popup = ctk.CTkFrame(self.menu, corner_radius=5)
            self._frame_for_popup.pack(fill="both", expand=True, padx=self._padx)
            ctk.CTkButton(self._frame_for_popup, 
                          text="Zoom In", fg_color=self.TRANSPARENT,
                          bg_color=self.TRANSPARENT,
                          text_color=self.text_color, 
                          hover_color=self.hover_color,
                          font= self._fixed_font,
                          command=self.viewMenu_zoom_command, #have to give command
                          anchor="w").pack(pady=self._pady, anchor="w")
            ctk.CTkButton(self._frame_for_popup, 
                          text="Zoom Out", fg_color=self.TRANSPARENT,
                          bg_color=self.TRANSPARENT,
                          text_color=self.text_color, 
                          hover_color=self.hover_color,
                          font= self._fixed_font,
                          command=self.viewMenu_zoom_out_command, #have to give command
                          anchor="w").pack(pady=self._pady, anchor="w")            
            ctk.CTkButton(self._frame_for_popup, 
                          text="Change apparence",
                          fg_color=self.TRANSPARENT,
                          bg_color=self.TRANSPARENT,
                          text_color=self.text_color, 
                          hover_color=self.hover_color,
                          font= self._fixed_font,
                          command=self.viewMenu_change_theam_command, #have to give command
                          anchor="W").pack(pady=self._pady)
            self.root.bind_all("<Button-1>", self.cheack_global)
            self.has_open_toplevel = True
    
    def viewMenu_zoom_command(self):
        self.selected_button()
        if (self._default_fontsize + 5 < 120):
            self._default_fontsize +=5
            self._TextBox.configure(font=ctk.CTkFont(family="Comic San", size=self._default_fontsize))
    
    def viewMenu_zoom_out_command(self):
        self.selected_button()
        if (self._default_fontsize - 5 > 5):
            self._default_fontsize -=5
            self._TextBox.configure(font=ctk.CTkFont(family="Comic San", size=self._default_fontsize))

    def viewMenu_change_theam_command(self):
        try:
            mode = ctk.get_appearance_mode()
            self.destroy_toplevel()
            if mode == "Dark":
                self.text_color = "#000000"
                self.hover_color = "#C2C2C2"
                ctk.set_appearance_mode("light")
            else:
                self.text_color = "#FFFFFF"
                self.hover_color = "#8287AD"
                ctk.set_appearance_mode("dark")

            # ***** IMPORTANT FIX *****
            self._File_menu.configure(text_color=self.text_color, hover_color=self.hover_color)
            self._Edit_menu.configure(text_color=self.text_color, hover_color=self.hover_color)
            self._View_menu.configure(text_color=self.text_color, hover_color=self.hover_color)
        except Exception as e:
            print(e)


    def selected_button(self, event=0):
        if self.menu:
            if self.menu.winfo_exists():
                self.menu.destroy()
                self.root.unbind_all("<Button-1>")
                self.has_open_toplevel=False

    def destroy_toplevel(self,event=0):
        try:
            if self.menu:
                if self.menu.winfo_exists:
                    self.menu.destroy()
                    self.root.unbind_all("<Button-1>")
                    self.has_open_toplevel=False
        except Exception as e:
            print(e)

    def cheack_global(self,global_event):
        try:
            if self.menu.winfo_exists():
                x1 = self.menu.winfo_rootx()
                y1 = self.menu.winfo_rooty()
                x2 = x1+self.menu.winfo_width()
                y2 = y1+self.menu.winfo_height()
                if not (x1 <  global_event.x_root < x2 and y1 < global_event.y_root <y2):
                    self.menu.destroy()
                    self.root.unbind_all("<Button-1>")
                    self.has_open_toplevel=False
        except:
            self.root.unbind_all("<Button-1>")

    def open_on_hover_on_View_menu(self,event=0):
        if(self.has_open_toplevel and self._menu_id != 2):
            self.menu.destroy()
            self.has_open_toplevel = False
            self._menu_id = 2
            self.root.after(100, self.viewMenu)
    
    def open_on_hover_on_File_menu(self,event=0):
        if(self.has_open_toplevel and self._menu_id != 0):
            self.menu.destroy()
            self.has_open_toplevel = False
            self._menu_id = 0
            self.root.after(100, self.openMenu)

    def open_on_hover_on_Edit_menu(self,event=0):
        if(self.has_open_toplevel and self._menu_id != 1):
            self.menu.destroy()
            self.has_open_toplevel = False
            self._menu_id = 1
            self.root.after(100, self.EditMenu)

    

    def destroy_on_protocol(self):
        if self._TextBox.get("0.0", "end-1c"):
            user_response = messagebox.askyesno(title="Unsaved changes", message="You have unsaved changes. Do you want to save before exiting?")
            if user_response:
                self.openMenu_save_command()
                self.root.destroy()
            else:
                self.root.destroy()
        else:
            self.root.destroy()

 
    def mainloop(self):
        
        if self._external_open_path:
            try:
                with open(self._external_open_path, "r", encoding="utf-8", errors="ignore") as f:
                    self._TextBox.delete("0.0", "end")
                    self._TextBox.insert("0.0", f.read())
                class dummy:
                    name = self._external_open_path

                self._file_name = dummy()

            except Exception as e:
                print("Failed to open external file:", e)


        self._File_menu = ctk.CTkButton(master=self.menue_frame,
                                        text="File",
                                        fg_color=self.TRANSPARENT,
                                        bg_color=self.TRANSPARENT,
                                        hover_color=self.hover_color,
                                        text_color=self.text_color,
                                        corner_radius=5,
                                        font= self._fixed_font,
                                        command=self.openMenu, #change command
                                        anchor="w", width=50)
        
        self._Edit_menu = ctk.CTkButton(master=self.menue_frame,
                                        text="Edit",
                                        fg_color=self.TRANSPARENT,
                                        bg_color=self.TRANSPARENT,
                                        hover_color=self.hover_color,
                                        text_color=self.text_color,
                                        corner_radius=5,
                                        font= self._fixed_font,
                                        command=self.EditMenu, #change command
                                        anchor="w", width=50)
        
        self._View_menu = ctk.CTkButton(master=self.menue_frame,
                                        text="View",
                                        fg_color=self.TRANSPARENT,
                                        bg_color=self.TRANSPARENT,
                                        hover_color=self.hover_color,
                                        text_color=self.text_color,
                                        corner_radius=5,
                                        font= self._fixed_font,
                                        command=self.viewMenu, #change command
                                        anchor="w", width=50)
        self._TextBox = text = ctk.CTkTextbox(self.root, width=720, height=420, 
                                            activate_scrollbars=True, wrap="word")
        self._TextBox.bind("<<Modified>>", self._on_text_modified)
        
        self._File_menu.grid(row=0, column=0, sticky="W", padx=self._padx, pady=self._pady)
        self._Edit_menu.grid(row= 0, column=1, sticky="W", padx=self._padx, pady=self._pady)
        self._View_menu.grid(row=0, column=2, sticky="W", padx=self._padx, pady=self._pady)
        self.menue_frame.grid(row=0, column=0, sticky="W", padx=self._padx, pady=self._pady)
        self._TextBox.grid(row=1, column=0, padx=self._padx,pady=0 ,stick="NSEW")
        
        self._File_menu.bind("<Enter>", self.open_on_hover_on_File_menu)
        self._View_menu.bind("<Enter>", self.open_on_hover_on_View_menu)
        self._Edit_menu.bind("<Enter>", self.open_on_hover_on_Edit_menu)
        self.root.bind("<Configure>", self.destroy_toplevel)
        self.root.protocol("WM_DELETE_WINDOW", self.destroy_on_protocol)
        
        self.root.bind("<Control-n>", lambda e: self.openMenu_new_command())
        self.root.bind("<Control-o>", lambda e: self.openMenu_Open_command())
        self.root.bind("<Control-s>", lambda e: self.openMenu_save_command())
        self.root.bind("<Control-S>", lambda e: self.openMenu_save_as_command())
        self.root.bind("<Control-q>", lambda e: self.openMenu_exit_command())

        
        self.root.bind("<Control-z>", self.undo)
        self.root.bind("<Control-y>", self.redo)

        
        self.root.bind("<Control-f>", self.open_find_window)

        self.root.mainloop()

if __name__ == "__main__":
    _app = AuraEditor()
    _app.mainloop()
"""
Barcode Manager - Input Page Module
A refined Tkinter application for generating barcodes and managing product data.

Features:
- Product information form with auto-incrementing ITS numbers
- Automatic Code128 barcode generation
- Excel integration with hyperlinks to generated barcodes
- Input validation and error handling
- Improved UI with better fonts and layout
"""

import tkinter as tk
from tkinter import messagebox, PhotoImage, ttk, filedialog
from datetime import datetime
from pathlib import Path
import os
import barcode
from barcode.writer import ImageWriter
from openpyxl import load_workbook, Workbook
import re
from typing import Optional, Dict, Any
from config import config


class BarcodeGeneratorApp:
    """Main application class for the Barcode Generator."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.setup_paths()
        self.setup_ui()
        self.setup_variables()
        self.create_widgets()
        
    def setup_paths(self):
        """Configure file paths for Excel and barcode storage."""
        # Load paths from configuration
        self.excel_path = config.get_excel_path()
        self.barcode_dir = config.get_barcode_dir()
        
        # Create barcode directory if it doesn't exist
        self.barcode_dir.mkdir(parents=True, exist_ok=True)
        
    def setup_ui(self):
        """Configure the main window."""
        self.root.title("Barcode Input")
        
        # Set application icon
        try:
            icon_path = Path(r"C:\Users\Admin\Documents\Barcode Reader in Python\barcode_scanner.ico")
            if icon_path.exists():
                self.root.iconbitmap(str(icon_path))
        except Exception as e:
            print(f"Warning: Could not load icon: {e}")
        
        # Get window size from configuration
        width, height = config.get_window_size()
        self.root.geometry(f"{width}x{height}")
        self.root.resizable(True, True)
        
        # Configure fonts from configuration
        fonts = config.get_fonts()
        self.font_title = fonts["title"]
        self.font_label = fonts["label"]
        self.font_entry = fonts["entry"]
        self.font_button = fonts["button"]
        
        # Configure colors
        self.bg_color = "#f0f0f0"
        self.entry_bg = "#ffffff"
        self.button_bg = "#0078d4"
        self.button_fg = "#ffffff"
        
        self.root.configure(bg=self.bg_color)
        
    def setup_variables(self):
        """Initialize form variables."""
        # Get next ITS number
        self.its_value = self.get_next_its_number()
        
        # Create StringVar objects for form fields
        self.its_var = tk.StringVar(value=str(self.its_value))
        self.date_var = tk.StringVar(value=datetime.today().strftime("%m/%d/%y"))
        self.supplier_var = tk.StringVar()
        self.sku_var = tk.StringVar()
        self.sn_var = tk.StringVar()
        self.sold_to_var = tk.StringVar()
        self.item_name_var = tk.StringVar()
        self.sell_price_var = tk.StringVar()
        self.original_cost_var = tk.StringVar()
        
        # Store all variables in a dictionary for easy access
        self.form_vars = {
            'ITS': self.its_var,
            'Date': self.date_var,
            'Supplier': self.supplier_var,
            'SKU': self.sku_var,
            'S/N': self.sn_var,
            'Sold to': self.sold_to_var,
            'Item Name': self.item_name_var,
            'Sell price': self.sell_price_var,
            'Original Cost': self.original_cost_var
        }
        
        # Store the current barcode image path
        self.current_barcode_path: Optional[Path] = None
        
    def get_next_its_number(self) -> int:
        """Get the next available ITS number from Excel file."""
        try:
            if self.excel_path.exists():
                wb = load_workbook(self.excel_path)
                ws = wb.active
                
                # Get all values from column A (ITS column)
                its_values = []
                for row in ws.iter_rows(min_row=2, max_col=1, values_only=True):
                    if row[0] and str(row[0]).isdigit():
                        its_values.append(int(row[0]))
                
                if its_values:
                    return max(its_values) + 1
                else:
                    return config.get_default_its()
            else:
                return config.get_default_its()
        except Exception as e:
            print(f"Warning: Could not read Excel file for ITS number: {e}")
            return config.get_default_its()
            
    def create_widgets(self):
        """Create and layout all UI widgets."""
        # Main container with scrollbar
        self.create_scrollable_frame()
        
        # Title
        title_label = tk.Label(
            self.scrollable_frame, 
            text="Barcode Input", 
            font=self.font_title,
            bg=self.bg_color
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(20, 30), sticky="ew")
        
        # Form fields
        self.create_form_fields()
        
        # Buttons
        self.create_buttons()
        
        # Barcode display area
        self.create_barcode_display()
        
        # Status label
        self.status_label = tk.Label(
            self.scrollable_frame,
            text="Ready to generate barcode",
            font=("Segoe UI", 10),
            bg=self.bg_color,
            fg="#666666"
        )
        self.status_label.grid(row=len(self.form_vars) + 6, column=0, columnspan=2, pady=(10, 20))
        
    def create_scrollable_frame(self):
        """Create a scrollable frame for the form."""
        # Create main frame
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create canvas and scrollbar
        self.canvas = tk.Canvas(main_frame, bg=self.bg_color, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.bg_color)
        
        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        
    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling."""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
    def create_form_fields(self):
        """Create form input fields."""
        row = 1
        
        for field_name, var in self.form_vars.items():
            # Create label
            label = tk.Label(
                self.scrollable_frame,
                text=f"{field_name}:",
                font=self.font_label,
                bg=self.bg_color,
                anchor="w"
            )
            label.grid(row=row, column=0, sticky="w", padx=(0, 10), pady=5)
            
            # Create entry widget
            entry = tk.Entry(
                self.scrollable_frame,
                textvariable=var,
                font=self.font_entry,
                bg=self.entry_bg,
                width=40,
                relief="solid",
                bd=1
            )
            entry.grid(row=row, column=1, sticky="ew", padx=(0, 0), pady=5)
            
            # Add validation for specific fields
            if field_name == "Date":
                entry.bind("<FocusOut>", self.validate_date)
            elif field_name in ["Sell price", "Original Cost"]:
                entry.bind("<KeyRelease>", lambda e, field=field_name: self.validate_price(field))
                
            row += 1
            
        # Configure column weights
        self.scrollable_frame.grid_columnconfigure(1, weight=1)
        
    def create_buttons(self):
        """Create action buttons."""
        button_frame = tk.Frame(self.scrollable_frame, bg=self.bg_color)
        button_frame.grid(row=len(self.form_vars) + 2, column=0, columnspan=2, pady=20, sticky="ew")
        
        # Generate Barcode button
        self.generate_btn = tk.Button(
            button_frame,
            text="Generate Barcode",
            command=self.generate_barcode,
            font=self.font_button,
            bg=self.button_bg,
            fg=self.button_fg,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.generate_btn.pack(side="left", padx=(0, 10))
        
        # Clear Form button
        clear_btn = tk.Button(
            button_frame,
            text="Clear Form",
            command=self.clear_form,
            font=self.font_button,
            bg="#6c757d",
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        clear_btn.pack(side="left", padx=(0, 10))
        
        # Reset ITS button
        reset_btn = tk.Button(
            button_frame,
            text="Reset ITS",
            command=self.reset_its,
            font=self.font_button,
            bg="#28a745",
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        reset_btn.pack(side="left", padx=(0, 10))
        
        # Settings button
        settings_btn = tk.Button(
            button_frame,
            text="Settings",
            command=self.open_settings,
            font=self.font_button,
            bg="#6f42c1",
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        settings_btn.pack(side="left")
        
    def create_barcode_display(self):
        """Create area for displaying generated barcode."""
        self.barcode_frame = tk.Frame(self.scrollable_frame, bg=self.bg_color)
        self.barcode_frame.grid(row=len(self.form_vars) + 3, column=0, columnspan=2, pady=20, sticky="ew")
        
        self.barcode_label = tk.Label(
            self.barcode_frame,
            text="Generated barcode will appear here",
            font=("Segoe UI", 10),
            bg=self.bg_color,
            fg="#666666"
        )
        self.barcode_label.pack()
        
        # Bind click event to open image
        self.barcode_label.bind("<Button-1>", self.open_barcode_image)
        
    def validate_date(self, event):
        """Validate date format."""
        date_str = self.date_var.get().strip()
        if date_str:
            try:
                datetime.strptime(date_str, "%m/%d/%y")
                self.update_status("Date format is valid", "success")
            except ValueError:
                self.update_status("Date must be in MM/DD/YY format", "error")
                self.date_var.set(datetime.today().strftime("%m/%d/%y"))
                
    def validate_price(self, field_name):
        """Validate price fields."""
        value = self.form_vars[field_name].get().strip()
        if value:
            # Remove any non-numeric characters except decimal point
            cleaned = re.sub(r'[^\d.]', '', value)
            if cleaned != value:
                self.form_vars[field_name].set(cleaned)
                
    def validate_form(self) -> bool:
        """Validate all form fields."""
        errors = []
        
        # Check required fields
        required_fields = ['ITS', 'Date', 'Supplier', 'Item Name']
        for field in required_fields:
            if not self.form_vars[field].get().strip():
                errors.append(f"{field} is required")
                
        # Validate date format
        try:
            datetime.strptime(self.date_var.get().strip(), "%m/%d/%y")
        except ValueError:
            errors.append("Date must be in MM/DD/YY format")
            
        # Validate ITS number (should be numeric)
        if not self.its_var.get().strip().isdigit():
            errors.append("ITS must be a number")
            
        # Check for duplicate ITS
        if self.check_duplicate_its():
            errors.append(f"ITS {self.its_var.get()} already exists in Excel")
            
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return False
            
        return True
        
    def check_duplicate_its(self) -> bool:
        """Check if ITS number already exists in Excel."""
        try:
            if self.excel_path.exists():
                wb = load_workbook(self.excel_path)
                ws = wb.active
                
                its_values = [str(cell.value) for cell in ws['A'][1:] if cell.value]
                return self.its_var.get().strip() in its_values
            return False
        except Exception:
            return False
            
    def generate_barcode(self):
        """Generate barcode and save to Excel."""
        if not self.validate_form():
            return
            
        try:
            # Prepare barcode data
            its = self.its_var.get().strip()
            supplier = self.supplier_var.get().strip()
            date_str = self.date_var.get().strip()
            date_obj = datetime.strptime(date_str, "%m/%d/%y")
            date_compact = date_obj.strftime("%m%d%y")
            
            barcode_value = f"{its}{supplier}{date_compact}"
            
            # Generate timestamp for filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_filename = f"{barcode_value}_{timestamp}.png"
            image_path = self.barcode_dir / image_filename
            
            # Generate barcode image
            self.update_status("Generating barcode...", "info")
            code128 = barcode.get_barcode_class('code128')
            code = code128(barcode_value, writer=ImageWriter())
            code.save(str(image_path.with_suffix('')))
            
            # Display the barcode image
            self.display_barcode_image(image_path)
            
            # Save to Excel
            self.save_to_excel(image_path)
            
            self.update_status(f"Success! Barcode saved: {image_filename}", "success")
            
        except Exception as e:
            self.update_status(f"Error generating barcode: {str(e)}", "error")
            messagebox.showerror("Barcode Generation Error", f"Failed to generate barcode:\n{str(e)}")
            
    def display_barcode_image(self, image_path: Path):
        """Display the generated barcode image."""
        try:
            # Load and display the image
            img = PhotoImage(file=str(image_path))
            self.barcode_label.configure(image=img, text="")
            self.barcode_label.image = img  # Keep a reference
            
            # Update the label text to show it's clickable
            self.barcode_label.configure(text="Click to open barcode image")
            
            # Store the current barcode path
            self.current_barcode_path = image_path
            
        except Exception as e:
            self.barcode_label.configure(
                text=f"Error loading image: {str(e)}",
                image=""
            )
            
    def save_to_excel(self, image_path: Path):
        """Save form data and barcode link to Excel."""
        try:
            # Prepare data
            data = {key.upper(): var.get().strip() for key, var in self.form_vars.items()}
            hyperlink_formula = f'=HYPERLINK("{image_path}", "View Barcode")'
            
            # Load or create workbook
            if self.excel_path.exists():
                wb = load_workbook(self.excel_path)
                ws = wb.active
                
                # Get existing headers
                headers = [cell.value for cell in ws[1]]
                if 'BARCODE' not in headers:
                    ws.cell(row=1, column=len(headers) + 1, value='BARCODE')
                    headers.append('BARCODE')
            else:
                wb = Workbook()
                ws = wb.active
                headers = list(data.keys()) + ['BARCODE']
                ws.append(headers)
                
            # Prepare row data
            row_data = [data.get(h, "") for h in headers[:-1]]  # All fields except barcode
            row_data.append(hyperlink_formula)
            ws.append(row_data)
            
            # Save workbook
            wb.save(self.excel_path)
            
        except Exception as e:
            raise Exception(f"Failed to save to Excel: {str(e)}")
            
    def open_barcode_image(self, event):
        """Open the barcode image with default viewer."""
        if self.current_barcode_path and self.current_barcode_path.exists():
            try:
                os.startfile(self.current_barcode_path)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image:\n{str(e)}")
                
    def clear_form(self):
        """Clear all form fields."""
        for var in self.form_vars.values():
            if var == self.its_var:
                # Reset ITS to next available number
                var.set(str(self.get_next_its_number()))
            elif var == self.date_var:
                # Reset date to today
                var.set(datetime.today().strftime("%m/%d/%y"))
            else:
                var.set("")
                
        # Clear barcode display
        self.barcode_label.configure(image="", text="Generated barcode will appear here")
        self.current_barcode_path = None
        
        self.update_status("Form cleared", "info")
        
    def reset_its(self):
        """Reset ITS number to next available."""
        next_its = self.get_next_its_number()
        self.its_var.set(str(next_its))
        self.update_status(f"ITS reset to {next_its}", "info")
        
    def update_status(self, message: str, status_type: str = "info"):
        """Update the status label with appropriate color."""
        colors = {
            "success": "#28a745",
            "error": "#dc3545", 
            "info": "#17a2b8",
            "warning": "#ffc107"
        }
        
        self.status_label.configure(
            text=message,
            fg=colors.get(status_type, "#666666")
        )
        
    def open_settings(self):
        """Open the settings dialog."""
        SettingsDialog(self.root, self)
        
    def run(self):
        """Start the application."""
        self.root.mainloop()


class SettingsDialog:
    """Settings dialog for configuring application paths and options."""
    
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create settings dialog widgets."""
        # Title
        title_label = tk.Label(
            self.dialog,
            text="Barcode Manager Settings",
            font=("Segoe UI", 16, "bold")
        )
        title_label.pack(pady=20)
        
        # Main frame
        main_frame = tk.Frame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Excel file path
        excel_frame = tk.Frame(main_frame)
        excel_frame.pack(fill="x", pady=10)
        
        tk.Label(excel_frame, text="Excel File Path:", font=("Segoe UI", 10)).pack(anchor="w")
        
        excel_path_frame = tk.Frame(excel_frame)
        excel_path_frame.pack(fill="x", pady=5)
        
        self.excel_path_var = tk.StringVar(value=str(config.get_excel_path()))
        excel_entry = tk.Entry(excel_path_frame, textvariable=self.excel_path_var, width=50)
        excel_entry.pack(side="left", fill="x", expand=True)
        
        excel_browse_btn = tk.Button(
            excel_path_frame,
            text="Browse",
            command=self.browse_excel_file,
            width=10
        )
        excel_browse_btn.pack(side="right", padx=(10, 0))
        
        # Barcode directory path
        barcode_frame = tk.Frame(main_frame)
        barcode_frame.pack(fill="x", pady=10)
        
        tk.Label(barcode_frame, text="Barcode Directory:", font=("Segoe UI", 10)).pack(anchor="w")
        
        barcode_path_frame = tk.Frame(barcode_frame)
        barcode_path_frame.pack(fill="x", pady=5)
        
        self.barcode_dir_var = tk.StringVar(value=str(config.get_barcode_dir()))
        barcode_entry = tk.Entry(barcode_path_frame, textvariable=self.barcode_dir_var, width=50)
        barcode_entry.pack(side="left", fill="x", expand=True)
        
        barcode_browse_btn = tk.Button(
            barcode_path_frame,
            text="Browse",
            command=self.browse_barcode_dir,
            width=10
        )
        barcode_browse_btn.pack(side="right", padx=(10, 0))
        
        # Default ITS number
        its_frame = tk.Frame(main_frame)
        its_frame.pack(fill="x", pady=10)
        
        tk.Label(its_frame, text="Default ITS Starting Number:", font=("Segoe UI", 10)).pack(anchor="w")
        self.its_var = tk.StringVar(value=str(config.get_default_its()))
        its_entry = tk.Entry(its_frame, textvariable=self.its_var, width=20)
        its_entry.pack(anchor="w", pady=5)
        
        # Options frame
        options_frame = tk.LabelFrame(main_frame, text="Options", font=("Segoe UI", 10, "bold"))
        options_frame.pack(fill="x", pady=10)
        
        self.auto_save_var = tk.BooleanVar(value=config.is_auto_save_enabled())
        auto_save_check = tk.Checkbutton(
            options_frame,
            text="Auto-save after barcode generation",
            variable=self.auto_save_var,
            font=("Segoe UI", 9)
        )
        auto_save_check.pack(anchor="w", pady=2)
        
        self.backup_var = tk.BooleanVar(value=config.is_backup_enabled())
        backup_check = tk.Checkbutton(
            options_frame,
            text="Create Excel backups",
            variable=self.backup_var,
            font=("Segoe UI", 9)
        )
        backup_check.pack(anchor="w", pady=2)
        
        # Buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill="x", pady=20)
        
        save_btn = tk.Button(
            button_frame,
            text="Save",
            command=self.save_settings,
            font=("Segoe UI", 10, "bold"),
            bg="#0078d4",
            fg="white",
            width=10
        )
        save_btn.pack(side="right", padx=(10, 0))
        
        cancel_btn = tk.Button(
            button_frame,
            text="Cancel",
            command=self.dialog.destroy,
            font=("Segoe UI", 10),
            width=10
        )
        cancel_btn.pack(side="right")
        
    def browse_excel_file(self):
        """Browse for Excel file."""
        filename = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if filename:
            self.excel_path_var.set(filename)
            
    def browse_barcode_dir(self):
        """Browse for barcode directory."""
        dirname = filedialog.askdirectory(title="Select Barcode Directory")
        if dirname:
            self.barcode_dir_var.set(dirname)
            
    def save_settings(self):
        """Save settings to configuration."""
        try:
            # Validate ITS number
            its_value = int(self.its_var.get())
            if its_value < 0:
                raise ValueError("ITS number must be positive")
                
            # Update configuration
            config.set("excel_path", self.excel_path_var.get())
            config.set("barcode_dir", self.barcode_dir_var.get())
            config.set("default_its_start", its_value)
            config.set("auto_save", self.auto_save_var.get())
            config.set("backup_excel", self.backup_var.get())
            
            # Update app paths
            self.app.excel_path = Path(self.excel_path_var.get())
            self.app.barcode_dir = Path(self.barcode_dir_var.get())
            self.app.barcode_dir.mkdir(parents=True, exist_ok=True)
            
            messagebox.showinfo("Settings", "Settings saved successfully!")
            self.dialog.destroy()
            
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Please check your input:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings:\n{str(e)}")


def main():
    """Main entry point for the application."""
    try:
        app = BarcodeGeneratorApp()
        app.run()
    except Exception as e:
        messagebox.showerror("Application Error", f"Failed to start application:\n{str(e)}")


if __name__ == "__main__":
    main()

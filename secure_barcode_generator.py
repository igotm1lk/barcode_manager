

import tkinter as tk
from tkinter import messagebox, PhotoImage, ttk, filedialog
from datetime import datetime
from pathlib import Path
import os
import barcode
from barcode.writer import ImageWriter
from openpyxl import load_workbook, Workbook
import re
import json
import hashlib
import secrets
import logging
from typing import Optional, Dict, Any, Tuple
import sys
import platform

# Import enhanced security module
try:
    from enhanced_security import EnhancedSecurity
    ENHANCED_SECURITY_AVAILABLE = True
except ImportError:
    ENHANCED_SECURITY_AVAILABLE = False
    print("Warning: Enhanced security module not available. Using basic security.")


class SecurityManager:
    """Handles security-related operations and validation."""
    
    def __init__(self):
        self.setup_logging()
        # Initialize enhanced security if available
        if ENHANCED_SECURITY_AVAILABLE:
            self.enhanced_security = EnhancedSecurity()
            self.logger.info("Enhanced security module loaded")
        else:
            self.enhanced_security = None
            self.logger.warning("Enhanced security module not available")
        
    def setup_logging(self):
        """Setup secure logging."""
        log_dir = Path.home() / ".barcode_manager" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / "barcode_manager.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def validate_path(self, path: str, allowed_dirs: list = None) -> Tuple[bool, str]:
        """Validate file path for security."""
        # Use enhanced security if available
        if self.enhanced_security:
            return self.enhanced_security.enhanced_validate_path(path, allowed_dirs)
        
        # Fallback to basic validation
        try:
            path_obj = Path(path).resolve()
            
            # Check for path traversal attempts
            if ".." in str(path_obj) or "~" in str(path_obj):
                return False, "Path traversal detected"
                
            # Check if path is within allowed directories
            if allowed_dirs:
                is_allowed = any(
                    str(path_obj).startswith(str(allowed_dir.resolve())) 
                    for allowed_dir in allowed_dirs
                )
                if not is_allowed:
                    return False, "Path not in allowed directories"
                    
            return True, "Valid path"
            
        except Exception as e:
            return False, f"Path validation error: {str(e)}"
            
    def sanitize_input(self, input_str: str, max_length: int = 255) -> str:
        """Sanitize user input to prevent injection attacks."""
        if not isinstance(input_str, str):
            return ""
            
        # Use enhanced security if available
        if self.enhanced_security:
            return self.enhanced_security.enhanced_sanitize_input(input_str, max_length)
        
        # Fallback to basic sanitization
        # Remove null bytes and control characters
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', input_str)
        
        # Limit length
        sanitized = sanitized[:max_length]
        
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '', sanitized)
        
        return sanitized.strip()
        
    def validate_excel_file(self, file_path: Path) -> Tuple[bool, str]:
        """Validate Excel file for security."""
        # Use enhanced security if available
        if self.enhanced_security:
            return self.enhanced_security.enhanced_validate_excel_file(file_path)
        
        # Fallback to basic validation
        try:
            if not file_path.exists():
                return False, "File does not exist"
                
            if file_path.suffix.lower() not in ['.xlsx', '.xls']:
                return False, "Invalid file type"
                
            # Check file size (max 50MB)
            if file_path.stat().st_size > 50 * 1024 * 1024:
                return False, "File too large"
                
            return True, "Valid Excel file"
            
        except Exception as e:
            return False, f"File validation error: {str(e)}"
            
    def generate_secure_filename(self, prefix: str = "barcode") -> str:
        """Generate a secure filename with timestamp and random component."""
        # Use enhanced security if available
        if self.enhanced_security:
            return self.enhanced_security.generate_secure_filename(prefix)
        
        # Fallback to basic generation
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = secrets.token_hex(4)
        return f"{prefix}_{timestamp}_{random_suffix}.png"


class SecureConfig:
    """Secure configuration management with validation."""
    
    def __init__(self, config_file: str = "barcode_config.json"):
        self.config_file = Path(config_file)
        self.security = SecurityManager()
        self.default_config = self._get_default_config()
        self.config = self.load_config()
        
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration with secure paths."""
        # Use user's home directory as base for security
        home_dir = Path.home()
        project_dir = home_dir / "Documents" / "BarcodeManager"
        
        return {
            "excel_path": str(project_dir / "scanner.xlsx"),
            "barcode_dir": str(project_dir / "Barcodes"),
            "backup_dir": str(project_dir / "Backups"),
            "default_its_start": 6433340,
            "window_width": 800,
            "window_height": 900,
            "font_family": "Segoe UI",
            "title_font_size": 18,
            "label_font_size": 11,
            "entry_font_size": 10,
            "button_font_size": 11,
            "auto_save": True,
            "backup_excel": True,
            "max_backups": 5,
            "security": {
                "max_file_size_mb": 50,
                "allowed_extensions": [".xlsx", ".xls", ".png", ".jpg", ".jpeg"],
                "log_level": "INFO"
            }
        }
        
    def load_config(self) -> Dict[str, Any]:
        """Load configuration with security validation."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                # Validate and merge with defaults
                merged_config = self.default_config.copy()
                for key, value in config.items():
                    if key in merged_config:
                        merged_config[key] = value
                        
                return merged_config
                
            except (json.JSONDecodeError, IOError) as e:
                self.security.logger.warning(f"Could not load config: {e}")
                return self.default_config.copy()
        else:
            self.save_config(self.default_config)
            return self.default_config.copy()
            
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """Save configuration with security checks."""
        try:
            config_to_save = config or self.config
            
            # Validate configuration before saving
            if not self._validate_config(config_to_save):
                return False
                
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, indent=2, ensure_ascii=False)
                
            return True
            
        except IOError as e:
            self.security.logger.error(f"Error saving config: {e}")
            return False
            
    def _validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration values."""
        try:
            # Use enhanced security validation if available
            if self.security.enhanced_security:
                return self.security.enhanced_security.enhanced_validate_config(config)
            
            # Fallback to basic validation
            # Validate paths
            excel_path = Path(config.get("excel_path", ""))
            barcode_dir = Path(config.get("barcode_dir", ""))
            
            # Check if paths are secure
            valid_excel, _ = self.security.validate_path(str(excel_path))
            valid_barcode, _ = self.security.validate_path(str(barcode_dir))
            
            return valid_excel and valid_barcode
            
        except Exception:
            return False
            
    def get(self, key: str, default=None):
        """Get configuration value safely."""
        return self.config.get(key, default)
        
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value with validation."""
        if key in self.config:
            self.config[key] = value
            return self.save_config()
        return False


class SecureBarcodeGeneratorApp:
    """Secure version of the Barcode Generator application."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.security = SecurityManager()
        self.config = SecureConfig()
        self.setup_paths()
        self.setup_ui()
        self.setup_variables()
        self.create_widgets()
        
    def setup_paths(self):
        """Setup secure file paths."""
        self.excel_path = Path(self.config.get("excel_path"))
        self.barcode_dir = Path(self.config.get("barcode_dir"))
        self.backup_dir = Path(self.config.get("backup_dir"))
        
        # Create directories securely
        for directory in [self.barcode_dir, self.backup_dir]:
            directory.mkdir(parents=True, exist_ok=True)
            
        # Validate paths
        valid_excel, msg = self.security.validate_path(str(self.excel_path))
        if not valid_excel:
            self.security.logger.error(f"Invalid Excel path: {msg}")
            
        valid_barcode, msg = self.security.validate_path(str(self.barcode_dir))
        if not valid_barcode:
            self.security.logger.error(f"Invalid barcode directory: {msg}")
            
    def setup_ui(self):
        """Setup secure UI."""
        self.root.title("Barcode Manager - Secure Edition")
        
        # Set application icon securely
        try:
            icon_path = Path(__file__).parent / "barcode_scanner.ico"
            if icon_path.exists():
                self.root.iconbitmap(str(icon_path))
        except Exception as e:
            self.security.logger.warning(f"Could not load icon: {e}")
        
        # Get window size from configuration
        width, height = self.config.get("window_width", 800), self.config.get("window_height", 900)
        self.root.geometry(f"{width}x{height}")
        self.root.resizable(True, True)
        
        # Configure fonts from configuration
        fonts = self._get_fonts()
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
        
    def _get_fonts(self) -> Dict[str, Any]:
        """Get font configuration."""
        family = self.config.get("font_family", "Segoe UI")
        return {
            "title": (family, self.config.get("title_font_size", 18), "bold"),
            "label": (family, self.config.get("label_font_size", 11)),
            "entry": (family, self.config.get("entry_font_size", 10)),
            "button": (family, self.config.get("button_font_size", 11), "bold")
        }
        
    def setup_variables(self):
        """Setup form variables with security."""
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
        """Get next available ITS number securely."""
        try:
            if self.excel_path.exists():
                valid, msg = self.security.validate_excel_file(self.excel_path)
                if not valid:
                    self.security.logger.error(f"Excel file validation failed: {msg}")
                    return self.config.get("default_its_start", 6433340)
                    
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
                    return self.config.get("default_its_start", 6433340)
            else:
                return self.config.get("default_its_start", 6433340)
        except Exception as e:
            self.security.logger.error(f"Error reading Excel file: {e}")
            return self.config.get("default_its_start", 6433340)
            
    def create_widgets(self):
        """Create secure UI widgets."""
        # Main container with scrollbar
        self.create_scrollable_frame()
        
        # Title
        title_label = tk.Label(
            self.scrollable_frame, 
            text="Barcode Manager - Secure Edition", 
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
        """Create secure scrollable frame."""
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
        """Handle mousewheel scrolling securely."""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
    def create_form_fields(self):
        """Create secure form input fields."""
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
            
            # Create entry widget with validation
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
            
            # Add secure validation for specific fields
            if field_name == "Date":
                entry.bind("<FocusOut>", self.validate_date)
            elif field_name in ["Sell price", "Original Cost"]:
                entry.bind("<KeyRelease>", lambda e, field=field_name: self.validate_price(field))
            elif field_name in ["ITS", "SKU", "S/N"]:
                entry.bind("<KeyRelease>", lambda e, field=field_name: self.sanitize_field(field))
                
            row += 1
            
        # Configure column weights
        self.scrollable_frame.grid_columnconfigure(1, weight=1)
        
    def sanitize_field(self, field_name: str):
        """Sanitize field input in real-time."""
        current_value = self.form_vars[field_name].get()
        sanitized = self.security.sanitize_input(current_value, max_length=100)
        if sanitized != current_value:
            self.form_vars[field_name].set(sanitized)
            
    def validate_date(self, event):
        """Validate date format securely."""
        date_str = self.date_var.get().strip()
        if date_str:
            try:
                datetime.strptime(date_str, "%m/%d/%y")
                self.update_status("Date format is valid", "success")
            except ValueError:
                self.update_status("Date must be in MM/DD/YY format", "error")
                self.date_var.set(datetime.today().strftime("%m/%d/%y"))
                
    def validate_price(self, field_name: str):
        """Validate price fields securely."""
        value = self.form_vars[field_name].get().strip()
        if value:
            # Remove any non-numeric characters except decimal point
            cleaned = re.sub(r'[^\d.]', '', value)
            if cleaned != value:
                self.form_vars[field_name].set(cleaned)
                
    def create_buttons(self):
        """Create secure action buttons."""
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
        """Create secure barcode display area."""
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
        
        # Bind click event to open image securely
        self.barcode_label.bind("<Button-1>", self.open_barcode_image)
        
    def validate_form(self) -> bool:
        """Validate all form fields securely."""
        errors = []
        
        # Check required fields
        required_fields = ['ITS', 'Date', 'Supplier', 'Item Name']
        for field in required_fields:
            value = self.form_vars[field].get().strip()
            if not value:
                errors.append(f"{field} is required")
            else:
                # Sanitize input
                sanitized = self.security.sanitize_input(value)
                if sanitized != value:
                    errors.append(f"{field} contains invalid characters")
                    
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
        """Check if ITS number already exists in Excel securely."""
        try:
            if self.excel_path.exists():
                valid, msg = self.security.validate_excel_file(self.excel_path)
                if not valid:
                    self.security.logger.error(f"Excel file validation failed: {msg}")
                    return False
                    
                wb = load_workbook(self.excel_path)
                ws = wb.active
                
                its_values = [str(cell.value) for cell in ws['A'][1:] if cell.value]
                return self.its_var.get().strip() in its_values
            return False
        except Exception as e:
            self.security.logger.error(f"Error checking duplicate ITS: {e}")
            return False
            
    def generate_barcode(self):
        """Generate barcode securely."""
        if not self.validate_form():
            return
            
        try:
            # Prepare barcode data with sanitization
            its = self.security.sanitize_input(self.its_var.get().strip())
            supplier = self.security.sanitize_input(self.supplier_var.get().strip())
            date_str = self.date_var.get().strip()
            date_obj = datetime.strptime(date_str, "%m/%d/%y")
            date_compact = date_obj.strftime("%m%d%y")
            
            barcode_value = f"{its}{supplier}{date_compact}"
            
            # Generate secure filename
            image_filename = self.security.generate_secure_filename()
            image_path = self.barcode_dir / image_filename
            
            # Validate barcode directory
            valid, msg = self.security.validate_path(str(self.barcode_dir))
            if not valid:
                raise Exception(f"Invalid barcode directory: {msg}")
                
            # Generate barcode image
            self.update_status("Generating barcode...", "info")
            code128 = barcode.get_barcode_class('code128')
            code = code128(barcode_value, writer=ImageWriter())
            code.save(str(image_path.with_suffix('')))
            
            # Display the barcode image
            self.display_barcode_image(image_path)
            
            # Save to Excel securely
            self.save_to_excel(image_path)
            
            self.update_status(f"Success! Barcode saved: {image_filename}", "success")
            
        except Exception as e:
            self.security.logger.error(f"Barcode generation error: {e}")
            self.update_status(f"Error generating barcode: {str(e)}", "error")
            messagebox.showerror("Barcode Generation Error", f"Failed to generate barcode:\n{str(e)}")
            
    def display_barcode_image(self, image_path: Path):
        """Display the generated barcode image securely."""
        try:
            # Validate image path
            valid, msg = self.security.validate_path(str(image_path))
            if not valid:
                raise Exception(f"Invalid image path: {msg}")
                
            # Load and display the image
            img = PhotoImage(file=str(image_path))
            self.barcode_label.configure(image=img, text="")
            self.barcode_label.image = img  # Keep a reference
            
            # Update the label text to show it's clickable
            self.barcode_label.configure(text="Click to open barcode image")
            
            # Store the current barcode path
            self.current_barcode_path = image_path
            
        except Exception as e:
            self.security.logger.error(f"Error displaying barcode: {e}")
            self.barcode_label.configure(
                text=f"Error loading image: {str(e)}",
                image=""
            )
            
    def save_to_excel(self, image_path: Path):
        """Save form data and barcode link to Excel securely."""
        try:
            # Validate Excel file
            valid, msg = self.security.validate_excel_file(self.excel_path)
            if not valid:
                raise Exception(f"Excel file validation failed: {msg}")
                
            # Prepare data with sanitization
            data = {}
            for key, var in self.form_vars.items():
                sanitized_value = self.security.sanitize_input(var.get().strip())
                data[key.upper()] = sanitized_value
                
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
            self.security.logger.error(f"Error saving to Excel: {e}")
            raise Exception(f"Failed to save to Excel: {str(e)}")
            
    def open_barcode_image(self, event):
        """Open the barcode image with default viewer securely."""
        if self.current_barcode_path and self.current_barcode_path.exists():
            try:
                # Validate path before opening
                valid, msg = self.security.validate_path(str(self.current_barcode_path))
                if not valid:
                    raise Exception(f"Invalid image path: {msg}")
                    
                os.startfile(self.current_barcode_path)
            except Exception as e:
                self.security.logger.error(f"Error opening image: {e}")
                messagebox.showerror("Error", f"Could not open image:\n{str(e)}")
                
    def clear_form(self):
        """Clear all form fields securely."""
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
        
    def open_settings(self):
        """Open the settings dialog securely."""
        SecureSettingsDialog(self.root, self)
        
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
        
    def run(self):
        """Start the application securely."""
        try:
            self.root.mainloop()
        except Exception as e:
            self.security.logger.error(f"Application error: {e}")
            messagebox.showerror("Application Error", f"Application encountered an error:\n{str(e)}")


class SecureSettingsDialog:
    """Secure settings dialog for configuring application paths and options."""
    
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.security = SecurityManager()
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings - Secure Edition")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create secure settings dialog widgets."""
        # Title
        title_label = tk.Label(
            self.dialog,
            text="Barcode Manager Settings - Secure Edition",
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
        
        self.excel_path_var = tk.StringVar(value=str(self.app.excel_path))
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
        
        self.barcode_dir_var = tk.StringVar(value=str(self.app.barcode_dir))
        barcode_entry = tk.Entry(barcode_path_frame, textvariable=self.barcode_dir_var, width=50)
        barcode_entry.pack(side="left", fill="x", expand=True)
        
        barcode_browse_btn = tk.Button(
            barcode_path_frame,
            text="Browse",
            command=self.browse_barcode_dir,
            width=10
        )
        barcode_browse_btn.pack(side="right", padx=(10, 0))
        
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
        """Browse for Excel file securely."""
        filename = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if filename:
            # Validate the selected file
            valid, msg = self.security.validate_excel_file(Path(filename))
            if valid:
                self.excel_path_var.set(filename)
            else:
                messagebox.showerror("Invalid File", f"Selected file is invalid:\n{msg}")
                
    def browse_barcode_dir(self):
        """Browse for barcode directory securely."""
        dirname = filedialog.askdirectory(title="Select Barcode Directory")
        if dirname:
            # Validate the selected directory
            valid, msg = self.security.validate_path(dirname)
            if valid:
                self.barcode_dir_var.set(dirname)
            else:
                messagebox.showerror("Invalid Directory", f"Selected directory is invalid:\n{msg}")
                
    def save_settings(self):
        """Save settings securely."""
        try:
            # Validate paths before saving
            excel_path = Path(self.excel_path_var.get())
            barcode_dir = Path(self.barcode_dir_var.get())
            
            valid_excel, msg_excel = self.security.validate_excel_file(excel_path)
            valid_barcode, msg_barcode = self.security.validate_path(str(barcode_dir))
            
            if not valid_excel:
                raise Exception(f"Invalid Excel file: {msg_excel}")
            if not valid_barcode:
                raise Exception(f"Invalid barcode directory: {msg_barcode}")
                
            # Update configuration
            self.app.config.set("excel_path", str(excel_path))
            self.app.config.set("barcode_dir", str(barcode_dir))
            
            # Update app paths
            self.app.excel_path = excel_path
            self.app.barcode_dir = barcode_dir
            self.app.barcode_dir.mkdir(parents=True, exist_ok=True)
            
            messagebox.showinfo("Settings", "Settings saved successfully!")
            self.dialog.destroy()
            
        except Exception as e:
            self.security.logger.error(f"Error saving settings: {e}")
            messagebox.showerror("Error", f"Failed to save settings:\n{str(e)}")


def main():
    """Main entry point for the secure application."""
    try:
        app = SecureBarcodeGeneratorApp()
        app.run()
    except Exception as e:
        logging.error(f"Failed to start application: {e}")
        messagebox.showerror("Application Error", f"Failed to start application:\n{str(e)}")


if __name__ == "__main__":
    main()

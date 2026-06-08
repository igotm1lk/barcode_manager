"""
Configuration module for Barcode Manager
Handles configuration settings for file paths and application behavior.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration manager for the Barcode Manager application."""
    
    def __init__(self, config_file: str = "barcode_config.json"):
        self.config_file = Path(config_file)
        self.default_config = {
            "excel_path": r"C:\Users\Admin\Documents\Barcode Reader in Python\scanner.xlsx",
            "barcode_dir": r"C:\Users\Admin\Documents\Barcode Reader in Python\Barcodes",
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
            "max_backups": 5
        }
        self.config = self.load_config()
        
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                merged_config = self.default_config.copy()
                merged_config.update(config)
                return merged_config
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load config file: {e}")
                return self.default_config.copy()
        else:
            # Create default config file
            self.save_config(self.default_config)
            return self.default_config.copy()
            
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """Save configuration to file."""
        try:
            config_to_save = config or self.config
            with open(self.config_file, 'w') as f:
                json.dump(config_to_save, f, indent=2)
            return True
        except IOError as e:
            print(f"Error saving config: {e}")
            return False
            
    def get(self, key: str, default=None):
        """Get a configuration value."""
        return self.config.get(key, default)
        
    def set(self, key: str, value: Any) -> bool:
        """Set a configuration value and save."""
        self.config[key] = value
        return self.save_config()
        
    def get_excel_path(self) -> Path:
        """Get the Excel file path."""
        return Path(self.get("excel_path"))
        
    def get_barcode_dir(self) -> Path:
        """Get the barcode directory path."""
        return Path(self.get("barcode_dir"))
        
    def get_default_its(self) -> int:
        """Get the default ITS starting number."""
        return self.get("default_its_start", 6433340)
        
    def get_window_size(self) -> tuple:
        """Get the window size as (width, height)."""
        return (self.get("window_width", 800), self.get("window_height", 900))
        
    def get_fonts(self) -> Dict[str, Any]:
        """Get font configuration."""
        family = self.get("font_family", "Segoe UI")
        return {
            "title": (family, self.get("title_font_size", 18), "bold"),
            "label": (family, self.get("label_font_size", 11)),
            "entry": (family, self.get("entry_font_size", 10)),
            "button": (family, self.get("button_font_size", 11), "bold")
        }
        
    def is_auto_save_enabled(self) -> bool:
        """Check if auto-save is enabled."""
        return self.get("auto_save", True)
        
    def is_backup_enabled(self) -> bool:
        """Check if Excel backup is enabled."""
        return self.get("backup_excel", True)
        
    def get_max_backups(self) -> int:
        """Get maximum number of backups to keep."""
        return self.get("max_backups", 5)
        
    def update_paths(self, excel_path: str, barcode_dir: str) -> bool:
        """Update file paths in configuration."""
        success = True
        success &= self.set("excel_path", excel_path)
        success &= self.set("barcode_dir", barcode_dir)
        return success
        
    def reset_to_defaults(self) -> bool:
        """Reset configuration to default values."""
        self.config = self.default_config.copy()
        return self.save_config()


# Global configuration instance
config = Config()

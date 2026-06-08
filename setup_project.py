"""
Barcode Manager - Project Setup Script
This script helps set up the project structure and configuration.
"""

import os
import sys
from pathlib import Path
import json

def create_project_structure():
    """Create the necessary project structure."""
    project_root = Path(r"C:\Users\Admin\Documents\Barcode Reader in Python")
    
    # Create directories
    directories = [
        project_root / "Barcodes",
        project_root / "Backups"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    return project_root

def create_config_file(project_root):
    """Create the configuration file with correct paths."""
    config = {
        "excel_path": str(project_root / "scanner.xlsx"),
        "barcode_dir": str(project_root / "Barcodes"),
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
    
    config_file = project_root / "barcode_config.json"
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✓ Created configuration file: {config_file}")
    return config_file

def check_excel_file(project_root):
    """Check if Excel file exists and create headers if needed."""
    excel_file = project_root / "scanner.xlsx"
    
    if not excel_file.exists():
        print(f"⚠ Excel file not found: {excel_file}")
        print("  Please ensure scanner.xlsx exists in the project directory")
        return False
    else:
        print(f"✓ Excel file found: {excel_file}")
        return True

def check_icon_file(project_root):
    """Check if icon file exists."""
    icon_file = project_root / "barcode_scanner.ico"
    
    if not icon_file.exists():
        print(f"⚠ Icon file not found: {icon_file}")
        print("  Application will run without custom icon")
        return False
    else:
        print(f"✓ Icon file found: {icon_file}")
        return True

def install_dependencies():
    """Install required Python packages."""
    try:
        import subprocess
        print("Installing required packages...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Dependencies installed successfully")
            return True
        else:
            print(f"✗ Failed to install dependencies: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error installing dependencies: {e}")
        return False

def main():
    """Main setup function."""
    print("Barcode Manager - Project Setup")
    print("=" * 40)
    
    # Create project structure
    project_root = create_project_structure()
    
    # Create configuration file
    create_config_file(project_root)
    
    # Check required files
    excel_exists = check_excel_file(project_root)
    icon_exists = check_icon_file(project_root)
    
    # Install dependencies
    deps_installed = install_dependencies()
    
    print("\n" + "=" * 40)
    print("Setup Summary:")
    print(f"  Project Root: {project_root}")
    print(f"  Excel File: {'✓ Found' if excel_exists else '✗ Missing'}")
    print(f"  Icon File: {'✓ Found' if icon_exists else '✗ Missing'}")
    print(f"  Dependencies: {'✓ Installed' if deps_installed else '✗ Failed'}")
    
    if excel_exists and deps_installed:
        print("\n✓ Setup completed successfully!")
        print("You can now run: python barcode_generator.py")
        print("Or use the batch file: run_barcode_manager.bat")
    else:
        print("\n⚠ Setup completed with warnings.")
        print("Please check the missing components above.")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()

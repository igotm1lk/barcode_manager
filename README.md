# Barcode Manager - Input Page Module

A refined Tkinter application for generating Code128 barcodes and managing product data with Excel integration.

## Features

- **Product Information Form**: Enter product details with auto-incrementing ITS numbers
- **Automatic Barcode Generation**: Creates Code128 barcodes from form data
- **Excel Integration**: Saves data with hyperlinks to generated barcode images
- **Input Validation**: Robust validation for all form fields
- **Configurable Paths**: Customizable Excel and barcode storage locations
- **Modern UI**: Clean, scrollable interface with improved fonts and layout
- **Error Handling**: Comprehensive error handling for file operations

## Requirements

- Python 3.10+
- Windows (for `os.startfile` functionality)
- Required packages (see requirements.txt)

## Installation

### Quick Setup
1. **Run the setup script** (recommended):
   ```bash
   python setup_project.py
   ```
   This will create the project structure and install dependencies.

2. **Or manual setup**:
   - Ensure all files are in `C:\Users\Admin\Documents\Barcode Reader in Python\`
   - Install dependencies: `pip install -r requirements.txt`
   - Run: `python barcode_generator.py` or `run_barcode_manager.bat`

### Project Structure
The application expects the following structure:
```
C:\Users\Admin\Documents\Barcode Reader in Python\
├── barcode_generator.py      # Main application
├── config.py                 # Configuration management
├── setup_project.py          # Setup script
├── run_barcode_manager.bat   # Windows batch launcher
├── requirements.txt          # Python dependencies
├── barcode_config.json       # Configuration file (auto-created)
├── scanner.xlsx             # Excel database
├── barcode_scanner.ico      # Application icon
└── Barcodes/                # Generated barcode images
```

## Usage

### Running the Application

**Option 1: Using the batch file (recommended)**
```bash
run_barcode_manager.bat
```

**Option 2: Direct Python execution**
```bash
python barcode_generator.py
```

### Basic Workflow

1. **Launch the application** - The form opens with auto-populated ITS number and today's date
2. **Fill in product information**:
   - ITS: Auto-incremented (editable)
   - Date: Today's date in MM/DD/YY format
   - Supplier: Required field
   - SKU: Product SKU
   - S/N: Serial number
   - Sold to: Customer information
   - Item Name: Required field
   - Sell price: Numeric validation
   - Original Cost: Numeric validation

3. **Generate barcode**:
   - Click "Generate Barcode" button
   - Barcode image appears below the form
   - Data is saved to Excel with hyperlink

4. **View barcode**:
   - Click on the generated barcode image to open it
   - Or use the hyperlink in Excel

### Form Controls

- **Generate Barcode**: Creates barcode and saves to Excel
- **Clear Form**: Resets all fields (keeps ITS and Date)
- **Reset ITS**: Resets ITS to next available number
- **Settings**: Configure file paths and options

## Configuration

The application uses `barcode_config.json` for configuration:

```json
{
  "excel_path": "C:\\Users\\Admin\\Documents\\Barcode Reader in Python\\scanner.xlsx",
  "barcode_dir": "C:\\Users\\Admin\\Documents\\Barcode Reader in Python\\Barcodes",
  "default_its_start": 6433340,
  "window_width": 800,
  "window_height": 900,
  "font_family": "Segoe UI",
  "title_font_size": 18,
  "label_font_size": 11,
  "entry_font_size": 10,
  "button_font_size": 11,
  "auto_save": true,
  "backup_excel": true,
  "max_backups": 5
}
```

## File Structure

```
C:\Users\Admin\Documents\Barcode Reader in Python\
├── barcode_generator.py      # Main application
├── config.py                 # Configuration management
├── barcode_config.json       # Configuration file (auto-created)
├── requirements.txt          # Python dependencies
├── TEST_PLAN.md             # Comprehensive test plan
├── README.md                # This file
├── barcode_scanner.ico      # Application icon
├── scanner.xlsx             # Excel database
└── Barcodes/                # Generated barcode images
    └── [generated images]
```

## Barcode Generation

- **Format**: Code128 barcode
- **Value**: `{ITS}{Supplier}{Date}` (e.g., "6433340TestSupplier122523")
- **File naming**: `{barcode_value}_{timestamp}.png`
- **Storage**: Configurable directory (default: `Barcodes/`)

## Excel Integration

- **File format**: .xlsx (Excel 2007+)
- **Headers**: Auto-detected or created
- **Hyperlinks**: Clickable links to barcode images
- **Duplicate prevention**: Blocks duplicate ITS numbers

## Validation Rules

### Required Fields
- ITS (numeric)
- Date (MM/DD/YY format)
- Supplier
- Item Name

### Format Validation
- **Date**: Must be MM/DD/YY format
- **ITS**: Must be numeric
- **Prices**: Auto-cleans to numeric format
- **Duplicate ITS**: Prevented with error message

## Error Handling

The application handles various error scenarios:

- **File access issues**: Clear error messages for permission problems
- **Invalid input**: Real-time validation with helpful messages
- **Network issues**: Works offline (no network dependencies)
- **Excel corruption**: Graceful handling of corrupted files
- **Disk space**: Appropriate warnings for storage issues

## Testing

Run the comprehensive test suite as outlined in `TEST_PLAN.md`:

1. **Application Launch**: Verify startup and form display
2. **Form Validation**: Test all input validation rules
3. **Barcode Generation**: Verify barcode creation and display
4. **Excel Integration**: Test data saving and hyperlinks
5. **Error Handling**: Test various error scenarios
6. **UI Functionality**: Test all buttons and interactions

## Troubleshooting

### Common Issues

1. **"Excel file not found"**
   - Check file path in Settings
   - Ensure file exists and is accessible
   - Verify file permissions

2. **"Barcode generation failed"**
   - Check barcode directory permissions
   - Ensure sufficient disk space
   - Verify barcode value format

3. **"Duplicate ITS error"**
   - Check Excel file for existing ITS numbers
   - Use "Reset ITS" button for next available number

4. **"Date format error"**
   - Use MM/DD/YY format (e.g., 12/25/23)
   - Date field auto-corrects to today if invalid

### Performance Tips

- Keep Excel file size reasonable (< 10,000 rows)
- Regularly clean up old barcode images
- Use SSD storage for better performance
- Close Excel file when using the application

## Development

### Code Structure

- **BarcodeGeneratorApp**: Main application class
- **SettingsDialog**: Configuration dialog
- **Config**: Configuration management
- **Form validation**: Real-time input validation
- **Error handling**: Comprehensive exception handling

### Adding Features

1. **New form fields**: Add to `form_vars` dictionary
2. **Custom validation**: Extend validation methods
3. **UI improvements**: Modify widget creation methods
4. **Excel integration**: Extend `save_to_excel` method

## License

This project is for internal use. Please ensure compliance with your organization's policies.

## Support

For issues or questions:
1. Check the test plan for common scenarios
2. Verify configuration settings
3. Check file permissions and paths
4. Review error messages for specific guidance

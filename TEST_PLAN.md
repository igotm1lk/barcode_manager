# Barcode Manager - Test Plan

## Overview
This test plan covers all functionality of the Barcode Manager Input Page Module to ensure proper operation of form validation, barcode generation, Excel integration, and user interface components.

## Prerequisites
- Python 3.10+ installed
- Required packages: tkinter, barcode, openpyxl, PIL
- Test Excel file: `B:/Key Doc's/Inventory/ITS/Barcode Manager/scanner.xlsx`
- Test barcode directory: `B:/Key Doc's/Inventory/ITS/Barcode Manager/Barcode Reader in Python/Barcodes`

## Test Environment Setup
1. Ensure the Excel file exists and is accessible
2. Verify the barcode directory exists and is writable
3. Have a backup of the Excel file before testing
4. Run the application: `python barcode_generator.py`

## Test Cases

### 1. Application Launch
**Objective**: Verify the application starts correctly
**Steps**:
1. Run `python barcode_generator.py`
2. Verify the window opens with title "Barcode Input"
3. Check that the form displays all required fields
4. Verify ITS field is auto-populated with next available number
5. Verify Date field shows today's date in MM/DD/YY format

**Expected Results**:
- Window opens successfully
- All form fields are visible and properly labeled
- ITS number is auto-incremented from Excel data
- Date field shows current date

### 2. Form Field Validation
**Objective**: Test input validation for all form fields

#### 2.1 Required Field Validation
**Steps**:
1. Leave ITS field empty, fill other required fields
2. Click "Generate Barcode"
3. Repeat for Date, Supplier, and Item Name fields

**Expected Results**:
- Error message appears for each empty required field
- Barcode generation is blocked

#### 2.2 Date Format Validation
**Steps**:
1. Enter invalid date format (e.g., "13/45/23", "2023-12-01")
2. Click "Generate Barcode"
3. Enter valid date format (e.g., "12/25/23")
4. Click "Generate Barcode"

**Expected Results**:
- Invalid dates show error message
- Valid dates are accepted
- Date auto-corrects to today's date if invalid

#### 2.3 ITS Number Validation
**Steps**:
1. Enter non-numeric ITS (e.g., "ABC123")
2. Click "Generate Barcode"
3. Enter numeric ITS
4. Click "Generate Barcode"

**Expected Results**:
- Non-numeric ITS shows error
- Numeric ITS is accepted

#### 2.4 Price Field Validation
**Steps**:
1. Enter price with special characters (e.g., "$123.45", "123,45")
2. Verify field auto-cleans to numeric format

**Expected Results**:
- Special characters are removed automatically
- Only numbers and decimal point remain

### 3. Duplicate ITS Prevention
**Objective**: Verify duplicate ITS numbers are blocked
**Steps**:
1. Note an existing ITS number from Excel
2. Enter that same ITS number in the form
3. Fill other required fields
4. Click "Generate Barcode"

**Expected Results**:
- Error message: "ITS [number] already exists in Excel"
- Barcode generation is blocked

### 4. Barcode Generation
**Objective**: Test barcode generation and display
**Steps**:
1. Fill all required fields with valid data
2. Click "Generate Barcode"
3. Verify barcode image appears below the form
4. Click on the barcode image

**Expected Results**:
- Barcode image is generated and displayed
- Image opens in default viewer when clicked
- Status shows success message

### 5. Excel Integration
**Objective**: Verify data is saved to Excel with hyperlink
**Steps**:
1. Generate a barcode with test data
2. Open the Excel file
3. Verify new row was added with all form data
4. Check that BARCODE column contains hyperlink
5. Click the hyperlink in Excel

**Expected Results**:
- New row added to Excel with all form data
- Hyperlink formula is present in BARCODE column
- Hyperlink opens the generated barcode image

### 6. File Path Handling
**Objective**: Test file operations and error handling
**Steps**:
1. Test with Excel file in different location
2. Test with read-only Excel file
3. Test with full barcode directory
4. Test with invalid file paths

**Expected Results**:
- Appropriate error messages for file access issues
- Graceful handling of permission errors
- Clear status messages for all operations

### 7. UI Functionality
**Objective**: Test user interface components

#### 7.1 Form Clearing
**Steps**:
1. Fill form with test data
2. Click "Clear Form" button
3. Verify all fields are cleared except ITS and Date

**Expected Results**:
- All fields cleared except ITS (reset to next number) and Date (reset to today)
- Barcode display is cleared

#### 7.2 ITS Reset
**Steps**:
1. Change ITS number to a different value
2. Click "Reset ITS" button
3. Verify ITS resets to next available number

**Expected Results**:
- ITS number resets to next available number from Excel
- Status message confirms reset

#### 7.3 Scrolling
**Steps**:
1. Resize window to be smaller than form
2. Verify scrollbar appears and functions
3. Test mousewheel scrolling

**Expected Results**:
- Scrollbar appears when needed
- Mousewheel scrolling works
- All form elements remain accessible

### 8. Error Handling
**Objective**: Test application robustness

#### 8.1 Network Issues
**Steps**:
1. Disconnect from network
2. Try to generate barcode
3. Verify application continues to work

**Expected Results**:
- Application works offline (no network dependencies)
- No crashes or errors

#### 8.2 File Permission Issues
**Steps**:
1. Make Excel file read-only
2. Try to generate barcode
3. Verify appropriate error message

**Expected Results**:
- Clear error message about file permissions
- Application doesn't crash

#### 8.3 Disk Space Issues
**Steps**:
1. Fill disk to near capacity
2. Try to generate barcode
3. Verify error handling

**Expected Results**:
- Appropriate error message for disk space
- Graceful failure

### 9. Performance Testing
**Objective**: Test application performance
**Steps**:
1. Generate multiple barcodes in succession
2. Test with large Excel files (1000+ rows)
3. Monitor memory usage

**Expected Results**:
- No memory leaks
- Reasonable performance with large datasets
- Application remains responsive

### 10. Cross-Platform Compatibility
**Objective**: Test on different Windows versions
**Steps**:
1. Test on Windows 10
2. Test on Windows 11
3. Test with different screen resolutions

**Expected Results**:
- Application works on all supported Windows versions
- UI scales appropriately
- All functionality works correctly

## Test Data
Use the following test data for consistent testing:

```
ITS: 6433340 (or next available)
Date: 12/25/23
Supplier: TestSupplier
SKU: TEST-SKU-001
S/N: SN123456789
Sold to: TestCustomer
Item Name: Test Product
Sell price: 99.99
Original Cost: 75.00
```

## Success Criteria
- All test cases pass without errors
- No data corruption in Excel file
- Generated barcodes are valid and scannable
- User interface is responsive and intuitive
- Error messages are clear and helpful
- Application handles edge cases gracefully

## Regression Testing
After any code changes, run the following critical tests:
1. Basic barcode generation
2. Duplicate ITS prevention
3. Excel integration
4. Form validation
5. Error handling

## Reporting
Document any failures with:
- Test case number
- Steps to reproduce
- Expected vs actual results
- Screenshots if applicable
- System information

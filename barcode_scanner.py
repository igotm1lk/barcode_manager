import tkinter as tk
from tkinter import messagebox, PhotoImage
from datetime import datetime
from pathlib import Path
import os
import barcode
from barcode.writer import ImageWriter
from openpyxl import load_workbook, Workbook
import requests

EXCEL_PATH = Path(r"scanner.xlsx")
BARCODE_DIR = Path(r"Barcodes")
BARCODE_DIR.mkdir(parents=True, exist_ok=True)

FONT_LABEL = ("Helvetica", 11)
FONT_TITLE = ("Helvetica", 16, "bold")


class BarcodeScannerApp:
    def __init__(self, parent, go_back_callback):
        self.root = parent
        self.go_back_callback = go_back_callback
        self.clear_widgets()

        self.root.title("Barcode Scanner")
        self.root.geometry("600x600")

        tk.Button(self.root, text="← Back", command=self.go_back_callback).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        tk.Label(self.root, text="Scan Barcode", font=FONT_TITLE).grid(row=1, column=0, columnspan=2, pady=10)

        self.entry = tk.Entry(self.root, font=("Helvetica", 16), width=40)
        self.entry.grid(row=2, column=0, padx=20, pady=5)
        self.entry.focus()
        self.entry.bind("<Return>", self.on_enter)

        self.result_label = tk.Label(self.root, text="", font=("Helvetica", 12))
        self.result_label.grid(row=3, column=0, columnspan=2, pady=5)

        self.text_output = tk.Text(self.root, height=15, width=70, font=("Helvetica", 10))
        self.text_output.grid(row=4, column=0, columnspan=2, padx=20, pady=10)

    def clear_widgets(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def on_enter(self, event):
        code = self.entry.get().strip()[:7]
        self.entry.delete(0, tk.END)
        self.text_output.delete("1.0", tk.END)

        try:
            wb = load_workbook(EXCEL_PATH)
            ws = wb.active
            headers = [cell.value for cell in ws[1]]
            col_index = headers.index("ITS")
            data = [row for row in ws.iter_rows(min_row=2, values_only=True)]
            match = next((row for row in data if str(row[col_index]) == code), None)
        except Exception as e:
            self.text_output.insert(tk.END, f"Error reading Excel:\n{e}")
            return

        if match:
            info = dict(zip(headers, match))
            text = "\n".join([f"{k}: {v}" for k, v in info.items()])
            self.result_label.config(text=f"Found in Excel: {code}")
            self.text_output.insert(tk.END, text)
        else:
            self.result_label.config(text="Not found in Excel. Searching online...")
            self.text_output.insert(tk.END, "Searching online database...\n")
            try:
                response = requests.get("https://api.upcitemdb.com/prod/trial/lookup", params={"upc": code})
                data = response.json()
                if data.get("code") == "OK" and data.get("total", 0) > 0:
                    item = data["items"][0]
                    product_info = {
                        "Title": item.get("title", "N/A"),
                        "Brand": item.get("brand", "N/A"),
                        "Category": item.get("category", "N/A"),
                        "Description": item.get("description", "N/A"),
                        "UPC": item.get("upc", "N/A"),
                    }
                    self.result_label.config(text="Found Online")
                    self.text_output.insert(tk.END, "\n".join([f"{k}: {v}" for k, v in product_info.items()]))
                else:
                    self.result_label.config(text="Not Found")
                    self.text_output.insert(tk.END, "Barcode not found in Excel or online database.")
            except Exception as e:
                self.result_label.config(text="Error")
                self.text_output.insert(tk.END, f"Online lookup failed:\n{e}")


class InputPage:
    def __init__(self, parent, go_back_callback):
        self.root = parent
        self.go_back_callback = go_back_callback
        self.clear_widgets()

        self.root.title("Input Page")
        self.root.geometry("600x700")

        self.canvas = tk.Canvas(self.root)
        self.scrollbar = tk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        tk.Button(self.scrollable_frame, text="← Back", command=self.go_back_callback).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        tk.Label(self.scrollable_frame, text="Enter Product Info", font=FONT_TITLE).grid(row=1, column=0, columnspan=2, pady=10)

        try:
            wb = load_workbook(EXCEL_PATH)
            ws = wb.active
            its_column = [cell.value for cell in ws['A'][1:]]
            last = max([int(val) for val in its_column if str(val).isdigit()], default=6433340)
            itsvalue = last + 1
        except Exception:
            itsvalue = 6433340

        self.its = tk.StringVar(value=str(itsvalue))
        self.date = tk.StringVar(value=datetime.today().strftime("%m/%d/%y"))

        fields = ['ITS', 'Date', 'Supplier', 'SKU', 'S/N', 'Sold to', 'Item Name', 'Sell price', 'Original Cost']
        variables = [self.its, self.date] + [tk.StringVar() for _ in range(len(fields)-2)]
        self.entries = dict(zip(fields, variables))

        for i, field in enumerate(fields):
            tk.Label(self.scrollable_frame, text=field, font=FONT_LABEL).grid(row=i+2, column=0, sticky="w", padx=10)
            tk.Entry(self.scrollable_frame, textvariable=self.entries[field]).grid(row=i+2, column=1, padx=10, pady=5)

        self.barcode_label = tk.Label(self.scrollable_frame)
        self.barcode_label.grid(row=len(fields)+3, column=0, columnspan=2, pady=10)
        self.barcode_label.bind("<Button-1>", self.open_image)

        tk.Button(self.scrollable_frame, text="Generate Barcode", command=self.generate_barcode).grid(row=len(fields)+4, column=0, columnspan=2, pady=20)
        self.barcode_img_path = None

    def clear_widgets(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def generate_barcode(self):
        try:
            its = self.entries['ITS'].get().strip()
            date_str = self.entries['Date'].get().strip()
            date_obj = datetime.strptime(date_str, "%m/%d/%y")
            date_compact = date_obj.strftime("%m%d%y")
        except ValueError:
            messagebox.showerror("Date Error", "Date must be in MM/DD/YY format.")
            return

        barcode_value = f"{its}{self.entries['Supplier'].get().strip()}{date_compact}"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_path = BARCODE_DIR / f"{barcode_value}_{timestamp}.png"

        try:
            code128 = barcode.get_barcode_class('code128')
            code = code128(barcode_value, writer=ImageWriter())
            code.save(str(image_path.with_suffix('')))
        except Exception as e:
            messagebox.showerror("Barcode Error", f"Failed to generate barcode:\n{e}")
            return

        self.barcode_img_path = image_path
        try:
            img = PhotoImage(file=str(image_path))
            self.barcode_label.configure(image=img)
            self.barcode_label.image = img
        except Exception:
            self.barcode_label.configure(text="[Barcode Image Not Found]", font=("Arial", 10))

        # Gather form data
        data = {key.upper(): var.get().strip() for key, var in self.entries.items()}
        hyperlink_formula = f'=HYPERLINK("{image_path}", "View Barcode")'

        try:
            if not EXCEL_PATH.exists():
                wb = Workbook()
                ws = wb.active
                headers = list(data.keys()) + ['BARCODE']
                ws.append(headers)
            else:
                wb = load_workbook(EXCEL_PATH)
                ws = wb.active
                headers = [cell.value for cell in ws[1]]
                if 'BARCODE' not in headers:
                    ws.cell(row=1, column=len(headers)+1, value='BARCODE')
                    headers.append('BARCODE')

            # Check duplicate
            its_column = [cell.value for cell in ws['A'][1:]]
            if data['ITS'] in map(str, its_column):
                messagebox.showerror("Duplicate Entry", f"ITS {data['ITS']} already exists.")
                return

            row_data = [data.get(h, "") for h in headers[:-1]]  # all fields except barcode
            row_data.append(hyperlink_formula)
            ws.append(row_data)

            wb.save(EXCEL_PATH)
            messagebox.showinfo("Success", f"Saved successfully:\n{image_path}")
        except Exception as e:
            messagebox.showerror("Excel Error", f"Failed to save to Excel:\n{e}")

    def open_image(self, event):
        if self.barcode_img_path and self.barcode_img_path.exists():
            try:
                os.startfile(self.barcode_img_path)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image:\n{e}")


class MainMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("Main Menu")
        self.root.geometry("600x600")
        self.show_main_menu()

    def show_main_menu(self):
        self.clear_widgets()
        tk.Label(self.root, text="Welcome to Barcode Manager", font=FONT_TITLE).pack(pady=30)
        tk.Button(self.root, text="Launch Scanner", font=FONT_LABEL, command=self.launch_scanner).pack(pady=20)
        tk.Button(self.root, text="Open Input Page", font=FONT_LABEL, command=self.launch_input_page).pack(pady=10)

    def launch_scanner(self):
        BarcodeScannerApp(self.root, self.show_main_menu)

    def launch_input_page(self):
        InputPage(self.root, self.show_main_menu)

    def clear_widgets(self):
        for widget in self.root.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MainMenu(root)
    root.iconbitmap("barcode_scanner.ico")
    root.mainloop()

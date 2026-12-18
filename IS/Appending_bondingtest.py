import os
import pandas as pd
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def extract_bonding_indexes(file_path):
    """
    Parses raw data, isolates the resonance window, extracts complex parameters,
    and asks for manual input of low-frequency dielectric parameters.
    """
    print(f"\n========================================================")
    print(f"PROCESSING SAMPLE: {os.path.basename(file_path)}")
    print(f"========================================================")
    
    try:
        # 1. Load and parse the experimental data file
        df = pd.read_csv(file_path, sep='\s+', header=None, 
                         names=['temp', 'freq', 'G', 'B'], dtype=str)
        
        def clean_num(series):
            return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

        df['freq'] = clean_num(df['freq'])
        df['G'] = clean_num(df['G'])
        df['B'] = clean_num(df['B'])
        df = df.dropna(subset=['freq', 'G', 'B'])

    except Exception as e:
        print(f"[-] Error parsing data file: {e}")
        return None

    # 2. Apply your defined window filter (e.g., 1,000 Hz to 400,000 Hz)
    f_min_limit, f_max_limit = 1000, 400000
    mask = (df['freq'] >= f_min_limit) & (df['freq'] <= f_max_limit)
    res_area = df[mask].copy()
    
    if res_area.empty:
        print(f"[-] Error: No data found inside your specific frequency window limits.")
        return None

    # 3. Parameter Extraction Calculations
    # A. True Resonance (fr) -> Absolute maximum of Conductance curve
    idx_fr = res_area['G'].idxmax()
    fr = res_area.loc[idx_fr, 'freq']
    G_max = res_area.loc[idx_fr, 'G']

    # B. True Antiresonance (fa) -> Absolute minimum of Admittance |Y| after fr
    res_area['Y_mag'] = np.abs(res_area['G'] + 1j * res_area['B'])
    fa_window = res_area[res_area['freq'] >= fr]
    
    if fa_window.empty:
        idx_fa = res_area['Y_mag'].idxmin()
    else:
        idx_fa = fa_window['Y_mag'].idxmin()
    fa = res_area.loc[idx_fa, 'freq']

    # C. Susceptance Peaks Extraction (B_max, f_Bmax, f_Bmin)
    idx_Bmax = res_area['B'].idxmax()
    B_max = res_area.loc[idx_Bmax, 'B']
    f_Bmax = res_area.loc[idx_Bmax, 'freq']
    
    # f_Bmin corresponds to the sharp negative minimum valley of the resonance loop
    idx_Bmin = res_area['B'].idxmin()
    f_Bmin = res_area.loc[idx_Bmin, 'freq']

    # 4. User Interaction Phase: Collect Dielectric properties at 1 kHz
    print(f"[✔] Extracted fr: {fr/1000:.2f} kHz | fa: {fa/1000:.2f} kHz")
    print(f"[✔] Extracted B_max: {B_max*1000:.2f} mS at {f_Bmax/1000:.2f} kHz")
    print(f"--------------------------------------------------------")
    
    sample_identity = input(f"Enter display layout name for this sample: ")
    if not sample_identity.strip():
        sample_identity = os.path.splitext(os.path.basename(file_path))[0]
        
    try:
        cp_1kHz = float(input("Enter measured Capacitance (Cp) at 1 kHz (in nF): "))
        d_1kHz = float(input("Enter Loss Factor (tan δ) at 1 kHz (in %): "))
    except ValueError:
        print("[-] Invalid input formatting. Using 0.0 placeholder values.")
        cp_1kHz, d_1kHz = 0.0, 0.0

    # Calculating the width of the conductance peak at halft of its maximum height
    Q_m = (1/(2*np.pi*fr*(1/G_max)*cp_1kHz*1e-9))*(fa**2/(fa**2 - fr**2))  # for at resonance, using Cp in Farads

    # Format values directly for presentation (convert frequencies to kHz, raw conductivity to mS)
    return {
        "Sample": sample_identity,
        "fr": fr / 1000.0,
        "fa": fa / 1000.0,
        "G_max": G_max * 1000.0,  # Scaled to milliSiemens for Excel clarity
        "B_max": B_max * 1000.0,  # Scaled to milliSiemens
        "f_Bmax": f_Bmax / 1000.0,
        "f_Bmin": f_Bmin / 1000.0,
        "Cp_1kHz": cp_1kHz,
        "d_1kHz": d_1kHz,
        "Qm": Q_m
    }

def update_excel_workbook(data_dict, output_filename="GBY_bonding.xlsx"):
    """
    Creates or safely appends rows to a beautifully styled, color-coded tracking spreadsheet.
    """
    if not os.path.exists(output_filename):
        # Create sheet from scratch with professional branding elements
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Piezoelectric Data"
        ws.views.sheetView[0].showGridLines = True
        
        # Add Title banner row
        ws.merge_cells("A1:I1")
        ws["A1"] = "Piezoelectric Material Parameter Analysis Registry"
        ws["A1"].font = Font(name="Calibri", size=16, bold=True, color="1F497D")
        
        # Write Column headers exactly matching your parameters
        headers = ["Sample", "fr(kHz)", "fa(kHz)", "G(max)(mS)", "B(max)(mS)", "f_Bmax(kHz)", "f_Bmin(kHz)", "Cp_1kHz(nF)", "d_1kHz(%)", "Qm"]
        ws.append([]) # spacer
        ws.append(headers)
        
        # Style Headers
        header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
        font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        ws.row_dimensions[3].height = 24
        
        for col_idx in range(1, 11):
            cell = ws.cell(row=3, column=col_idx)
            cell.fill = header_fill
            cell.font = font_header
            cell.alignment = Alignment(horizontal="center", vertical="center")
    else:
        wb = openpyxl.load_workbook(output_filename)
        ws = wb.active

    # Format fonts and lines for appending rows
    font_data = Font(name="Calibri", size=11)
    thin_line = Side(border_style="thin", color="D9D9D9")
    border_cell = Border(left=thin_line, right=thin_line, top=thin_line, bottom=thin_line)
    
    new_row = [
        data_dict["Sample"], data_dict["fr"], data_dict["fa"], data_dict["G_max"],
        data_dict["B_max"], data_dict["f_Bmax"], data_dict["f_Bmin"], data_dict["Cp_1kHz"], data_dict["d_1kHz"], data_dict["Qm"]
    ]
    
    ws.append(new_row)
    current_row = ws.max_row
    ws.row_dimensions[current_row].height = 20
    
    # Handle alternating row colors for presentation tracking
    zebra_fill = PatternFill(start_color="F2F5F8", end_color="F2F5F8", fill_type="solid")
    apply_zebra = (current_row % 2 == 0)

    for col_idx, value in enumerate(new_row, 1):
        cell = ws.cell(row=current_row, column=col_idx)
        cell.font = font_data
        cell.border = border_cell
        if apply_zebra:
            cell.fill = zebra_fill
            
        # Contextual alignment and engineering formats
        if col_idx == 1:
            cell.alignment = Alignment(horizontal="left", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="right", vertical="center")
            if col_idx in [2, 3, 4, 5, 6, 7, 8]:
                cell.number_format = "#,##0.00"
            elif col_idx == 9:
                cell.number_format = "0.00"

    # Adjust layout boundaries dynamically
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col if cell.row > 1)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 13)

    wb.save(output_filename)
    print(f"[+] Successfully logged data into '{output_filename}' at row {current_row}.\n")

# Execution sequence configuration
path_to_data = r'IS/PIC255_S7_GB_freepelletRT.txt'  # Update this path to your specific data file
                
extracted_metrics = extract_bonding_indexes(path_to_data)

if extracted_metrics:
    update_excel_workbook(extracted_metrics, output_filename="GBY_bonding.xlsx")
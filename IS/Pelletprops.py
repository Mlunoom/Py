import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# --- 1. RESONANCE ANALYSIS FUNCTION ---
def analyze_resonance(file_path):
    try:
        df_Z = pd.read_csv(file_path, sep=r'\s+', header=None, 
                         names=['temp', 'freq_z', 'mag', 'phase'], dtype=str)
        
        def clean_num(series):
            return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

        df_Z['freq_z'] = clean_num(df_Z['freq_z'])
        df_Z['mag'] = clean_num(df_Z['mag'])
        df_Z = df_Z.dropna(subset=['freq_z', 'mag'])

        # Identify resonance (fs) and anti-resonance (fp) in the radial range
        mask = (df_Z['freq_z'] >= 200000) & (df_Z['freq_z'] <= 300000)
        res_area = df_Z[mask]
        
        if res_area.empty:
            print(f"Warning: No data in 200-300kHz range. Using global min/max.")
            idx_fs = df_Z['mag'].idxmin()
            idx_fp = df_Z['mag'].idxmax()
        else:
            idx_fs = res_area['mag'].idxmin()
            idx_fp = res_area['mag'].idxmax()
        
        fs = df_Z.loc[idx_fs, 'freq_z']
        fp = df_Z.loc[idx_fp, 'freq_z']
        Zmin = df_Z.loc[idx_fs, 'mag']

        return df_Z, fs, fp, idx_fs, idx_fp, Zmin

    except Exception as e:
        print(f"Error in Resonance Load: {e}")
        return None

# --- 2. PERMITTIVITY ANALYSIS FUNCTION ---
def analyze_permittivity(file_path, radius_mm, thick_mm):
    try:
        # 1. Load data - using sep=r'\s+' to catch ALL whitespace (tabs/multiple spaces)
        # We use skiprows=1 to skip the "Temp Freq. (Hz) Cp D" header line
        df_e = pd.read_csv(file_path, sep=r'\s+', engine='python', skiprows=1,
                         names=['temp', 'freq_e', 'cp', 'd'], dtype=str)
        
        def clean_num(series):
            if series is None: return None
            # Remove dots (thousands separator), replace comma with dot (decimal)
            return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

        df_e['freq_e'] = clean_num(df_e['freq_e'])
        df_e['cp'] = clean_num(df_e['cp'])
        df_e['d'] = clean_num(df_e['d'])
        
        # Drop rows that are fully empty or couldn't be converted
        df = df_e.dropna(subset=['freq_e', 'cp'])

        # Check if we actually have data now
        if df.empty:
            print(f"❌ Error: Data was found in '{file_path}', but no numbers could be parsed.")
            print("Check if your file uses something other than spaces/tabs (like semicolons).")
            return None, None, None, None

        # 2. Physical Constants
        e0 = 8.854187e-12
        area = np.pi * (radius_mm / 1000)**2
        thickness = thick_mm / 1000

        # 3. Calculations
        df_e['permittivity'] = (df_e['cp'] * thickness) / (e0 * area)

        # 4. Get value at 1000 Hz
        idx_1000 = (df_e['freq_e'] - 1000).abs().idxmin()
        eps_1000 = df_e.loc[idx_1000, 'permittivity']
        cp_1000 = df_e.loc[idx_1000, 'cp']
        d_1000 = df_e.loc[idx_1000, 'd']

        print(f"✅ Successfully processed {len(df_e)} rows from Permittivity file.")
        return df_e, eps_1000, cp_1000, d_1000, area, thickness

    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return None, None, None, None, None, None

# --- 3. EXPORT FUNCTION ---
def export_to_csv(data_dict, filename="piezo_summary.csv"):
    df_new = pd.DataFrame([data_dict])
    file_exists = os.path.isfile(filename)
    df_new.to_csv(filename, mode='a', index=False, header=not file_exists)
    print(f"\n--- Results appended to {filename} ---")

# --- 4. MAIN EXECUTION ---
if __name__ == "__main__":
    # A. Setup Paths (Change these to your actual file names)
    res_file = r'IS/10P4-pellets/10p4-5_poledRTK.txt'     # File with Mag/Phase
    cp_file = r'IS/10P4-pellets/10p4-5_CptandvsfRTK.txt'    # File with Cp/D
    
    # B. Input Dimensions
    print("--- Piezo Geometry & Material ---")
    r_mm = float(input("Enter Radius (mm): "))
    t_mm = float(input("Enter Thickness (mm): "))
    rho = float(input("Enter Density (kg/m³): "))
    
    # C. Run Calculations
    res_data, fs, fp, i_fs, i_fp, Zmin = analyze_resonance(res_file)
    cp_data, eps_r_1000, cp_1000, d_1000, area_m2, thick_m = analyze_permittivity(cp_file, r_mm, t_mm)

    # Thickness inputs for kt
    print("\n--- Thickness Mode (from Impedance Analyzer) ---")
    fs_t = float(input("Enter fs thickness (kHz): ")) * 1000
    fp_t = float(input("Enter fp thickness (kHz): ")) * 1000
    Zmin_t = float(input("Enter Zmin thickness (Ohms): "))

    # D. Derived Piezo Constants
    sigma = 0.3
    eta = 2.048
    e33 = eps_r_1000 * 8.854e-12
    C0= cp_1000

    # Radial s11E and kp
    s11E = (eta**2) / ((2 * np.pi * (r_mm/1000) * fs)**2 * rho * (1 - sigma**2))
    df_norm = (fp - fs) / fs
    kp = np.sqrt(2.51 * df_norm + df_norm**2)
    d31 = kp * np.sqrt((1-sigma)/2) * np.sqrt(e33 * s11E)
    Qm_r= (1/ (2*np.pi*fs*Zmin*C0))*(fp**2/(fp**2 - fs**2)) 

    # Thickness kt and C33D
    term_tan = np.tan((np.pi / 2) * ((fp_t - fs_t) / fp_t))
    kt = np.sqrt((np.pi/2) * (fs_t/fp_t) * term_tan)
    Qm_t = (1/ (2*np.pi*fs_t*Zmin_t*C0))*(fp_t**2/(fp_t**2 - fs_t**2))
    vt = 2 * thick_m * fp_t
    c33D = rho * (vt**2)
    Y = c33D / (1 - kt**2)

    # E. Display and Save
    sample_name = input("\nEnter Sample Name: ")
    pb_excess = input("\nEnter the Pb-excess of the ceramic: ")
    
    final_results = {
        'sample name': sample_name,
        'Pb-excess': pb_excess,
        'thickness': thick_m,
        'area': area_m2,
        'relative permitivity': eps_r_1000,
        'Cp at 1kHz': cp_1000,
        'tan delta at 1kHz': d_1000,
        'kp': kp,
        'kt': kt,
        'C33D': c33D,
        'd31': d31,
        'Y': Y,
        's11E': s11E,
        'Qm_r': Qm_r,
        'Qm_t': Qm_t
    }

    export_to_csv(final_results)
    
    print(f"{'Qm_t':<30} | {final_results['Qm_t']:>12.2f} ")
    print(f"{'Qm_r':<30} | {final_results['Qm_r']:>12.2f} ")

    
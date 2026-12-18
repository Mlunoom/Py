import os
from tkinter import font
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size': 18, 'font.family': 'Cambria', 'axes.titlesize': 28, 'axes.labelsize': 22, 'legend.fontsize': 12, 'font.weight': 'bold'})

def compare_multiple_piezos(file_paths, f_min=1000, f_max=400000):
    # 1. Initialize the dual-axis plot canvas
    fig, ax1 = plt.subplots(figsize=(13, 8))
    ax2 = ax1.twinx()  # Shared X-axis for |Y|
    
    # Define a color palette for the different samples
    colors = ["#000980" , "#47CBFF", "#DB2828", '#FFC300',  '#FF8844', '#8844FF']
    
    print("\n--- Processing Samples ---")
    
    # 2. Loop through each file path passed to the function
    for idx, file_path in enumerate(file_paths):
        try:
            # Use a fallback color if you have more files than the colors list
            color = colors[idx % len(colors)]
            sample_name = os.path.splitext(os.path.basename(file_path))[0]
            
            # Load and parse data
            df = pd.read_csv(file_path, sep=r'\s+', header=None, 
                             names=['temp', 'freq', 'G', 'B'], dtype=str)
            
            def clean_num(series):
                return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

            df['freq'] = clean_num(df['freq'])
            df['G'] = clean_num(df['G'])
            df['B'] = clean_num(df['B'])
            df = df.dropna(subset=['freq', 'G', 'B'])

            if df.empty:
                print(f"[-] Warning: No valid numeric data in {sample_name}. Skipping.")
                continue

            # Filter data for the active resonance zone mask
            mask = (df['freq'] >= f_min) & (df['freq'] <= f_max)
            res_area = df[mask].copy()
            
            if res_area.empty:
                print(f"[-] Warning: No data in window for {sample_name}. Skipping.")
                continue

            # Calculate Admittance Magnitude |Y|
            df['Y_mag'] = np.sqrt(df['G']**2 + df['B']**2)
            res_area['Y_mag'] = np.sqrt(res_area['G']**2 + res_area['B']**2)

            # Find fr (Peak of G)
            idx_fr = res_area['G'].idxmax()
            fr = res_area.loc[idx_fr, 'freq']

            # Find fa (Valley of |Y| after fr)
            fa_window = res_area[res_area['freq'] >= fr]
            if fa_window.empty:
                idx_fa = res_area['Y_mag'].idxmin()
            else:
                idx_fa = fa_window['Y_mag'].idxmin()
            fa = res_area.loc[idx_fa, 'freq']
            
            print(f"[✔] {sample_name} -> fr: {fr/1000:.2f} kHz, fa: {fa/1000:.2f} kHz")

            # 3. Plot this specific sample's curves onto the shared axes
            # Left Axis: Conductance (G) - Solid Line
            ax1.semilogy(df['freq']/1000, df['G'], color=color, linestyle='-', linewidth=2, 
                         label=f'{sample_name} (G)')
            
            # Right Axis: Admittance Magnitude (|Y|) - Dashed Line
            ax2.semilogy(df['freq']/1000, df['Y_mag'], color=color, linestyle='--', linewidth=1.5, alpha=0.6,
                         label=f'{sample_name} (|Y|)')
            
            ax1.scatter([fr/1000], [df.loc[idx_fr, 'G']], color=color, s=30, zorder=5)
            ax2.scatter([fa/1000], [df.loc[idx_fa, 'Y_mag']], color=color, s=30, zorder=5)

            #Label for fr and fa points
            ax1.annotate(f'fr: {fr/1000:.1f} kHz', xy=(fr/1000, df.loc[idx_fr, 'G']),
                        xytext=(5, 8), textcoords='offset points', 
                        color=color, fontsize=16, fontweight='bold')
            ax2.annotate(f'fa: {fa/1000:.1f} kHz', xy=(fa/1000, df.loc[idx_fa, 'Y_mag']),
                       xytext=(5, -15), textcoords='offset points', 
                        color=color, fontsize=16, fontweight='bold')

        except Exception as e:
            print(f"[-] Error processing file {file_path}: {e}")
            continue

    # 4. Final Graph Customization & Formatting
    ax1.set_xlabel('Frequency (kHz)', fontweight='bold')
    ax1.set_ylabel('G (S)', color='blue', fontweight='bold')
    ax1.tick_params(axis='y', labelcolor='blue')
    ax1.set_xlim(f_min/1000, f_max/1000)
    ax1.set_ylim(top=1e-1,bottom=1e-6)
    ax2.set_ylabel('|Y| (S)', color='green', fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='green')
    ax2.set_ylim(top=1e-1,bottom=1e-5)

    ax1.grid(True, which="both", linestyle=":", alpha=0.5)
    
    # Combine legends from both axes transparently
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', framealpha=0.9)
    
    plt.tight_layout()

    # Save prompt
    save_name = input("\nEnter filename to save comparison plot (or press Enter to skip): ")
    if save_name.strip():
        plt.savefig(f"{save_name}_comparison.png", dpi=300)
        print(f"[+] Saved comparison as {save_name}_comparison.png")
        
    plt.show()

# --- EXECUTION ---
# Group your different measurement files here to compare them together
samples_to_compare = [
    r'IS/PIC255_S2_GB_bondedRT.txt',
    r'IS/PIC255_S1_GB_freepellet_electrodeRT.txt',
    r'IS/PIC255_S7_GB_bondedRT.txt'
]

# Run the comparison script
compare_multiple_piezos(samples_to_compare, f_min=1000, f_max=400000)
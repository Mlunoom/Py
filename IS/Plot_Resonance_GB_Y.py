import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import skrf as rf

plt.rcParams.update({'font.size': 18, 'font.family': 'Cambria', 'axes.titlesize': 20, 'axes.labelsize': 25})

def analyze_piezo_with_plot(file_path):
    try:
        # 1. Load data - Using header=None because your file starts with data
        df = pd.read_csv(file_path, sep='\s+', header=None, 
                         names=['temp', 'freq', 'G', 'B'], dtype=str)
        
        def clean_num(series):
            # Strip whitespace and replace European comma with dot
            return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

        df['freq'] = clean_num(df['freq'])
        df['G'] = clean_num(df['G'])
        df['B'] = clean_num(df['B'])
        
        # Remove rows that couldn't be converted to numbers
        df = df.dropna(subset=['freq', 'G'])
        # DEBUG PRINT: Let's see if the data looks right now
        print("\n--- Data Preview (First 5 rows) ---")
        print(df.head())

        if df.empty:
            return "Error: No valid numeric data found. Check if your file uses tabs or spaces."

    except Exception as e:
        return f"File Loading Error: {e}"

    # 2. Extract Resonance Points
    # NOTE: Ensure your file actually has frequencies between 1,000 and 400,000!
    mask = (df['freq'] >= 1000) & (df['freq'] <= 400000)
    res_area = df[mask]
    
    if res_area.empty:
        # If this triggers, it means your file doesn't have data in the 200kHz-400kHz range
        max_freq = df['freq'].max()
        min_freq = df['freq'].min()
        return f"Error: No data in 200-400kHz range. Your file range is: {min_freq:.2f} to {max_freq:.2f} Hz"

    idx_fr = res_area['G'].idxmax()
    fr = res_area.loc[idx_fr, 'freq']

    #3 Admittance calculation
    # 3. Admittance calculation
    # Calculate Y and |Y| for the full dataframe
    df['Y'] = df['G'] + 1j * df['B']
    df['Y_mag'] = np.abs(df['Y'])
    
    # Recalculate Y_mag for the subset area to do window processing
    res_area['Y_mag'] = np.abs(res_area['G'] + 1j * res_area['B'])
    
    # Dynamic Window Trick: Antiresonance (fa) is ALWAYS higher than resonance (fr)
    # This filters out low-frequency noise or baseline shifts before fr
    fa_search_window = res_area[res_area['freq'] >= fr]
    
    if fa_search_window.empty:
        # Fallback if resonance was at the very edge of your mask
        idx_fa = res_area['Y_mag'].idxmin()
    else:
        idx_fa = fa_search_window['Y_mag'].idxmin()
        
    fa = df.loc[idx_fa, 'freq']

    # 7. Generate the Figure Layout (1 Row, 2 Columns)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))

    # =========================================================================
    # LEFT PLOT: Conductance (G) and Susceptance (B) Spectrum
    # =========================================================================
    # Primary axis for Conductance (G)
    color_g = 'blue'
    ax1.semilogy(df['freq'] / 1000, df['G'], color=color_g, linewidth=2)
    ax1.set_xlabel('Frequency (kHz)', fontweight='bold')
    ax1.set_ylabel('G (S)', color=color_g, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color_g)
    ax1.set_xlim(0, 400) # Adjusted to match your analysis limit, change if needed
    

    # Create a twin axis sharing the same x-axis for Susceptance (B)
    ax1_twin = ax1.twinx()
    color_b = 'orange'
    ax1_twin.plot(df['freq'] / 1000, df['B'], color=color_b, linewidth=2, linestyle='--' )
    ax1_twin.set_ylabel('B (S)', color=color_b, fontweight='bold')
    ax1_twin.tick_params(axis='y', labelcolor=color_b)
    
    ax1.grid(True, which="both", linestyle=":", alpha=0.5)

    # Combine legends from both axes on the left plot
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines1_twin, labels1_twin = ax1_twin.get_legend_handles_labels()


    # =========================================================================
    # RIGHT PLOT: Admittance Magnitude (|Y|) Spectrum
    # =========================================================================
    color_y = 'green'
    ax2.semilogy(df['freq'] / 1000, df['Y_mag'], color=color_y, linewidth=2.5)
    ax2.set_xlabel('Frequency (kHz)', fontweight='bold')
    ax2.set_ylabel('|Y| (S)', color=color_y, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=color_y)
    ax2.set_xlim(0, 400)  # Match x-axis limits with the left plot
    
    ax2.grid(True, which="both", linestyle=":", alpha=0.5)

    # =========================================================================
    # Final Presentation Adjustments
    # =========================================================================
    plt.suptitle(f'\n$f_r$ = {fr/1000:.2f} kHz  |  $f_a$ = {fa/1000:.2f} kHz', 
                 fontsize=22, fontweight='bold', x=0.5, y=1.02)
    
    plt.tight_layout()

    # Save option
    save_name = input("Enter filename to save dual plot layout (or press Enter to skip): ")
    if save_name.strip():
        plt.savefig(f"{save_name}_spectra.png", dpi=300, bbox_inches='tight')
        print(f"Saved layout successfully as {save_name}_spectra.png")
        
    plt.show()

    # Run the script
path_to_data = r'IS/PIC255_S1_GB_freepellet_electrodeRT.txt'  # Update this path to your actual data file
results = analyze_piezo_with_plot(path_to_data)
print(results)
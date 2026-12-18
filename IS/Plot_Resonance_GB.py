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

    # 4. Plotting
    fig, ax1 = plt.subplots(figsize=(12, 7))
    
    # Left Axis: Conductance (G)
    ax1.semilogy(df['freq']/1000, df['G'], color="#1128A7", label='Conductance (G)', linewidth=2)
    ax1.set_xlabel('Frequency (kHz)')
    ax1.set_ylabel('G (S)', color="#1128A7")
    ax1.tick_params(axis='y', labelcolor='#1128A7')
    ax1.set_xlim(0, 400) # Adjusted to match your analysis limit, change if needed
    ax1.set_ylim(top=1e-1, bottom=1e-6) # Set a reasonable lower limit for G to avoid log(0) issues
    
    # Right Axis: Admittance Magnitude (|Y|)
    ax2 = ax1.twinx()
    ax2.semilogy(df['freq']/1000, df['Y_mag'], color="#DF1290", alpha=0.5, label='|Y|', linewidth=2)
    ax2.set_ylabel('|Y| (S)', color="#DF1290")
    ax2.tick_params(axis='y', labelcolor='#DF1290')
    ax2.set_ylim(top=1e-1, bottom=1e-6) # Set a reasonable lower limit for |Y| to avoid log(0) issues

    # Scatter markers for fr and fa positions
    ax1.scatter([fr/1000], [df.loc[idx_fr, 'G']], color='#ff7f0e', s=50, zorder=5, label='Resonance ($f_r$)')
    ax2.scatter([fa/1000], [df.loc[idx_fa, 'Y_mag']], color='#ff7f0e', s=50, zorder=5, label='Antiresonance ($f_a$)')
    
    plt.title(f'$f_r$={fr/1000:.2f} kHz, $f_a$={fa/1000:.2f} kHz', pad=20)
    fig.tight_layout()
    
    # SAVE BEFORE SHOW
    save_name = input("Enter filename to save plot (or press Enter to skip saving): ")
    if save_name.strip():
        plt.savefig(f"{save_name}.png", dpi=300)
        print(f"Plot saved successfully as {save_name}.png")
    
    plt.show()
    
    return f"Analysis Complete!\nResonance (fr): {fr/1000:.2f} kHz\nAntiresonance (fa): {fa/1000:.2f} kHz"

# Run the script
path_to_data = r'IS/PIC255_S1_GB_freepellet_electrodeRT.txt'
results = analyze_piezo_with_plot(path_to_data)
print(results)
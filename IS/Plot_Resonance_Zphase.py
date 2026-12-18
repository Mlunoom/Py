import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size': 18, 'font.family': 'Cambria', 'axes.titlesize': 20, 'axes.labelsize': 25})

def analyze_piezo_with_plot(file_path):
    try:
        # 1. Load data - Using header=None because your file starts with data
        df = pd.read_csv(file_path, sep='\s+', header=None, 
                         names=['temp', 'freq', 'mag', 'phase'], dtype=str)
        
        def clean_num(series):
            # Strip whitespace and replace European comma with dot
            return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

        df['freq'] = clean_num(df['freq'])
        df['mag'] = clean_num(df['mag'])
        df['phase'] = clean_num(df['phase'])
        
        # Remove rows that couldn't be converted to numbers
        df = df.dropna(subset=['freq', 'mag'])
        
        # DEBUG PRINT: Let's see if the data looks right now
        print("\n--- Data Preview (First 5 rows) ---")
        print(df.head())

        if df.empty:
            return "Error: No valid numeric data found. Check if your file uses tabs or spaces."

    except Exception as e:
        return f"File Loading Error: {e}"

    # 2. Extract Resonance Points
    # NOTE: Ensure your file actually has frequencies between 1,000 and 200,000!
    mask = (df['freq'] >= 100000) & (df['freq'] <= 2000000)
    res_area = df[mask]
    
    if res_area.empty:
        # If this triggers, it means your file doesn't have data in the 500Hz-200kHz range
        max_freq = df['freq'].max()
        min_freq = df['freq'].min()
        return f"Error: No data in 500Hz-200kHz range. Your file range is: {min_freq:.2f} to {max_freq:.2f} Hz"

    idx_fs = res_area['mag'].idxmin()
    idx_fp = res_area['mag'].idxmax()
    
    fs = df.loc[idx_fs, 'freq']
    fp = df.loc[idx_fp, 'freq']

    # 4. Plotting
    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax1.semilogy(df['freq']/1000, df['mag'], color='blue', label='|Z|')
    ax1.scatter([fs/1000, fp/1000], [df.loc[idx_fs, 'mag'], df.loc[idx_fp, 'mag']], color='red', zorder=5)
    ax1.set_xlabel('Frequency (kHz)')
    ax1.set_ylabel('|Z| (Ω)', color='blue')
    ax1.set_xlim(0.05, 2000)
    
    ax2 = ax1.twinx()
    ax2.plot(df['freq']/1000, df['phase'], color='green', alpha=0.4)
    ax2.set_ylabel('Phase (°)', color='green')
    ax2.set_ylim(-90, 90)
    
    plt.title(f'Analysis: fs={fs/1000:.2f}kHz, fp={fp/1000:.2f}kHz')
    
    # SAVE BEFORE SHOW
    save_name = input("Enter filename to save plot: ")
    plt.savefig(f"{save_name}.png", dpi=300)
    plt.show()

# Run the script
path_to_data = r'IS/10P4-pellets/10P4-7_poledRTK.txt'
results = analyze_piezo_with_plot(path_to_data)
print(results)
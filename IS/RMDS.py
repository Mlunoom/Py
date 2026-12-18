import os
import glob
import pandas as pd
import numpy as np

def calculate_set_conductance_rmsd(file_paths, f_min=1000, f_max=400000):
    """
    Loads a set of multiple files, extracts and aligns the 'G' column inside
    a frequency window, and calculates the overall RMSD of the entire dataset group.
    """
    if len(file_paths) < 2:
        return "Error: You need at least two files in the set to calculate deviation."

    def load_and_clean(path):
        try:
            # Added r'\s+' prefix to prevent invalid escape sequence warnings
            df = pd.read_csv(path, sep=r'\s+', header=None, 
                             names=['temp', 'freq', 'G', 'B'], dtype=str)
            
            def clean_num(series):
                return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

            df['freq'] = clean_num(df['freq'])
            df['G'] = clean_num(df['G'])
            return df.dropna(subset=['freq', 'G'])
        except Exception as e:
            print(f"[-] Error loading file {os.path.basename(path)}: {e}")
            return None

    # 1. Load the first file to establish the master frequency scale grid
    base_df = load_and_clean(file_paths[0])
    if base_df is None: return
    
    # Filter by your preferred frequency window
    base_df = base_df[(base_df['freq'] >= f_min) & (base_df['freq'] <= f_max)]
    master_grid = base_df[['freq', 'G']].rename(columns={'G': 'G_file0'})

    # 2. Iteratively align and merge the remaining files in the set
    for idx, path in enumerate(file_paths[1:], start=1):
        df_next = load_and_clean(path)
        if df_next is None: continue
        df_next_filt = df_next[(df_next['freq'] >= f_min) & (df_next['freq'] <= f_max)]
        
        # Merge on exact matching frequency steps
        master_grid = pd.merge(master_grid, df_next_filt[['freq', 'G']], on='freq', suffixes=('', f'_file{idx}'))

    # Extract pure 'G' numerical matrix columns (Rows = Frequencies, Columns = Files)
    g_columns = [col for col in master_grid.columns if col.startswith('G_')]
    G_matrix = master_grid[g_columns].values
    
    N_frequencies, M_files = G_matrix.shape

    # 3. Mathematical Extraction Block
    # Step A: Compute the collective mean matrix profile across all files at each frequency
    G_mean_profile = np.mean(G_matrix, axis=1, keepdims=True)
    
    # Step B: Subtract the column 'G' values from the mean to get deviation differentials
    # numpy automatically broadcasts the (N, 1) mean array across all M columns of the matrix
    deviations = G_matrix - G_mean_profile
    
    # Step C: Compute Root-Mean-Square Deviation of the collective block elements
    squared_deviations = deviations ** 2
    mean_squared_deviation = np.mean(squared_deviations) # Mean over all entries
    set_rmsd = np.sqrt(mean_squared_deviation)

    print(f"\n========================================================")
    print(f"SET ENSEMBLE RMSD ANALYSIS COMPLETE")
    print(f"========================================================")
    print(f"Number of files processed in set: {M_files}")
    print(f"Frequency evaluation bounds:     {f_min/1000:.1f} kHz to {f_max/1000:.1f} kHz")
    print(f"Data points per file track:       {N_frequencies}")
    print(f"Total variance elements evaluated: {G_matrix.size}")
    print(f"--------------------------------------------------------")
    print(f"Calculated Set RMSD (G):          {set_rmsd:.6e} S")
    print(f"========================================================")
    
    return set_rmsd

# --- EXECUTION SETUP ---
# Alternative A: Explicitly list your specific files
target_files = [
    r'IS/PIC255_S1_GB_freepelletRTK.txt',
    r'IS/PIC255_S1_GB_freepellet_2RTK.txt',
    r'IS/PIC255_S1_GB_freepellet_3RTK.txt',
]

# Alternative B: Or uncomment below to grab all files automatically matching a pattern in a directory:
# target_files = glob.glob(r'IS/PIC255_S5_GB_freepellet*.txt')

# Calculate the RMSD of the set
set_rmsd_value = calculate_set_conductance_rmsd(target_files, f_min=1000, f_max=400000)
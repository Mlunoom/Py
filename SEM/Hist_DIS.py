import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==============================================================================
# 1. FILE & DATA CONFIGURATION
# ==============================================================================
CSV_FILE_PATH = r'Py\SEM\DEBDR44_grainsize_dist .csv'  # Path to your CSV file
GRAIN_SIZE_COLUMN = 'R'            # Column representing grain size ('R' or 'Z')

# ==============================================================================
# 2. PLOT CONFIGURATION & HEX COLOR PALETTE (CUSTOMIZE HERE)
# ==============================================================================
FONT_FAMILY = 'Cambria'

# HEX Color definitions
COLOR_BAR_FILL  = '#3498db'  # Main histogram bar fill color (e.g., Soft Blue)
COLOR_BAR_EDGE  = '#1d4ed8'  # Bar border outline color (e.g., Darker Blue)
COLOR_RMS_LINE  = '#e74c3c'  # Vertical line indicating RMS value (e.g., Crimson Red)
COLOR_GRID      = '#cbd5e1'  # Gridline color (e.g., Light Gray)
COLOR_TEXT      = '#1e293b'  # Axis labels and title text color

# Plot settings
NUM_BINS = 25
FIG_SIZE = (8, 6)
DPI = 300


# ==============================================================================
# 3. DATA PROCESSING & RMS CALCULATION
# ==============================================================================
def load_and_calculate_rms(file_path, column_name):
    # Load CSV and strip extra spaces from column names (e.g., ' x' -> 'x')
    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip()
    
    if column_name not in df.columns:
        raise KeyError(
            f"Column '{column_name}' not found. Available columns are: {list(df.columns)}"
        )
    
    grain_sizes = df[column_name].dropna().values
    
    # Calculate Root Mean Square (RMS)
    rms_value = np.sqrt(np.mean(grain_sizes**2))
    
    return grain_sizes, rms_value


# ==============================================================================
# 4. PLOTTING FUNCTION
# ==============================================================================
def create_grain_histogram(grain_sizes, rms_value):
    # Set global font settings
    plt.rcParams['font.family'] = FONT_FAMILY
    plt.rcParams['font.serif'] = [FONT_FAMILY, 'DejaVu Serif', 'Times New Roman']
    
    fig, ax = plt.subplots(figsize=FIG_SIZE, dpi=DPI)
    
    # Plot Histogram
    counts, bins, patches = ax.hist(
        grain_sizes,
        bins=NUM_BINS,
        color=COLOR_BAR_FILL,
        edgecolor=COLOR_BAR_EDGE,
        linewidth=1.2,
        alpha=0.85,
        label='Grain Distribution'
    )
    
    # Add vertical dashed line for RMS value
    ax.axvline(
        rms_value,
        color=COLOR_RMS_LINE,
        linestyle='--',
        linewidth=2.2,
        label=f'RMS Grain Size = {rms_value:.2f} nm'
    )
    
    # Axis labels and title strictly adhering to requirements
    ax.set_ylabel('Counts', fontsize=14, color=COLOR_TEXT)
    ax.set_xlabel('Grain size [nm]', fontsize=14, color=COLOR_TEXT)
    ax.set_title('Grain Size Distribution', fontsize=16, fontweight='bold', color=COLOR_TEXT, pad=15)
    
    # Grid & Spacing
    ax.grid(True, linestyle=':', alpha=0.6, color=COLOR_GRID)
    ax.tick_params(axis='both', which='major', labelsize=11)
    ax.legend(frameon=True, facecolor='white', edgecolor='#e2e8f0', fontsize=11)
    
    plt.tight_layout()
    return fig


# ==============================================================================
# 5. EXECUTION
# ==============================================================================
if __name__ == '__main__':
    try:
        data, rms = load_and_calculate_rms(CSV_FILE_PATH, GRAIN_SIZE_COLUMN)
        print(f"--- RMS Calculation Results ---")
        print(f"Target Column : {GRAIN_SIZE_COLUMN}")
        print(f"Total Grains  : {len(data)}")
        print(f"RMS Value     : {rms:.4f} nm")
        
        # Generate plot
        fig = create_grain_histogram(data, rms)
        
        # Save output image
        output_filename = 'GS_hist_DEBDR44.png'
        fig.savefig(output_filename, bbox_inches='tight')
        print(f"Plot saved successfully as '{output_filename}'.")
        
        plt.show()
        
    except FileNotFoundError:
        print(f"Error: Could not find file at '{CSV_FILE_PATH}'. Check the filename/path.")
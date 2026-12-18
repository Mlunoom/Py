import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import skrf as rf

# Set presentation-ready fonts (Cambria matches your preferred style)
plt.rcParams.update({'font.size': 16, 'font.family': 'Cambria', 'axes.titlesize': 18, 'axes.labelsize': 20})

def plot_piezo_smith_chart(file_path):
    try:
        # 1. Load your experimental text file
        df = pd.read_csv(file_path, sep='\s+', header=None, 
                         names=['temp', 'freq', 'G', 'B'], dtype=str)
        
        # Helper function to fix European decimal commas if present
        def clean_num(series):
            return pd.to_numeric(series.str.strip().str.replace(',', '.'), errors='coerce')

        df['freq'] = clean_num(df['freq'])
        df['G'] = clean_num(df['G'])
        df['B'] = clean_num(df['B'])
        
        # Drop rows missing critical electrical data
        df = df.dropna(subset=['freq', 'G', 'B'])
        
        if df.empty:
            print("Error: No valid data found in the file.")
            return

    except Exception as e:
        print(f"File Loading Error: {e}")
        return

    # 2. Filter data around your resonance area (e.g., 1 kHz to 400 kHz)
    mask = (df['freq'] >= 1000) & (df['freq'] <= 400000)
    data_active = df[mask].copy()

    if data_active.empty:
        print("Warning: Target frequency mask returned no data. Using full file range instead.")
        data_active = df

    # 3. Extract your arrays
    freq_array = data_active['freq'].values
    G_measured = data_active['G'].values  # Conductance in Siemens
    B_measured = data_active['B'].values  # Susceptance in Siemens

    # 4. Combine into complex Admittance (Y = G + jB)
    Y = G_measured + 1j * B_measured

    # 5. Define System Normalization Impedance (Z0)
    # NOTE: If your circle looks tiny or distorted, alter this Z0 value 
    # to match the baseline resistance of your pellet (e.g., 50, 100, or 1000 Ohms)
    Z0 = 50 
    Y0 = 1.0 / Z0

    # 6. Convert Admittance to Complex Reflection Coefficient (Gamma)
    # This maps the rectangular G+jB plane onto the circular Smith grid
    gamma = (Y0 - Y) / (Y0 + Y)

   # 7. Generate the Figure
    fig, ax = plt.subplots(figsize=(9, 9))

    # Fix: Pass 'gamma' directly as the first argument ('s') so scikit-rf can map it
    rf.plotting.plot_smith(gamma, chart_type='admittance', ax=ax, grid=True, 
                           draw_labels=True, x_label='Real($\Gamma$)', y_label='Imag($\Gamma$)')

    # Plot your experimental data curve styling on top
    ax.plot(np.real(gamma), np.imag(gamma), color='darkblue', linewidth=2.5, label='Piezoceramic Loop')
    
    # Highlight the starting and ending frequency points
    ax.scatter(np.real(gamma)[0], np.imag(gamma)[0], color='red', s=100, zorder=5, label=f'Start ({freq_array[0]/1000:.1f} kHz)')
    ax.scatter(np.real(gamma)[-1], np.imag(gamma)[-1], color='orange', s=100, zorder=5, label=f'End ({freq_array[-1]/1000:.1f} kHz)')

    plt.title('Experimental Admittance Smith Chart', pad=20)
    plt.legend(loc='upper right')
    plt.tight_layout()
    
    # Save option
    save_name = input("Enter filename to save Smith Chart plot (or press Enter to skip): ")
    if save_name.strip():
        plt.savefig(f"{save_name}_smith.png", dpi=300)
        print(f"Saved as {save_name}_smith.png")
        
    plt.show()

# Run script using your data path
path_to_data = r'IS/PIC255_S2_GB_freepelletRTK.txt'
plot_piezo_smith_chart(path_to_data)
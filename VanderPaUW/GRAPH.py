import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. Load the data
# Assuming your file is named 'electrode_data.txt' 
# We use delim_whitespace=True to handle the alignment gaps
file_path = r'VanderPaUW/7P4-2_1mA.txt'

try:
    # We add 'comment' to ignore lines starting with '#' if they exist
    # and 'skiprows' to jump over the descriptive text at the top
    df = pd.read_csv(file_path, delim_whitespace=True, skiprows=2, comment='#')
    
    # Clean column names in case there are leading/trailing spaces
    df.columns = df.columns.str.strip()

    # 2. Extract I and V
    # Using the precise Agilent multimeter voltage
    I = df['Current K236'].values
    V = df['Voltage K236'].values

    # 3. Linear Fit
    m, b = np.polyfit(I, V, 1)
    
    # 4. Plot
    plt.scatter(I, V, label='Measured Data')
    plt.plot(I, m*I + b, color='red', label=f'Fit (R={m:.4f} Ω)')
    plt.xlabel('Current (A)')
    plt.ylabel('Voltage (V)')
    plt.legend()
    plt.show()

except Exception as e:
    print(f"Error: {e}")
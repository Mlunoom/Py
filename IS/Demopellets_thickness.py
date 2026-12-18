import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
# Defining the exporting function to append results to a CSV file
def export_to_csv(data_dict, filename="demospellets_thickness.csv"):
    df_new = pd.DataFrame([data_dict])
    file_exists = os.path.isfile(filename)
    df_new.to_csv(filename, mode='a', index=False, header=not file_exists)
    print(f"\n--- Results appended to {filename} ---")

## Thickness Mode (from Impedance Analyzer)
print("\n--- Thickness Mode (from Impedance Analyzer) ---")
fs_t = float(input("Enter fs thickness (MHz): ")) 
fp_t = float(input("Enter fp thickness (MHz): ")) 
Zmin_t = float(input("Enter Zmin thickness (Ohms): "))
Z_max_t = float(input("Enter Zmax thickness (Ohms): "))
sample_name = input("\nEnter Sample Name: ")
term_tan = np.tan((np.pi / 2) * ((fp_t - fs_t) / fp_t))
kt = np.sqrt((np.pi/2) * (fs_t/fp_t) * term_tan)
final_data = {'Sample Name': sample_name, 'fs Thickness (MHz)': fs_t, 'fp Thickness (MHz)': fp_t, 'Zmin Thickness (Ohms)': Zmin_t, 'Zmax Thickness (Ohms)': Z_max_t, 'kt': kt}
export_to_csv(final_data)


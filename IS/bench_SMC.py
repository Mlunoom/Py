import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
# Defining the exporting function to append results to a CSV file
def export_to_csv(data_dict, filename="ceramic_sm.csv"):
    df_new = pd.DataFrame([data_dict])
    file_exists = os.path.isfile(filename)
    df_new.to_csv(filename, mode='a', index=False, header=not file_exists)
    print(f"\n--- Results appended to {filename} ---")

## Thickness Mode (from Impedance Analyzer)
print("\n--- Benchmark of shape memory ceramics ---")
Smaxp = float(input("Enter Smaxp (%): ")) 
Smaxn = float(input("Enter Smaxn (%): ")) 
Sr = float(input("Enter Sr (%): "))
Eo = float(input("Enter the operational electric field (kV/cm): "))
Mat = input("\nEnter material: ")
ethasm = Sr/(Smaxp + Smaxn) * 100
d33f=float(input("Enter d33f (pm/V): "))
N = float(input("Enter the number of cycles tested: "))
To = float(input("Enter the testing temperature (°C): "))
f = float(input("Enter the testing frequency (Hz): "))
gamma_s = (Smaxp - Smaxn) / (Smaxp + Smaxn) * 100
final_data = {'Material': Mat, 'Smaxp': Smaxp, 'Smaxn': Smaxn, 'Sr': Sr, 'Eo': Eo, 'ethasm': ethasm, 'gamma_s': gamma_s, 'd33f': d33f, 'N': N, 'To': To, 'f': f}
export_to_csv(final_data)
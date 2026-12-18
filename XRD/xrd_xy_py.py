import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pybaselines import Baseline
import os

filename= input('Filename path:')

# Load your XRD data (assuming two columns: x and y)
data = pd.read_csv(filename, sep='\s+', header=0)

# Perform baseline correction (e.g., using the 'asls' algorithm)
baseline_fitter = Baseline(data[data.columns[0]], data[data.columns[1]])
baseline, params = baseline_fitter.asls()

# Subtract the baseline from the original data
corrected_y = data[data.columns[1]], - baseline

# Plot original and background-subtracted data
plt.figure(figsize=(10, 6))
plt.plot(data[data.columns[0]], data[data.columns[1]], label='Original')
plt.plot(data[data.columns[0]], baseline, label='Estimated Background', linestyle='--')
plt.plot(data[data.columns[0]], corrected_y, label='Background Subtracted')
plt.xlabel('2θ', fontname='Cambria', fontsize=16)
plt.ylabel('Intensity', fontname='Cambria', fontsize=16)
plt.legend()
plt.show()
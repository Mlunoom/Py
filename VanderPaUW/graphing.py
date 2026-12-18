import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- USER INPUTS ---
# Input your known sputtered Ni/Cu bilayer thickness here
# Example: 150 nm = 150e-7 cm
thickness_nm = 440.0  
thickness_cm = thickness_nm * 1e-7 

# --- DATA PROCESSING ---
file_path = r'VanderPaUW/E5-1_1mA.txt'  # Update this path to your actual data file
df = pd.read_csv(file_path, sep=r'\s+', header=None, names=['Temp','Field','Position','Switch index','Current K236', 'Voltage K236','Voltage A3458'], dtype=str)

# Clean up any accidental spaces in column names
df.columns = df.columns.str.strip()

# 2. FORCE DATA TO NUMERIC (This fixes the TypeError)
# 'errors=coerce' converts any text/strings into NaN (empty values)
I_numeric = pd.to_numeric(df['Current K236'], errors='coerce')
V_numeric = pd.to_numeric(df['Voltage K236'], errors='coerce')

# Drop any rows that contained text or missing values
valid_data = pd.DataFrame({'I': I_numeric, 'V': V_numeric}).dropna()

Y = valid_data['I'].values
X = valid_data['V'].values

# Check if we still have data left to fit
if len(Y) == 0:
    print("Error: No numeric data found. Please check the 'skiprows' value or column names.")
else:
    # 3. Linear Fit
    R_effective, b = np.polyfit(X, Y, 1)
    X_fit = np.linspace(X.min(), X.max(), 100)
    Y_fit = R_effective * X_fit + b
    # Apply the Van der Pauw constant for circular geometry
    R_sheet = 4.5324 * R_effective
    # Calculate Bulk Resistivity
    rho = R_sheet * thickness_cm         
    rho_micro = rho * 1e6

# Calculate R² to mathematically prove the quality of the fit
correlation = np.corrcoef(X, Y)[0, 1]
r_squared = correlation**2

# --- 3. Plotting to Verify ---
plt.figure(figsize=(7, 5))
plt.scatter(X, Y, color='blue', label='Ni/Cu=20/420', alpha=0.7, zorder=3)
plt.plot(X_fit, Y_fit, color='red', linestyle='--', label=f'Fit Line ', zorder=2)

plt.xlabel('Voltage (V)')
plt.ylabel('Current (A)')
plt.title('Ni(200W)/Cu(35W)/Cu(70W)=20nm/40nm/380nm')
plt.grid(True, linestyle=':', alpha=0.6)
plt.legend(loc='lower right')

text_str = (
        f"Slope ($R_{{eff}}$): {R_effective*1000:.3f} m$\Omega$\n"
        f"Sheet $R_s$: {R_sheet:.4f} $\Omega$/sq\n"
        f"Resistivity $R_b$: {rho_micro:.3f} $\mu\Omega\cdot$cm\n"
        f"Offset: {b:.2e} V\n"
        f"$R^2$: {r_squared:.5f}"
    )
# Place text box in top-left corner
props = dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='gray', alpha=0.8)
plt.gca().text(0.05, 0.95, text_str, transform=plt.gca().transAxes, fontsize=10,
               verticalalignment='top', bbox=props, fontfamily='monospace')

plt.tight_layout()

save_name = input("Enter filename to save plot: ")
plt.savefig(f"{save_name}.png", dpi=300)
plt.show()

# --- OUTPUTS ---
print(f"--- Van der Pauw Results ---")
print(f"Effective Slope (R): {R_effective:.6f} Ω")
print(f"Sheet Resistance (Rs): {R_sheet:.6f} Ω/sq")
print(f"Bulk Resistivity (Rb):  {rho_micro:.3f} μΩ·cm")

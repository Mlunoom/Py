import pandas as pd
import os

def manual_pzt_entry():
    print("--- Commercial PZT Data Entry ---")
    print("Enter the values exactly as they appear on your datasheet.")
    
    # 1. Collect Raw Inputs
    name = input("Material Name (e.g., Navy Type II): ")
    eps_r = float(input("Relative Permittivity (ε33T): "))
    kp = float(input("Planar Coupling (kp): "))
    kt = float(input("Thickness Coupling (kt): "))
    c33D = float(input("Elastic Stiffness (c33D) in N/m²: "))
    d31_pc = float(input("Piezo Constant (d31) in pC/N: "))
    s11e = float(input("Elastic Compliance (s11E) in m²/N: "))
    Qm = float(input("Mechanical Quality Factor (Qm): "))
    Tc = float(input("Curie Temperature (Tc) in °C: "))
    tan_delta = float(input("Loss Tangent (tan δ): "))
    
    # Unit Conversions to match your experimental SI units
    C33d = c33D*1e10  # Already in N/m²
    d31_m_v = d31_pc * 1e-12
    s11e_m2_N = s11e * 1e-12

    # yOUNG MODULUS CALCULATION
    Y_n_m2 = C33d / (1 - kt**2)
    Y_gpa = Y_n_m2 / 1e9  # Convert to GPa for easier interpretation

    new_data = {
        'sample name': name,
        'Tc (°C)': Tc,
        'tan delta': tan_delta,
        'relative permitivity': eps_r,
        'kp': kp,
        'kt': kt,
        'C33d': C33d,
        'd31': d31_m_v,
        'Y (GPa)': Y_gpa,
        's11e': s11e_m2_N,
        'Qm': Qm
    }

    # 4. Save to File
    filename = "commercial_pzt_data.csv"
    df = pd.DataFrame([new_data])
    file_exists = os.path.isfile(filename)
    
    df.to_csv(filename, mode='a', index=False, header=not file_exists)
    print(f"\n✅ {name} has been added to {filename}.")

if __name__ == "__main__":
    manual_pzt_entry()

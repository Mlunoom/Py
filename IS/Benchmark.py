import pandas as pd
import matplotlib.pyplot as plt

def plot_piezo_benchmark(summary_file="piezo_summary.csv"):
    try:
        df = pd.read_csv(summary_file)
        
        plt.figure(figsize=(10, 7))
        
        # Create the scatter plot
        # S (size) is used here to represent 'relative permitivity' as a 3rd dimension
        scatter = plt.scatter(df['d31']*1e12, df['Qm_t'],  # Qm_t is on the y-axis
                              s=df['relative permitivity']/2, # Bubble size 
                              c=df['relative permitivity'],   # Color scale
                              cmap='viridis', alpha=0.7, edgecolor='black')

        # Add labels to each point
        for i, txt in enumerate(df['Pb-excess']):
            plt.annotate(txt, (df['d31'].iloc[i]*1e12, df['Qm_t'].iloc[i]), 
                         xytext=(5, 5), textcoords='offset points', fontsize=9)

        # Formatting
        plt.xlabel('Piezoelectric Charge Constant d31 (pm/V)', fontsize=12)
        plt.ylabel('Mechanical Quality Factor (Qm)', fontsize=12)
        plt.title('Material Pb excess vs. Piezoelectric Properties', fontsize=14, pad=15)
        
        # Add a colorbar for Permittivity
        cbar = plt.colorbar(scatter)
        cbar.set_label('Relative Permittivity', rotation=270, labelpad=15)
        
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.tight_layout()
        plt.show()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    plot_piezo_benchmark()
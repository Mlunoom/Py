import pandas as pd
import matplotlib.pyplot as plt

# Set global font family (e.g., 'serif', 'sans-serif', 'monospace')
plt.rcParams['font.family'] = 'cambria'  # You can change this to your preferred font family
plt.rcParams['font.size'] = 20

def plot_piezo_benchmark(summary_file="ceramic_sm.csv"):
    try:
        df = pd.read_csv(summary_file)
        
        plt.figure(figsize=(10, 7), dpi=300)
        
        # Create the scatter plot
        # S (size) is used here to represent 'relative permitivity' as a 3rd dimension
        scatter = plt.scatter(df['Eo'], df['Sr'],  # ethasm is on the y-axis
                              s=300, # Bubble size 
                              c=df['f'],   # Color scale
                              cmap='viridis', alpha=0.7, edgecolor='black')

        # Add labels to each point
        #for i, txt in enumerate(df['Material']):
           # plt.annotate(txt, (df['Eo'].iloc[i], df['Sr'].iloc[i]), 
                         #xytext=(-20,-20), textcoords='offset points', fontsize=15)

        # Formatting
        plt.xlabel('Operational electric field (kV/cm)')
        plt.ylabel('Shape memory $S_{r}$ (%)')
        plt.tick_params(axis='both', which='major', labelsize=20)

         # Add a colorbar for Permittivity
        cbar = plt.colorbar(scatter)
        cbar.set_label('Testing frequency (Hz)', rotation=270, labelpad=15,fontsize=16)
        cbar.ax.tick_params(labelsize=15)  # Set colorbar tick label size
        
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.xlim(10, 40)
        plt.ylim(0, 0.5)
        plt.tight_layout(rect=[0, 0, 0.95, 1])
        # 3. bbox_inches='tight' guarantees nothing on the outer edges is cut off when saving
        plt.savefig('Eovsetasm_zoom_hd.png', dpi=300, bbox_inches='tight')
        plt.show()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    plot_piezo_benchmark()
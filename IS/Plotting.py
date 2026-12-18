import pandas as pd
import matplotlib.pyplot as plt

def plot_dual_axis_piezo(summary_file="piezo_summary.csv"):
    try:
        df = pd.read_csv(summary_file)
        if df.empty:
            print("The summary file is empty.")
            return

        fig, ax1 = plt.subplots(figsize=(12, 6))

        # --- Primary Axis (Left): kp ---
        color_kp = "#4534db"  # Blue
        ax1.set_xlabel('Pb-excess', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Quality Factor (Q)-thickness', color=color_kp, fontsize=12, fontweight='bold')
        ax1.scatter(df['Pb-excess'], df['Qm_t'], s=150, color=color_kp, 
                    edgecolor='black', marker='o', zorder=3)
        ax1.tick_params(axis='y', labelcolor=color_kp)
        ax1.grid(True, linestyle='--', alpha=0.3)

        # --- Secondary Axis (Right): kt ---
        ax2 = ax1.twinx()  # This is the magic line that creates the second Y-axis
        color_kt = "#e7a33c"  # Red
        ax2.set_ylabel('Quality Factor (Q)-radial', color=color_kt, fontsize=12, fontweight='bold')
        ax2.scatter(df['Pb-excess'], df['Qm_r'], s=150, color=color_kt, 
                    edgecolor='black', marker='s', zorder=3)
        ax2.tick_params(axis='y', labelcolor=color_kt)

        # Add labels to each point
        for i, txt in enumerate(df['sample name']):
            plt.annotate(txt, (df['Pb-excess'].iloc[i], df['Qm_r'].iloc[i]), 
                xytext=(20,-10), textcoords='offset points', fontsize=15)
        
        # Combine legends from both axes
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', frameon=True)

        fig.tight_layout()
        plt.xticks(rotation=45)
        plt.show()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    plot_dual_axis_piezo()
import pandas as pd
import matplotlib.pyplot as plt

def plot_any(summary_file="demospellets_thickness.csv"):
    try:
        df = pd.read_csv(summary_file)
        ##INPUT FROM THE USER
        x = input("Enter the column name for the x-axis (e.g., 'Zmin Thickness (Ohms)'): ")
        y = input("Enter the column name for the y-axis (e.g., 'Zmax Thickness (Ohms)'): ")
        s = input("Enter the column name for the size of the points (e.g., 'kt'): ")
        #lab = input("Enter the column name for the labels (e.g., 'Pb-excess'): ")
        X=df[x]
        Y=df[y]
        S=df[s]
        #L=df[lab] # DEFINITION OF LABELS

        plt.figure(figsize=(10, 7))
        
        # Create the scatter plot
        # S (size) is used here to represent 'your third parameter' as a 3rd dimension
        scatter = plt.scatter(X, Y, s=S*100, c=S, edgecolor='black')

        cbar = plt.colorbar(scatter)
        cbar.set_label('kt', rotation=270, labelpad=15)

        # Add labels to each point
        #for i, txt in enumerate(L):
        #    plt.annotate(txt, (X.iloc[i], Y.iloc[i]), 
        #                 xytext=(5, 5), textcoords='offset points', fontsize=9)

        # Formatting
        plt.xlim(1.5,max(X)*1.1)
        plt.ylim(1.5,max(Y)*1.1)
        plt.xlabel(x, fontsize=12)
        plt.ylabel(y, fontsize=12)
        plt.title('Demonstrator pellets ', fontsize=14, pad=15)

        plt.grid(True, linestyle='--', alpha=0.5)
        plt.tight_layout()
        plt.show()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    plot_any()
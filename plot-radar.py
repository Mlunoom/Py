import numpy as np
import matplotlib.pyplot as plt

def plot_multiscale_radar():
    # 1. DEFINE YOUR RAW DATA
    labels = ['d33\n(pm/V)', 'Smax\n(%)', 'Eo\n(kV/mm)', 'N at 10^4 cycles (%)', 'Sr\n(%)']
    
    # [d33, Stroke, OpField, Cyclability, ShapeMemory]
    my_raw_values = [631, 0.23 , 19, 78, 0.12]  # e.g., 10^9 cycles
    ref1_raw_values = [300, 0.37, 15, 0, 0.3] #ref = PSLZT-0.15Mn - From Gu H et al (2025)
    ref2_raw_values = [0, 0.53, 30, 75, 0.41] # ref = Mn:PNZST - From Yan et al (2016)
    # 2. DEFINE THE MAX SCALE FOR EACH AXIS (The "1.0" point)
    # These set the outer boundary of the circle
    max_scales = [800, 0.8 , 30, 100, 0.8]
    
    # 3. NORMALIZE DATA (Value / Max)
    my_norm = [v/m for v, m in zip(my_raw_values, max_scales)]
    ref1_norm = [v/m for v, m in zip(ref1_raw_values, max_scales)]
    ref2_norm = [v/m for v, m in zip(ref2_raw_values, max_scales)]
    
    # 4. RADAR GEOMETRY
    num_vars = len(labels)
    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    
    # Close the loops
    my_norm += my_norm[:1]
    ref1_norm += ref1_norm[:1]
    ref2_norm += ref2_norm[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))

    # Plot Data
    ax.fill(angles, ref1_norm, color="#c5591a", alpha=0.1, label='PSLZT-0.15Mn Ref [7]')
    ax.plot(angles, ref1_norm, color='#c5591a', linewidth=2, marker='D')
    
    ax.fill(angles, ref2_norm, color="#3317b1", alpha=0.1, label='(80)(75NBT-25ST)-20PT Ref [4]')
    ax.plot(angles, ref2_norm, color='#3317b1', linewidth=2, marker='^')
    ax.fill(angles, my_norm, color='#1f77b4', alpha=0.4, label='This work')
    ax.plot(angles, my_norm, color='#1f77b4', linewidth=2, marker='o')

    # 5. CUSTOMIZE THE AXES
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    
    # Set the labels at the outer edge
    ax.set_thetagrids(np.degrees(angles[:-1]), labels)
    # angles[:-1] refers to the positions, labels is your list of names
    ax.set_thetagrids(np.degrees(angles[:-1]), labels, 
                  fontsize=20, 
                  fontweight='bold', 
                  color='navy' )  
    

    # Add custom scale numbers for each axis
    for i, (labels, max_val) in enumerate(zip(labels, max_scales)):
        # Calculate position for the text
        angle_rad = angles[i]
        # We place numbers at 20%, 40%, 60%, 80%, and 100% of the way out
        for percent in [0.20,0.4,0.6,0.8,1.0]:
            val = max_val * percent
            ax.text(angle_rad, percent, f'{val:g}', color="gray",
                    fontsize=15, ha="center", va="center", 
                    bbox=dict(facecolor='white', edgecolor='none', alpha=0.5))
    ax.tick_params(axis='x', which='major', pad=15)  # Move labels away from the center
  
    ax.set_yticklabels([]) # Hide the default global circular labels
    plt.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1))
    
    plt.show()

if __name__ == "__main__":
    plot_multiscale_radar()
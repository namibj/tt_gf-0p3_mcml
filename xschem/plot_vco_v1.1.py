import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def parse_spice_mt_files(directory_path):
    """
    Scans a directory for .mt files, parses the target variables, 
    and returns a pandas DataFrame.
    """
    # Initialize dictionary to hold our extracted parameters
    data = {
        'VCO_TAIL_CURRENT': [],
        'OUTPUT_FREQ': [],
        'VCO_LOAD_PFET_CODE': []
    }

    # Find all files containing '.mt' in the target directory
    file_pattern = os.path.join(directory_path, '*.mt*')
    mt_files = glob.glob(file_pattern)
    
    print(f"Found {len(mt_files)} matching files in '{directory_path}'. Parsing...")

    for file in mt_files:
        tail_current = None
        output_freq = None
        pfet_code = None

        # Read each file and extract values
        # We use errors='ignore' in case there are stray binary characters from tar artifacts
        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()
                if line.startswith('OUTPUT_FREQ'):
                    output_freq = float(line.split('=')[1].strip())
                elif line.startswith('VCO_LOAD_PFET_CODE'):
                    pfet_code = float(line.split('=')[1].strip())
                elif line.startswith('VCO_TAIL_CURRENT'):
                    tail_current = float(line.split('=')[1].strip())

        # Only append to dataset if all three variables were successfully found in the file
        if None not in (tail_current, output_freq, pfet_code):
            data['VCO_TAIL_CURRENT'].append(tail_current)
            data['OUTPUT_FREQ'].append(output_freq)
            data['VCO_LOAD_PFET_CODE'].append(pfet_code)

    return pd.DataFrame(data)

def plot_vco_data(df):
    """
    Generates a multi-line plot using seaborn.
    X-axis: VCO_TAIL_CURRENT
    Y-axis: OUTPUT_FREQ
    Lines (Hue): VCO_LOAD_PFET_CODE
    """
    # Sort the data so the line plot connects points in the correct order (left to right)
    df = df.sort_values(by=['VCO_LOAD_PFET_CODE', 'VCO_TAIL_CURRENT'])

    # Initialize the plot figure
    plt.figure(figsize=(10, 6))

    # Seaborn automatically groups the data by 'hue' and plots individual lines
    sns.lineplot(
        data=df,
        x='VCO_TAIL_CURRENT',
        y='OUTPUT_FREQ',
        hue='VCO_LOAD_PFET_CODE',
        marker='o',          # Adds dots at the actual data points
        palette='viridis',   # A clean, colorblind-friendly colormap
        linewidth=2
    )

    # Formatting the visual presentation
    plt.title('VCO Output Frequency vs. Tail Current', fontsize=14, fontweight='bold')
    plt.xlabel('VCO Tail Current (A)', fontsize=12)
    plt.ylabel('Output Frequency (Hz)', fontsize=12)
    
    # Add a grid for easier reading
    plt.grid(True, which='both', linestyle='--', linewidth=0.5, alpha=0.7)

    # Enforce scientific notation on both axes for standard SPICE readouts
    plt.ticklabel_format(style='sci', axis='x', scilimits=(0,0))
    plt.ticklabel_format(style='sci', axis='y', scilimits=(0,0))

    # Adjust legend position and title
    plt.legend(title='LOAD_PFET_CODE', bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Prevents clipping of the legend
    plt.tight_layout() 
    
    # Render the plot
    plt.show()

if __name__ == "__main__":
    # Define the directory where your extracted .mt files are located. 
    # '.' means the current working directory. Change this to your target path.
    TARGET_DIRECTORY = '.' 
    
    # 1. Parse the files
    df = parse_spice_mt_files(TARGET_DIRECTORY)

    # 2. Plot the data if successfully parsed
    if not df.empty:
        print(f"Successfully processed {len(df)} data points. Generating plot...")
        plot_vco_data(df)
    else:
        print("Error: No valid data points were extracted. Please check the directory path and file extensions.")
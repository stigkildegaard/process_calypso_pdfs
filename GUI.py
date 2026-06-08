import tkinter as tk
from tkinter import scrolledtext  # For the scrollable text area
import sys #for command line arguments
import os 
from process_CALYPSO_pdfs_module import process_CALYPSO_pdfs

# ... your process_CALYPSO_pdfs function ...

def run_process_CALYPSO_pdfs():
    input_folder = input_entry.get()
    output_folder = output_entry.get()
    results_name = results_entry.get()

    try:
        output_string = process_CALYPSO_pdfs(input_folder, output_folder, results_name) #capture output

        if output_string is not None: #check for output
          output_area.insert(tk.END, output_string)
        else:
          output_area.insert(tk.END, "No output from process_CALYPSO_pdfs")

    except Exception as e:
        output_area.insert(tk.END, f"Error: {e}\n")

root = tk.Tk()
root.title("CALYPSO PDF Processor")

#Initial window size
root.geometry("1024x1024") 
root.grid_propagate(False) #Allow widgets to control window size

# Input boxes
folder = os.path.dirname(os.path.realpath(__file__))

input_label = tk.Label(root, text="Input Folder:")
input_label.grid(row=0, column=0, sticky="w", padx=5, pady=5) #add padding
input_entry = tk.Entry(root, width=30)
input_entry.insert(0, folder+"\\input")  # Default value
input_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5) #add padding and sticky ew

output_label = tk.Label(root, text="Output Folder:")
output_label.grid(row=1, column=0, sticky="w", padx=5, pady=5)
output_entry = tk.Entry(root, width=30)
output_entry.insert(0, folder+"\\output")  # Default value
output_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

results_label = tk.Label(root, text="Results Name:")
results_label.grid(row=2, column=0, sticky="w", padx=5, pady=5)
results_entry = tk.Entry(root, width=30)
results_entry.insert(0, "output")
results_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)


# Button
run_button = tk.Button(root, text="Run", command=run_process_CALYPSO_pdfs)
run_button.grid(row=3, column=1)

# Output area
output_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=40, height=10)
output_area.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=5, pady=5) #add sticky nsew


#Configure column weights
root.columnconfigure(1, weight=1) #make the second column expandable
root.rowconfigure(4, weight=1) #make the last row expandable


root.mainloop()
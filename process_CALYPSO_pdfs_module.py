
from pdfminer.high_level import extract_text # pip install pdfminer.six
import sys
import os
import re
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.transforms as plttr
import matplotlib.patches as patches
import openpyxl

class struct(object):
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)
        
#----------------------------------------------------------------------

def load_from_pdf_files(folder):
    output_message = []
    allres = []
    files_list = [filename for filename in os.listdir(folder) if filename.endswith(".pdf")]
    Nfiles = len(files_list)
    if Nfiles == 0:
        print(f"No pdf files found in folder {folder}")
        output_message.append(f"No pdf files found in folder {folder}")
        return None, None, None, output_message
    output_message.append("Working on {} pdf files:\n".format(Nfiles))
    for i in range(0, Nfiles):
        output_message.append(files_list[i]+"\n")
        results = extract_measurements_from_CALYPSO_pdf(folder, files_list[i])
        allres.append(results)
    return files_list, Nfiles, allres, output_message

#----------------------------------------------------------------------

def load_from_xls_files(folder):
    output_message = []
    allres = []
    files_list_xls = [filename for filename in os.listdir(folder) if filename.endswith(".xls")]
    files_list_xlsx = [filename for filename in os.listdir(folder) if filename.endswith(".xlsx")]
    files_list = files_list_xls + files_list_xlsx
    Nfiles = len(files_list)
    if Nfiles == 0:
        print(f"No xls files found in folder {folder}")
        output_message.append(f"No xls files found in folder {folder}")
        return None, None, None, output_message
    output_message.append("Working on {} xls files:\n".format(Nfiles))
    for i in range(0, Nfiles):
        output_message.append(files_list[i]+"\n")
        results = extract_measurements_from_CALYPSO_xls(folder, files_list[i])
        allres.append(results)
    return files_list, Nfiles, allres, output_message

#----------------------------------------------------------------------

def extract_measurements_from_CALYPSO_files(folder):
    output_message = []
    allres = []
    files_list = []
    Nfiles = 0

    files_list_pdf, Nfiles_pdf, allres_pdf, output_message_pdf = load_from_pdf_files(folder)
    if files_list_pdf is not None:
        files_list.extend(files_list_pdf)
        Nfiles += Nfiles_pdf
        allres.extend(allres_pdf)
        output_message.extend(output_message_pdf)
    files_list_xls, Nfiles_xls, allres_xls, output_message_xls = load_from_xls_files(folder)
    if files_list_xls is not None:
        files_list.extend(files_list_xls)
        Nfiles += Nfiles_xls
        allres.extend(allres_xls)
        output_message.extend(output_message_xls)
    # If both file types are missing, return a message indicating no files were found
    if Nfiles == 0:
        output_message.append(f"No pdf or xls files found in folder {folder}")
        return None, output_message        


    # Make a Pandas dataframe by first making a dictionary with measured data for all parts
    Nmeas = len(allres[0].meas)
    measurements = []
    meas_names = []
    for i in range(0, Nmeas):
        measurement = {
            'Category': 'Measured value',
            'measurement_no': i+1,
            'measurement': allres[0].meas[i]['name'], 
            'nominal': allres[0].meas[i]['nom'],
            '+tol': allres[0].meas[i]['ptol'],
            '-tol': allres[0].meas[i]['mtol']
        }
        meas_names.append(allres[0].meas[i]['name'])
        for j in range(0, len(allres)):
            measurement[allres[j].file] = allres[j].meas[i]['val']
        measurements.append(measurement)
    measurements_df = pd.DataFrame(measurements)
    
    # Make a new dataframe to store the deviations
    deviations_df = measurements_df.copy(deep=True)
    for i in range(0, Nmeas):
        deviations_df.loc[i,'Category'] = 'Deviation'
        for j in range(0, len(allres)):
            deviations_df.loc[i, allres[j].file] = allres[j].meas[i]['dev']

    # Make an additional dataframe to store the deviations relative to the tolerance
    rel_deviations_df = measurements_df.copy(deep=True)
    for i in range(0, Nmeas):
        rel_deviations_df.loc[i,'Category'] = 'Deviation rel to tol'
        for j in range(0, len(allres)):
            rel_deviations_df.loc[i, allres[j].file] = round(100.0*allres[j].meas[i]['dev']/max(abs(allres[j].meas[i]['ptol']), abs(allres[j].meas[i]['mtol'])),0)

    result = struct(measurements_df=measurements_df, deviations_df=deviations_df, rel_deviations_df=rel_deviations_df, allres=allres,
                    Nmeas = Nmeas, Nfiles = Nfiles, filenames = files_list, measnames = meas_names)

    return result, output_message

#----------------------------------------------------------------------

def plot_relative_deviations(data):
    plt.rcParams["figure.figsize"] = [18, 12] 
    plt.rcParams["figure.autolayout"] = True
    fig_handle, ax = plt.subplots()

    plt.ylabel("Deviation relative to tolerance [%]", fontsize=12.0, fontweight='bold')

    xmeas = np.arange(1, data.Nmeas + 1)  # Generates 1, 2, ..., Nmeas

    # Add big black markers to indicate the limits of the tolerance ranges on the plot
    markerwidth = 0.8 # width of rectangle
    markerheight = 3 # height of rectangle
    ptollim = np.zeros(data.Nmeas)
    mtollim = np.zeros(data.Nmeas)
    for i in range(0, data.Nmeas):
        ptollim[i] = 100.0*data.allres[0].meas[i]['ptol']/max(abs(data.allres[0].meas[i]['ptol']), abs(data.allres[0].meas[i]['mtol']))
        mtollim[i] = 100.0*data.allres[0].meas[i]['mtol']/max(abs(data.allres[0].meas[i]['ptol']), abs(data.allres[0].meas[i]['mtol']))
        rect = patches.Rectangle((xmeas[i]-0.5*markerwidth, ptollim[i]-0.5*markerheight), markerwidth, markerheight, linewidth=1, edgecolor='black', facecolor='black')
        ax.add_patch(rect)
        rect = patches.Rectangle((xmeas[i]-0.5*markerwidth, mtollim[i]-0.5*markerheight), markerwidth, markerheight, linewidth=1, edgecolor='black', facecolor='black')
        ax.add_patch(rect)
    plt.xticks(xmeas, data.measnames, rotation=90)

    # Add the relative deviations for all the measurements to the plot
    Y = np.zeros((data.Nfiles, data.Nmeas))
    for i in range(0, data.Nfiles):
        for j in range(0, data.Nmeas):
            Y[i][j] = data.rel_deviations_df.loc[j, data.filenames[i]]
        plt.plot(xmeas, Y[i], marker='.', markersize=10, linestyle='None', label=data.filenames[i])

    # Add the mean values and show the standard deviations
    mean = np.mean(Y, axis=0)
    plt.plot(xmeas, mean, marker='_', markersize=(5)*8, linestyle='None', color='0.6', label='mean')
    std = np.std(Y, axis=0)
    STDS = np.zeros((6, data.Nmeas))
    for i in range(0, 2+1):
        STDS[i*2][:]   = mean-(i+1)*std
        STDS[i*2+1][:] = mean+(i+1)*std
        plt.plot(xmeas, STDS[i*2][:],   marker='_', markersize=(3-i)*8, linestyle='None', color='0.6', label='+/- '+str(i+1)+' x std dev')
        plt.plot(xmeas, STDS[i*2+1][:], marker='_', markersize=(3-i)*8, linestyle='None', color='0.6', label='')

    plt.grid()
    plt.legend()
    #fig_handle.tight_layout()
    resize_axes_to_fit_legend(fig_handle, ax, legend_y0=0.9, direction="h", borderaxespad=0.2)
    #plt.show()


    return fig_handle

#----------------------------------------------------------------------

def resize_axes_to_fit_legend(fig, ax, legend_x0=1, legend_y0=1, direction = "v", padpoints = 3, **kwargs):
    otrans = ax.figure.transFigure
    t = ax.legend(bbox_to_anchor=(legend_x0,legend_y0), loc=1, bbox_transform=otrans, **kwargs)
    plt.tight_layout(pad=1)
    ax.figure.canvas.draw()
    plt.tight_layout(pad=1)
    ppar = [0,-padpoints/72.] if direction == "v" else [-padpoints/72.,0] 
    trans2=plttr.ScaledTranslation(ppar[0],ppar[1],fig.dpi_scale_trans)+\
            ax.figure.transFigure.inverted() 
    legend_box = t.get_window_extent().transformed(trans2 )
    axes_box = ax.get_position()
    if direction=="v":
        ax.set_position([axes_box.x0, axes_box.y0, axes_box.width, legend_box.y0-axes_box.y0]) 
    else:
        ax.set_position([axes_box.x0, axes_box.y0, legend_box.x0-axes_box.x0, axes_box.height])
        ax.set_position([axes_box.x0, axes_box.y0, legend_box.x0-axes_box.x0, 0.9-axes_box.y0])

#----------------------------------------------------------------------

def extract_measurements_from_CALYPSO_pdf(folder, filename):
    fullfilename = os.path.join(folder, filename)
    all_lines = get_text_from_pdf(fullfilename)
    partname = get_partname_calypso(all_lines)
    meas_lines = get_measurement_lines_calypso(all_lines)
    measurements = get_measurements_calypso_pdf(meas_lines)
    result = struct(file=filename, part=partname, meas=measurements)
    return result

#----------------------------------------------------------------------

def extract_measurements_from_CALYPSO_xls(folder, filename):
    fullfilename = os.path.join(folder, filename)
    partname = get_partname_calypso_xls(fullfilename)
    measurements = get_measurements_calypso_xls(fullfilename)
    result = struct(file=filename, part=partname, meas=measurements)
    return result

#----------------------------------------------------------------------

def get_text_from_pdf(fullfilename):
    if fullfilename.endswith(".pdf"):  # Check if the file is a PDF
        text = extract_text(fullfilename)
        lines = text.split('\n')
        non_empty_lines = [line for line in lines if line]
        #non_empty_lines = lines # just return all lines
    return non_empty_lines

#----------------------------------------------------------------------

def get_df_from_pdf(fullfilename):
    if fullfilename.endswith(".xls"):  # Check if the file is a xls
        df = pd.read_excel(fullfilename, )
        text = extract_text(fullfilename)
        lines = text.split('\n')
        non_empty_lines = [line for line in lines if line]
        #non_empty_lines = lines # just return all lines
    return non_empty_lines

#----------------------------------------------------------------------

def get_partname_calypso(lines):
    for i in range(0, len(lines)):
        if lines[i] == 'Text':
            partname = lines[i+1]
            break
    return partname

#----------------------------------------------------------------------

def get_measurement_lines_calypso(lines):
    startline = -1
    endline = -1
    for i in range(0, len(lines)):
        if lines[i] == '+/-':
            startline = i + 1
            break
    for i in range(startline, len(lines)):
        if lines[i].startswith(("Text", "Event", "n.def")):
            endline = i-1
            break
    if (startline > 0) and (endline > 0):
       measurement_lines = lines[startline:endline+1]
    else:
        measurement_lines = None
    return measurement_lines

#----------------------------------------------------------------------

def get_measurements_calypso_pdf(lines):
    restlines = lines
    measurements =  []
    while len(restlines) > 5:
        measurement, restlines = pop_measurement_calypso(restlines)
        measurements.append(measurement)
    return measurements

#----------------------------------------------------------------------

def pop_measurement_calypso(lines):
    measurement = dict()    
    for i in range(0, len(lines)):
        if lines[i][0].isalpha():
            measurement['name'] = lines[i]
            measurement['val'] = check_float(extract_numerical_value(lines[i+1]), -9999.0, 'Unable to convert measured value')
            measurement['nom'] = check_float(extract_numerical_value(lines[i+2]), -9999.0, 'Unable to convert nominal value')
            measurement['ptol'] = check_float(extract_numerical_value(lines[i+3]), -9999.0, 'Unable to convert plus tolerance')
            measurement['mtol'] = check_float(extract_numerical_value(lines[i+4]), -9999.0, 'Unable to convert minus tolerance')
            measurement['dev'] = check_float(extract_numerical_value(lines[i+5]), -9999.0, 'Unable to convert deviation')
            break
    for i in range(i+1, len(lines)):
        if lines[i][0].isalpha():
            break
    rest_lines = lines[i:]
    return measurement, rest_lines

#----------------------------------------------------------------------

def get_partname_calypso_xls(fullfilename):
    df = pd.read_excel(fullfilename)
    partname = df.iloc[6,5]
    return partname

#----------------------------------------------------------------------

def get_measurements_calypso_xls(fullfilename):
    df = pd.read_excel(fullfilename, skiprows=12)
    measurements =  []
    for i in range(0, df.shape[0]):
        measurement = {'name' : df["Characteristic"][i],
                        'val'  : df["Actual"][i],
                        'nom'  : df["Nominal"][i],
                        'ptol' : df["Upper Tol"][i],
                        'mtol' : df["Lower Tol"][i],
                        'dev'  : df["Deviation"][i]
                        }
        measurements.append(measurement)
    return measurements

#----------------------------------------------------------------------

def extract_numerical_value(input_string):
    match = re.search(r"([+-]?\d*\.?\d+)", input_string) #finds one or more digits, optionally with a decimal point and sign.
    if match:
        return match.group(1)
    else:
        return None # Handle cases where no numerical value is found
    
#----------------------------------------------------------------------

def check_float(string, defaultval, warning):
    try:
        x = float(string)
        return x
    except ValueError:
        print('WARNING: ' + warning + '"' + string + '" to numerical value.')
        return defaultval
    
#----------------------------------------------------------------------

def save_matplotlib_figs_to_pdf(filename, fig_nums = []): 
    # source: https://www.geeksforgeeks.org/save-multiple-matplotlib-figures-in-single-pdf-file-using-python/
    import matplotlib 
    from matplotlib import pyplot as plt 
    from matplotlib.backends.backend_pdf import PdfPages 

    # PdfPages is a wrapper around pdf  
    # file so there is no clash and create 
    # files with no error. 
    p = PdfPages(filename) 
      
    # get_fignums Return list of existing  
    # figure numbers 
    if len(fig_nums) == 0:
        fig_nums = plt.get_fignums()   
    figs = [plt.figure(n) for n in fig_nums] 
      
    # iterating over the numbers in list 
    for fig in figs:  
        
        # and saving the files 
        fig.savefig(p, format='pdf')  
      
    # close the object 
    p.close() 

#----------------------------------------------------------------------

def process_CALYPSO_pdfs(inputfolder, outputfolder, results_name):


    # Ectract data
    data, output_message = extract_measurements_from_CALYPSO_files(inputfolder)

    if data is not None:
        # Export to Excel file
        Excel_filename = os.path.join(outputfolder, results_name+'.xlsx')
        output_message.append("Writing data to "+Excel_filename+"\n")
        results_df = pd.concat([data.measurements_df, data.deviations_df, data.rel_deviations_df], ignore_index=False)
        Path(outputfolder).mkdir(parents=True, exist_ok=True)
        results_df.to_excel(Excel_filename, index=False)

        # Make plot of relative deviations
        pdf_filename = os.path.join(outputfolder, results_name+'.pdf')
        output_message.append("Writing "+pdf_filename+"\n")
        fig_handle = plot_relative_deviations(data)
        save_matplotlib_figs_to_pdf(pdf_filename, [fig_handle.number])
        plt.close(fig_handle)

    output_message.append("Done\n")
    return "".join(output_message)

#----------------------------------------------------------------------

if __name__ == "__main__":

    CommandLineTool = False

    if CommandLineTool: # command line mode
        if len(sys.argv) != 4:
            print("Usage: process_CALYPSO_pdfs <inputfolder> <outputfolder> <results_name>")
            sys.exit(1)
        inputfolder = sys.argv[1]
        outputfolder = sys.argv[2]
        results_name = sys.argv[3]
    else:
        # Specify folder containing the PDF files and the name of the results file
        #inputfolder = "C:\\SIM_SKA\\Python\\process_CALYPSO_pdfs\\Ceramic pistons\\2022-01-25 Kyocera\\Silicon nitride pistons"
        #inputfolder = "C:\\SIM_SKA\\Python\\process_CALYPSO_pdfs\\Ceramic pistons\\2022-01-25 Kyocera\\Silicon carbide pistons"
        #inputfolder = "C:\\SIM_SKA\\Python\\process_CALYPSO_pdfs\\Ceramic pistons\\2022-01-25 Kyocera\\Silicon carbide pistons excluding #12"
        #inputfolder = "C:\\SIM_SKA\\Python\\process_CALYPSO_pdfs\\Ceramic pistons\\2024-12-13_HTC_pistons\\page1"
        #inputfolder = "C:\\SIM_SKA\\Python\\process_CALYPSO_pdfs\\Ceramic pistons\\2024-12-13_HTC_pistons\\page2"
        #inputfolder = "C:/SIM_SKA/Python/process_CALYPSO_pdfs/Ceramic pistons/2024-12-13_Raushcert_pistons/033382_Side 1_Excel"
        inputfolder = "C:/SIM_SKA/Python/process_CALYPSO_pdfs/180B5244"
        outputfolder = os.path.join(inputfolder, 'output')
        results_name = "results"

    # Ectract data
    process_CALYPSO_pdfs(inputfolder, outputfolder, results_name)
    #plt.show()


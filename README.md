# APThreshold 2

## Overview
Spike threshold variability influences the temporally precise encoding of input signals in neurons, with its adaptation to membrane potential serving as a key mechanism underlying this variability. Dynamic threshold models can predict threshold trajectories and spike timing directly from experimentally recorded membrane voltage, providing an effective means of quantifying threshold adaptation. However, performing threshold adaptation modeling across large-scale recordings typically involves complex ad-hoc programming, high computational cost, and cumbersome data management. In this study, we developed APThreshold 2 to support batch parametric modeling and analysis of spike threshold adaptation without programming. The software integrates three dynamic threshold models and provides a complete batch modeling workflow that comprises data import, action potential extraction, spike timing measurement, threshold model fitting, and model performance evaluation. APThreshold 2 employs an SQLite database to manage raw membrane voltage and resulting data, and utilizes Numba just-in-time compilation to accelerate the numerical solving of the threshold models. We provide three application examples of how to utilize our software to optimize threshold model parameters on either simulated or experimental voltage traces. Our results demonstrated that APThreshold 2 could serve as an effective and convenient tool for capturing spike threshold adaptation to membrane voltage across cell types. 


## Features
- Model and analyze spike threshold adaptation
- Fit dynamic threshold model in batches
- Predict spike timing in multiple recordings
- Visualize data in a point-and-click manner
- Graphical user interface (GUI)

## Installation
The software supports installation and execution across multiple operating systems (Windows, Linux, and
macOS). We provide two options to launch APThreshold 2: (1) Clone the [source code](https://github.com/WindyMelodies/APThreshold2.git) and run it in a Python environment. (2)  Run the pre-built APThreshold2.exe file for quick execution on Windows.
### Option 1: Running from Source Code (All Platforms)
We recommend using Anaconda to deploy the Python environment for APThreshold2.
1. Install Anaconda and Git  
    Download Anaconda from https://www.anaconda.com/download/success.  
    Download Git from https://git-scm.com/downloads.  
2. Clone the APThreshold 2 Repository    
    Open a terminal or command prompt and run:
    ```commandline
   git clone https://github.com/WindyMelodies/APThreshold2.git
   ```
3. Set up conda environment  
    
    ```commandline
    conda env create --file environment.yml
    conda activate APThreshold2
    ```
4. Run APThreshold 2
    ```commandline
   cd APThreshold2
   python main.py
   ```

### Option 2: Running as a Standalone .exe File (Windows Only)
1. Download the executable  
    [APThreshold2.zip]()(contains the standalone version of APThreshold2)
2. Extract the .zip file  
3. Run APThreshold 2  
    Click the 'APThreshold2.exe' file.
    


> **Note:** The standalone version is currently available for Windows only.  
> For Linux and macOS users, please follow *Option 1: Running from Source Code*.

## Support

If you have issues, please contact us at guoshengyi@tju.edu.cn or pengzhanzhang@tju.edu.cn.

## Cite

If our software is helpful to your research, please cite the following reference in which we present APThreshold2 and demonstrate its ability with several use cases:
>XXX
## Author
Pengzhan Zhang and Guosheng Yi*  
School of Electrical and Information Engineering, Tianjin University, Tianjin, People’s Republic of China

## License

The project is licensed under the GPL-3.0 License.


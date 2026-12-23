# IVIM simulation framework: effect of SNR and the number of repetitions per b-value on repeatability

This repository contains a simulation of intravoxel incoherent motion (IVIM) MRI, used to study how the number of signal averages affects the repeatability of D, f and D*.

| Script | What it does |
|---|---|
| `Generate_fit_IVIMsignal.py` | Simulates noisy diffusion signals, fits them with the OSIPI TF2.4 reference algorithm, and saves the true and fitted parameters |
| `Paired_repeatability_calculations.py` | Reads those files and calculates the repeatability of D, f and D* for each number of averages |

Manuscript that the code belongs to is currently submitted.

## Installation

The script needs Python 3.11 or newer and the [OSIPI TF2.4 IVIM-MRI Code Collection](https://github.com/OSIPI/TF2.4_IVIM-MRI_CodeCollection), which is not included here. Clone both into the same parent folder:

```bash
git clone https://github.com/OSIPI/TF2.4_IVIM-MRI_CodeCollection.git
git -C TF2.4_IVIM-MRI_CodeCollection checkout be85ee342005d3e56afacc6b7f9b0980c734b80a

git clone https://github.com/Bneijndorff/IVIM_repeatability_simulations.git
cd IVIM_repeatability_simulations
pip install -r requirements.txt
```

The `checkout` step is applied to make sure this pipeline runs with the compatible version of the OSIPI IVIM code repository.

## Usage
 
### 1. Run the simulation
 
Set `output_path` in `Generate_fit_IVIMsignal.py`, with a different file name for each number of averages. Then run the script with the OSIPI folder on the Python path.
 
Linux/macOS:
 
```bash
PYTHONPATH=../TF2.4_IVIM-MRI_CodeCollection python Generate_fit_IVIMsignal.py
```
 
Windows (PowerShell):
 
```powershell
$env:PYTHONPATH = "..\TF2.4_IVIM-MRI_CodeCollection"
python Generate_fit_IVIMsignal.py
```
 
The full simulation performs about 9.5 million fits, so expect a long run. Lower `sims` for a quick test.
 
### 2. Calculate the repeatability
 
In `Paired_repeatability_calculations.py`, set the input path to the CSV files from step 1 and `output_path` to an `.xlsx` file. Then run:
 
```bash
python Paired_repeatability_calculations.py
```

## Simulation settings

| Setting | Value |
|---|---|
| D (mm²/s) | 11 values, 0.0003 to 0.003 |
| f | 9 values, 0.01 to 0.7 |
| D* (mm²/s) | 8 values, 0.005 to 0.1 |
| b-values (s/mm²) | 0, 1, 5, 10, 15, 25, 50, 75, 100, 150, 200, 250, 300, 350, 400, 500 |
| Averages per b-value | 12 down to 1 |
| Noise realisations | 1000 per parameter combination |
| SNR | 15-60 |
| Noise type | Rician |
| Fit | OSIPI `TF_reference_IVIMfit`, b-value threshold 150 s/mm² |
| Random seed | 42 |

The signal model is

S(b) = S0 · [ f · exp(−b · D*) + (1 − f) · exp(−b · D) ], with S0 = 1.

The SNR at each b-value is

SNR(b) = SNR_b0 · exp(−b / 1000) · √(number of averages),

and is divided by √3 at b = 0. The noise standard deviation is S(b) / SNR(b).

## Repeatability analysis
 
For each combination of true D, f and D*, the 1000 noise realisations are split into 500 test-retest pairs. For each fitted parameter, the script calculates:
 
- **wSD**: within-subject standard deviation, the square root of the mean within-pair variance
- **RC**: repeatability coefficient, 2.77 · wSD
- **wCV**: within-subject coefficient of variation (%), the square root of the mean of (within-pair variance / pair mean²)
- **RCp**: percentage repeatability coefficient, 2.77 · wCV
 
These values are then averaged over all 792 parameter combinations.

## Output
 
### Simulation
 
One CSV file per number of averages, with 792,000 rows (792 parameter combinations × 1000 realisations):
 
| Column | Meaning |
|---|---|
| `Simulation` | Index of the simulated signal |
| `D_true`, `f_true`, `Dp_true` | Parameters used to simulate the signal |
| `D_fit`, `f_fit`, `Dp_fit` | Fitted parameters |
 
`Dp` is the pseudo-diffusion coefficient D*.
 
### Repeatability
 
One Excel file with the sheets `Mean_RC_D`, `Mean_RC_f` and `Mean_RC_Dp`. Each has one row per number of averages:
 
| Column | Meaning |
|---|---|
| `wSD`, `RC` | In the units of the parameter |
| `wCV`, `RCp` | In % |
| `CI_wSD_low`, `CI_wSD_high`, `CI_wCV_low`, `CI_wCV_high` | 95% confidence limits per parameter combination, averaged over all combinations |
| `D_true`, `f_true`, `Dp_true` | Mean of the simulated values (the same in every row) |
| `averages` | Number of averages |

## Credits

The fitting algorithm comes from the [OSIPI TF2.4 IVIM-MRI Code Collection](https://github.com/OSIPI/TF2.4_IVIM-MRI_CodeCollection) (Apache-2.0). Please cite it as described in its `CITATION.cff`.

## License and contact

<!-- TODO: add a LICENSE file and name it here. -->
For contact: Ben Neijndorff, The Netherlands Cancer Institute, Amsterdam, The Netherlands.
b.neijndorff@nki.nl
https://orcid.org/0009-0004-8213-5183

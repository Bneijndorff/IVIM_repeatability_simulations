# IVIM simulation framework: effect of SNR and the number of repetitions per b-value on repeatability

This repository contains a script ("Generate_fit_IVIMsignal.py") for simulation of intravoxel incoherent motion (IVIM) MRI. It simulates noisy diffusion signals for a range of tissue parameters and numbers of signal averages, fits them with the OSIPI TF2.4 reference algorithm, and saves the true and fitted parameters.

The next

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

1. Set `output_path` in the script. Use a different file name for each number of averages, otherwise each file overwrites the previous one.
2. Run the script with the OSIPI folder on the Python path.

Linux/macOS:

```bash
PYTHONPATH=../TF2.4_IVIM-MRI_CodeCollection python YOUR_SCRIPT.py
```

Windows (PowerShell):

```powershell
$env:PYTHONPATH = "..\TF2.4_IVIM-MRI_CodeCollection"
python YOUR_SCRIPT.py
```

The full simulation performs about 9.5 million fits, so expect a long run. Lower `sims` for a quick test.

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

## Output

One CSV file per number of averages, with 792,000 rows (792 parameter combinations × 1000 realisations):

| Column | Meaning |
|---|---|
| `Simulation` | Index of the simulated signal |
| `D_true`, `f_true`, `Dp_true` | Parameters used to simulate the signal |
| `D_fit`, `f_fit`, `Dp_fit` | Fitted parameters |

`Dp` is the pseudo-diffusion coefficient D*.

## Credits

The fitting algorithm comes from the [OSIPI TF2.4 IVIM-MRI Code Collection](https://github.com/OSIPI/TF2.4_IVIM-MRI_CodeCollection) (Apache-2.0). Please cite it as described in its `CITATION.cff`.

## License and contact

<!-- TODO: add a LICENSE file and name it here. -->
For contact: Ben Neijndorff, The Netherlands Cancer Institute, Amsterdam, The Netherlands.
b.neijndorff@nki.nl
https://orcid.org/0009-0004-8213-5183

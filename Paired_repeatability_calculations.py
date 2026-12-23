"""
Repeatability analysis of the IVIM simulations.

Splits the simulated fits into test-retest pairs and calculates wSD, RC, wCV
and %RC for D, f and D*, averaged over all parameter combinations, for each
number of signal averages. Run this after the simulation script.
"""

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike


def calculate_var_python(array: ArrayLike) -> float:
    """
    Calculate the sample variance, ignoring NaN values.

    At least two non-NaN values are needed for a meaningful result. One valid
    value gives NaN, while zero valid values give 0.

    :param array: One-dimensional collection of numeric values.
    :return: Unbiased sample variance (denominator n - 1) of the non-NaN values.
    """
    array = np.array(array)
    array = array[~np.isnan(array)]
    return np.sum((array - np.mean(array)) ** 2) / (len(array) - 1)


def calculate_RC_and_RCp_python(array1: ArrayLike, array2: ArrayLike) -> pd.Series:
    """
    Calculate absolute and relative test-retest repeatability metrics.

    The factor 2.77 equals 1.96 * sqrt(2): the 95% limit for the difference
    between two repeated measurements.

    :param array1: Test measurements, one value per test-retest pair.
    :param array2: Retest measurements, in the same order and of the same
        length as ``array1``.
    :return: Series with the following entries:

        - ``wSD``: within-subject standard deviation
        - ``CI_wSD_low``, ``CI_wSD_high``: 95% confidence interval of wSD
        - ``RC``: repeatability coefficient, in the units of the input
        - ``wCV``: within-subject coefficient of variation (%)
        - ``CI_wCV_low``, ``CI_wCV_high``: 95% confidence interval of wCV (%).
          The lower limit is NaN when that of the squared wCV is negative.
        - ``RCp``: relative repeatability coefficient, %RC (%)
    """
    # Rows are test and retest, columns are the individual pairs
    arr: np.ndarray = np.vstack([array1, array2])
    vars_: np.ndarray = np.apply_along_axis(calculate_var_python, 0, arr)

    # Absolute repeatability, with a normal-approximation 95% CI for wSD
    wSD: float = np.sqrt(np.mean(vars_))
    SE_wSD: float = wSD / np.sqrt(2 * len(vars_))
    CI_wSD_low: float = wSD - 1.96 * SE_wSD
    CI_wSD_high: float = wSD + 1.96 * SE_wSD
    RC: float = 2.77 * np.sqrt(np.mean(vars_))

    # Relative repeatability: scale each pair's variance by its squared mean.
    # The CI is calculated on the squared scale and then converted to %.
    means: np.ndarray = np.mean(arr, axis=0)
    wCV_sq: np.ndarray = vars_ / (means ** 2)
    wCV: float = np.sqrt(np.mean(wCV_sq)) * 100
    SE_wCV: float = np.std(wCV_sq, ddof=1) / np.sqrt(len(wCV_sq))  # SE of the squared wCV
    CI_wCV_low: float = np.sqrt(np.mean(wCV_sq) - 1.96 * SE_wCV) * 100
    CI_wCV_high: float = np.sqrt(np.mean(wCV_sq) + 1.96 * SE_wCV) * 100
    RCp: float = 2.77 * np.sqrt(np.mean(wCV_sq)) * 100

    return pd.Series({
        "wSD": wSD, "CI_wSD_low": CI_wSD_low, "CI_wSD_high": CI_wSD_high,
        "RC": RC, "wCV": wCV, "CI_wCV_low": CI_wCV_low, "CI_wCV_high": CI_wCV_high,
        "RCp": RCp
    })


# Mean repeatability metrics, one entry per number of signal averages
mean_RC_D_list: list[pd.Series] = []
mean_RC_f_list: list[pd.Series] = []
mean_RC_Dp_list: list[pd.Series] = []

SNR: int = 15

for averages in range(1, 13):

    # Fill in the file location as a function of the number of averages,
    # so that each iteration loads its own file
    df: pd.DataFrame = pd.read_csv("")

    repeatability_results: list[pd.Series] = []

    # Repeatability metrics, one entry per ground-truth combination
    RC_D_list: list[pd.Series] = []
    RC_f_list: list[pd.Series] = []
    RC_Dp_list: list[pd.Series] = []

    # Each group holds all noise realisations of one (D, f, D*) combination
    grouped = df.groupby(['D_true', 'f_true', 'Dp_true'])

    for (D, f, Dp), group in grouped:

        # Sort to ensure consistent pairing
        group = group.sort_values('Simulation').reset_index(drop=True)

        # Drop the last simulation if the number is odd, as it has no partner
        n: int = len(group)
        if n % 2 != 0:
            group = group.iloc[:-1]
            n -= 1

        # Pair consecutive simulations: rows 0, 2, 4, ... are the test and
        # rows 1, 3, 5, ... the retest measurements
        test: pd.DataFrame = group.iloc[0:n:2].reset_index(drop=True)
        retest: pd.DataFrame = group.iloc[1:n:2].reset_index(drop=True)

        # Calculate the repeatability metrics per IVIM parameter
        RC_D: pd.Series = calculate_RC_and_RCp_python(test['D_fit'], retest['D_fit'])
        RC_f: pd.Series = calculate_RC_and_RCp_python(test['f_fit'], retest['f_fit'])
        RC_Dp: pd.Series = calculate_RC_and_RCp_python(test['Dp_fit'], retest['Dp_fit'])

        # Store the ground-truth values alongside the metrics
        for rc_series in [RC_D, RC_f, RC_Dp]:
            rc_series["D_true"] = D
            rc_series["f_true"] = f
            rc_series["Dp_true"] = Dp

        RC_D_list.append(RC_D)
        RC_f_list.append(RC_f)
        RC_Dp_list.append(RC_Dp)

    RC_D_df: pd.DataFrame = pd.DataFrame(RC_D_list)
    RC_f_df: pd.DataFrame = pd.DataFrame(RC_f_list)
    RC_Dp_df: pd.DataFrame = pd.DataFrame(RC_Dp_list)

    # Average over all ground-truth combinations (NaN values are skipped)
    mean_RC_D: pd.Series = RC_D_df.mean(numeric_only=True)
    mean_RC_f: pd.Series = RC_f_df.mean(numeric_only=True)
    mean_RC_Dp: pd.Series = RC_Dp_df.mean(numeric_only=True)

    mean_RC_D["averages"] = averages
    mean_RC_f["averages"] = averages
    mean_RC_Dp["averages"] = averages

    mean_RC_D_list.append(mean_RC_D)
    mean_RC_f_list.append(mean_RC_f)
    mean_RC_Dp_list.append(mean_RC_Dp)

# Combine into one table per parameter, with one row per number of averages
mean_RC_D_df: pd.DataFrame = pd.DataFrame(mean_RC_D_list)
mean_RC_f_df: pd.DataFrame = pd.DataFrame(mean_RC_f_list)
mean_RC_Dp_df: pd.DataFrame = pd.DataFrame(mean_RC_Dp_list)

output_path: str = ""  # Fill in the output location (.xlsx)

# Write each IVIM parameter to its own sheet
with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
    mean_RC_D_df.to_excel(writer, sheet_name="Mean_RC_D", index=False)
    mean_RC_f_df.to_excel(writer, sheet_name="Mean_RC_f", index=False)
    mean_RC_Dp_df.to_excel(writer, sheet_name="Mean_RC_Dp", index=False)

print(f"Saved results to {output_path}")

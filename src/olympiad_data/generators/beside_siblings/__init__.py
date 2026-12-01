"""Beside-sibling generators (SIB-BESIDE, Spec 02 phase B).

New substages built next to defective old lanes in bands 8, 15, 16, 23,
24-27 and 32; the old stages are never edited (maintainer ruling R1). Each module
cites the trace-family §8 requirement its sibling meets. Importing this package
registers every sibling generator.
"""

from olympiad_data.generators.beside_siblings import combinatorics_15  # noqa: F401 (15.19)
from olympiad_data.generators.beside_siblings import linear_algebra_32  # noqa: F401 (32.13)
from olympiad_data.generators.beside_siblings import number_theory_08  # noqa: F401 (8.8-8.11)
from olympiad_data.generators.beside_siblings import proof_machinery_24_27  # noqa: F401 (24.16, 25.16, 26.15, 26.16, 26.18, 27.16)
from olympiad_data.generators.beside_siblings import number_theory_23  # noqa: F401 (23.13, 23.14, 23.15)
from olympiad_data.generators.beside_siblings import number_theory_16  # noqa: F401 (16.19-16.24)
from olympiad_data.generators.beside_siblings import proof_core_24_26  # noqa: F401 (24.17-24.21, 25.17-25.20, 26.17; SIB-BESIDE-H4)
from olympiad_data.generators.beside_siblings import geometry_09  # noqa: F401 (9.10-9.13)
from olympiad_data.generators.beside_siblings import halfdrop_24_26  # noqa: F401 (24.22-24.24, 26.19, 26.20; HD-B half drops)
from olympiad_data.generators.beside_siblings import halfdrop_hd_a  # noqa: F401 (15.20, 16.25, 25.21, 25.22, 32.14; HD-A half-drop siblings)

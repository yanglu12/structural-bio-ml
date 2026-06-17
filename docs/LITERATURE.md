# Literature

Annotated bibliography for tools integrated in this repository.

## RNA secondary structure

### ViennaRNA Package 2.0
- **Authors:** Lorenz et al.
- **Journal:** *Algorithms for Molecular Biology* (2011)
- **Role in repo:** Thermodynamic minimum free energy (MFE) baseline; partition function and base-pair probabilities via Python API.
- **URL:** https://www.tbi.univie.ac.at/RNA/

### EternaFold
- **Authors:** Wayment-Steele et al.
- **Journal:** *Nature* (2022)
- **Role in repo:** Modern thermodynamic parameters trained via Eterna crowdsourcing; comparison against ViennaRNA.
- **URL:** https://github.com/eternacollective/EternaFold

### MXfold2
- **Authors:** Sato, Kato, Akiyama, Asai
- **Journal:** *Bioinformatics* (2021)
- **Role in repo:** Deep learning base-pair prediction integrated with thermodynamic refinement.
- **URL:** https://github.com/mxfold/mxfold2

### Arnie
- **Authors:** Das Lab (Stanford)
- **Role in repo:** Unified Python API for comparing MFE and base-pair probability backends.
- **URL:** https://github.com/DasLab/arnie

### forgi
- **Authors:** ViennaRNA team
- **Role in repo:** Dot-bracket parsing and 2D structure visualization.
- **URL:** https://github.com/ViennaRNA/forgi

## Protein structure prediction

### ESMFold
- **Authors:** Lin et al. (Meta AI)
- **Journal:** *Science* (2023)
- **Role in repo:** Single-sequence protein folding without MSA databases; primary local/cloud demo method.
- **URL:** https://github.com/facebookresearch/esm

### ColabFold
- **Authors:** Mirdita et al.
- **Journal:** *Nature Methods* (2022)
- **Role in repo:** AlphaFold2-quality folding with MMseqs2 remote MSA server; optional GPU tier.
- **URL:** https://github.com/sokrypton/ColabFold

### AlphaFold2
- **Authors:** Jumper et al.
- **Journal:** *Nature* (2021)
- **Role in repo:** Referenced conceptually; accessed via ColabFold rather than local DB setup.
- **Note:** Weights CC BY 4.0; not reimplemented here.

## Molecular docking

### AutoDock Vina 1.2
- **Authors:** Eberhardt, Santos-Martins, Tillack, Forli
- **Journal:** *Journal of Chemical Information and Modeling* (2021)
- **Role in repo:** CPU-friendly classical docking for showcase workflows.
- **URL:** https://github.com/ccsb-scripps/AutoDock-Vina

### Meeko
- **Authors:** Forli Lab (Scripps)
- **Role in repo:** Receptor and ligand PDBQT preparation for Vina.
- **URL:** https://github.com/forlilab/meeko

### DiffDock
- **Authors:** Corso et al.
- **Journal:** *Nature* (2024)
- **Role in repo:** Optional ML docking tier (Docker recommended).
- **URL:** https://github.com/gcorso/DiffDock

## Benchmark structures used

### Guanine riboswitch aptamer
- **PDB:** 4FE5 (and related aptamer structures)
- **Role:** Reference dot-bracket for RNA F1/MCC evaluation

### Crambin (1CRN)
- **PDB:** 1CRN
- **Role:** Small protein folding benchmark; benzamidine docking target

## Optional extensions (not in v1)

| Tool | Reference | Notes |
|------|-----------|-------|
| trRosettaRNA2 | Yang Lab, 2024 | RNA 3D structure from sequence |
| Boltz-1 | MIT license | Open AF3-class complex prediction |
| SPOT-RNA2 | Singh et al. | Legacy dependencies; skipped in v1 |

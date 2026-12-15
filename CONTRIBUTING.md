# Contributing
Thank you for investing your time in contributing to NuPaQIS!

## Adding a paper 
To suggest a paper, please fill out the [paper submission form](https://forms.gle/LcqXa9XvJXbDN8nJA). Please submit one form per paper.

Before submitting, please:
- Check the repository to make sure the paper isn't already listed
- Make sure the paper is at the intersection of nuclear and particle physics and quantum information science
- Review the category descriptions to choose the best-fitting categories 

### Classifying quantum computing papers

Choose one primary QIS entry by asking what the paper sets out to calculate, learn, design or test. Record the physics application under NuPa. When a paper introduces an algorithm that solves a problem from input to final output, classify it by that problem, even if the authors also give a cost bound. These rules apply to computing papers. Sensing entries are organized by platform.

- **Simulation of Quantum Systems** covers properties of a specified physical model, calculated on a quantum device or a classical computer. For a collision, choose Real-Time Dynamics for the evolution of the wave packets, Matrix Elements and Correlation Functions for a specified amplitude or response, and Quantum Sampling for draws of individual final states. A complete algorithm for evolving a lattice gauge theory belongs under Real-Time Dynamics, even if the paper reports circuits and gate counts without simulating the dynamics. Add Representations and Encodings or Benchmarking and Resource Estimation as a secondary entry when the formulation or the cost comparison is a separate result.
- **Quantum Machine Learning** covers prediction, representation, generation and reinforcement learning from data or feedback. A generator trained on example events belongs under Generative Modeling. A classifier trained to recognize compatible hits belongs under Classification and Regression.
- **Quantum Search, Optimization and Estimation** covers discrete solutions and numerical estimates for a given problem. Use Search and Combinatorial Optimization for matching hits to a template, selecting compatible tracks or partitioning particles into jets. Use Numerical Integration and Statistical Inference for estimating a phase space integral or unfolding a measured distribution.
- **Quantum Computing Methods** covers the design or evaluation of a computational component or system. Examples include a circuit for preparing a wave packet, a gauge-field encoding and a comparison of eigensolvers. The experimental platform or input model can serve as a test of the method.
- Reserve **Cross-Topic Overviews** for reviews and white papers that span several questions without a single focus. File a topical review with the research it covers. A survey that stays within one group belongs under the topic it treats most, so a review of quantum machine learning centered on event classification belongs under Classification and Regression. Keep the bibliographic paper type separate.

A variational quantum eigensolver (VQE) can determine a nuclear binding energy, select tracks or provide the subject of a performance comparison. These papers belong under Equilibrium Properties and Spectra, Search and Combinatorial Optimization, and Benchmarking and Resource Estimation, respectively.

List the primary entry first in `QIS_Categories`. Add a secondary entry only for a separate research result. Separate multiple values with `; `.

Use `QIS_Methods` to record the approach to computation. The field accepts only these five tags:

- `Variational Quantum Algorithms (VQA)` for quantum circuits with trained parameters, including quantum neural networks and generators
- `Tensor Networks` for calculations that represent states or operators as tensor networks, and for circuits built on that structure
- `Quantum Annealing` for problems run on a quantum annealer or formulated for one
- `Analog Quantum Simulation` for controllable quantum systems that evolve under an engineered Hamiltonian
- `Continuous-Variable and Photonic Computing` for information encoded in bosonic modes or photons

Tag every computing paper whose main result relies on one of these approaches. List several tags when they apply, separated by `; `. Leave the field out when none applies. Individual techniques such as error mitigation or amplitude estimation have no tag. Tags are searchable across topics and do not affect the heatmap.

Keep explanations of research goals in `NUPAQIS_CATEGORIES.yaml` and explanations of the tags in [NUPAQIS_METHODS.yaml](NUPAQIS_METHODS.yaml). The check in `.github/scripts/validate_yaml.py` rejects a tag that is missing from that file. The paper lists link each tag to the [QIS Methods notes](README.md#qis-methods).

For a variational calculation of a nuclear binding energy, the QIS fields would read

```yaml
QIS_Categories: Simulation of Quantum Systems - Equilibrium Properties and Spectra
QIS_Methods: Variational Quantum Algorithms (VQA)
```

Submissions are reviewed by the maintainers before being added. Contributors who opt in will be acknowledged in the repository. 

## Other contributions

For any other questions, please email Pamela Pajarillo (pampaja@mit.edu).

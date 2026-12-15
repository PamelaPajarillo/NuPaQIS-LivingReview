# Contributing
Thank you for investing your time in contributing to NuPaQIS!

## Adding a paper 
To suggest a paper, please fill out the [paper submission form](https://forms.gle/LcqXa9XvJXbDN8nJA). Please submit one form per paper.

Before submitting, please:
- Check the repository to make sure the paper isn't already listed
- Make sure the paper is at the intersection of nuclear and particle physics and quantum information science
- Review the category descriptions to choose the best-fitting categories 

### Classifying quantum computing papers

Choose one primary QIS entry by asking what the paper sets out to calculate, learn, design or test. Record the physics application under NuPa. When a paper introduces an algorithm that solves a problem from input to final output, classify it by that problem, even if the authors also give a cost bound.

- **Quantum Simulation** covers properties of a specified physical model. For a collision, choose Real-Time Dynamics for the evolution of the wave packets, Matrix Elements and Correlation Functions for a specified amplitude or response, and Quantum Sampling for draws of individual final states.
- **Quantum Machine Learning** covers prediction, representation, generation and reinforcement learning from data or feedback. A generator trained on example events belongs under Generative Modeling. A classifier trained to recognize compatible hits belongs under Classification and Regression.
- **Quantum Search, Optimization and Estimation** covers discrete solutions and numerical estimates for a given problem. Use Search and Combinatorial Optimization for matching hits to a template, selecting compatible tracks or partitioning particles into jets. Use Numerical Integration and Statistical Inference for estimating a phase space integral or unfolding a measured distribution.
- **Quantum Computing Methods** covers the design or evaluation of a computational component or system. Examples include a circuit for preparing a wave packet, a gauge-field encoding and a comparison of eigensolvers. The experimental platform or input model can serve as a test of the method.
- Reserve **Cross-Topic Overviews** for reviews and white papers that span several questions without a single focus. File a topical review with the research it covers. Keep the bibliographic paper type separate.

A variational quantum eigensolver (VQE) can determine a nuclear binding energy, select tracks or provide the subject of a performance comparison. These papers belong under Equilibrium Properties and Spectra, Search and Combinatorial Optimization, and Benchmarking and Resource Estimation, respectively.

List the primary entry first in `QIS_Categories`. Add a secondary entry only for a separate research result. Record techniques in the optional `QIS_Methods` field. Reuse existing names such as `Tensor Networks`, `Quantum Annealing` and `Amplitude Estimation`. Separate multiple values with `; ` in both fields. Methods are searchable across topics and do not affect the heatmap.

Keep explanations of research goals in `NUPAQIS_CATEGORIES.yaml`. For a technique used across topics, add its explanation and references to [NUPAQIS_METHODS.yaml](NUPAQIS_METHODS.yaml) under the exact tag name. The paper lists link these tags to the [QIS Methods notes](README.md#qis-methods).

For a variational calculation of a nuclear binding energy, the QIS fields would read

```yaml
QIS_Categories: Quantum Simulation - Equilibrium Properties and Spectra
QIS_Methods: Variational Quantum Algorithms (VQA)
```

Submissions are reviewed by the maintainers before being added. Contributors who opt in will be acknowledged in the repository. 

## Other contributions

For any other questions, please email Pamela Pajarillo (pampaja@mit.edu).

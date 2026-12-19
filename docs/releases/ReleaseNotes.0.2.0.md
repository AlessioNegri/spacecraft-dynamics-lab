# 🛰️ SpacecraftDynamicsLab v0.2.0

This release expands the desktop application and scientific engine with three-body dynamics, low-thrust maneuver analysis, relative-motion tools, environment models, and additional orbit-analysis workflows.

## ✨ Features

### Circular Restricted Three-Body Problem

- Added a Circular Restricted Three-Body Problem (CR3BP) page with simulation near a Lagrange point
- Added linearized simulations around L1 through L5 libration points
- Added orbit parameter evaluation for CR3BP systems
- Added Zero Velocity Curves visualization
- Added Earth-Moon and other supported primary-body configurations

### Orbital Maneuvers

- Added non-impulsive maneuver calculations
- Added Coplanar Circle-to-Circle transfer analysis
- Added Inclination Change and Inclined Circular Orbits calculations
- Added tools-menu dialogs for non-impulsive maneuvers
- Added Super-Synchronous Transfer analysis
- Expanded the underlying SpaceLab maneuver algorithms

### Relative Motion and Rendezvous

- Expanded the SpaceLab relative-motion algorithms
- Added a Rendezvous and Docking workflow in the Relative Motion Tools menu
- Added support for close-proximity and terminal approach calculations

### Orbit Representation and Determination

- Added conversion between Keplerian and Equinoctial Orbital Elements
- Expanded Cartesian-to-orbit-parameters output
- Added a Vector Representations dialog for multiple reference frames
- Added the Herrick-Gibbs orbit determination method
- Updated the Lagrange coefficients implementation

### Interplanetary Trajectories

- Added non-approximated Sphere of Influence calculations
- Added a Non-Hohmann Transfer dialog
- Added new patched-conics and flyby scheme algorithms
- Expanded flyby and arrival-trajectory analysis

### Ground Visualization and Environment

- Added ground-track visualization with horizon footprint
- Added instantaneous access-area visualization
- Added atmospheric density and environment models
- Added CIRA72 atmospheric-model support

### Orbital Perturbations

- Expanded the SpaceLab Orbital Perturbations algorithms
- Added Frozen Orbit and Frozen Sun-Synchronous Orbit tools
- Added Commensurate Orbit analysis
- Added GPS and GEO longitudinal-drift calculations
- Added Drag Orbit Times analysis
- Added CIRA72 atmospheric perturbation support

### Application and User Interface

- Added a References dialog to the Help menu
- Added a GitHub Issues dialog to the Help menu
- Added this What's New dialog to the Help menu
- Added more than 100 spacecraft models to the spacecraft library

## 🐍 SpaceLab Python Library

The **SpaceLab** (`space-laboratory`) Python library is the computational engine behind the scientific workflows in SpacecraftDynamicsLab.

SpaceLab v0.2.0 includes:

- Two-body and circular restricted three-body orbit models
- Impulsive and continuous-thrust maneuver calculations
- Relative motion and proximity operations
- Coordinate-frame and orbital-element representations
- Preliminary orbit determination
- Interplanetary transfer and patched-conics analysis
- Atmospheric, gravitational, shadow, and environment models
- Orbital perturbation propagation with Cowell, Encke, and Gauss methods
- Unit-aware quantities through Astropy
- Numerical computations through NumPy and SciPy

The library is available from the official Python Package Index:

➡️ [SpaceLab on PyPI](https://pypi.org/project/space-laboratory/)

Install it with:

```bash
pip install space-laboratory
```

## ⚠️ Disclaimer

This software is intended for educational and research purposes only. It must not be used for
real spacecraft operations, mission planning, navigation, or any safety-critical decision-making.

## 📦 Notes

This release includes compiled binaries for Windows.

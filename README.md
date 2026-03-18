# Mining Mayhem – Gazebo Field Simulation

A randomised Gazebo Harmonic simulation of the **Mining Mayhem** game field, including game pieces (Geodinium & Nebulite) and a static robot model.

---

## Prerequisites

- [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or Miniforge (Apple Silicon recommended)
- macOS (Apple Silicon or Intel)

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/nikasdfaf/gazebo_field.git
cd gazebo_field
```

### 2. Create the conda environment

```bash
conda env create -f environment.yml
conda activate ros_env
```

This installs ROS 2 Jazzy, Gazebo Harmonic, and all required tools via [RoboStack](https://robostack.github.io/).

---

## Running the simulation

### 1. Generate the world file

```bash
python3 generate_world.py
```

This creates `field.sdf` with randomised game piece positions. Run it again before each simulation for a new layout.

### 2. Launch Gazebo

```bash
export GZ_IP=127.0.0.1   # required on open/public WiFi networks
gz sim field.sdf
```

> **Note:** `GZ_IP=127.0.0.1` prevents multicast errors when your machine is on a network that blocks UDP multicast. You can add it to your `~/.zshrc` to set it permanently.

---

## Field layout

| Zone | X range | Y range |
|------|---------|---------|
| Open (left) | −1.10 → 0.35 m | ±0.45 m |
| Cave (right) | 0.65 → 1.10 m | ±0.45 m |

Game pieces per run:

| Piece | Cave | Open | Total |
|-------|------|------|-------|
| Geodinium | 12 | 6 | 18 |
| Nebulite | 8 | 8 | 16 |

---

## Project structure

```
gazebo_field/
├── generate_world.py   # generates field.sdf (run before each sim)
├── environment.yml     # conda environment (ROS 2 Jazzy + Gazebo Harmonic)
├── meshes/
│   ├── field.gltf      # game field mesh
│   ├── Geodiniumv2.gltf
│   ├── nebulite.gltf
│   └── bot.STL         # robot mesh
└── field.sdf           # generated — not tracked in git
```

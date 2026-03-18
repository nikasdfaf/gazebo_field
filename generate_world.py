#!/usr/bin/env python3
"""
Generates field.sdf with randomized game piece positions.
Run this before each simulation to get a new random layout.

Pieces:
  - 12 Geodinium inside cave,  6 Geodinium outside cave
  -  8 Nebulite  inside cave,  8 Nebulite  outside cave
"""

import os
import random
import math

# Mesh directory — derived from this script's location, works on any machine/clone
MESH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meshes")

# ── Piece physical properties ─────────────────────────────────────────────────
NEBULITE_MASS   = 0.025135   # kg
GEODINIUM_MASS  = 0.048365   # kg
NEBULITE_RADIUS = 0.01675    # m  (from GLTF bounding box)
GEODINIUM_RADIUS = 0.01673   # m  (from Geodiniumv2.gltf bounding box)

def sphere_inertia(mass, radius):
    i = 2.0 / 5.0 * mass * radius ** 2
    return i

# ── Zone definitions (x_min, x_max, y_min, y_max) ────────────────────────────
# Field is 96" wide (X: -1.22 to 1.22m) × 48" deep (Y: -0.61 to 0.61m), Z=up.
# Cave is on the RIGHT side (+X), taking ~26.25" (≈0.667m) of the 96" width.
# The cave opening begins at x ≈ 0.43m (96/2 - 69.75 inches converted).
CAVE_ZONE  = ( 0.65, 1.10, -0.45, 0.45)   # inside cave  (right side, +X)
OPEN_ZONE  = (-1.10, 0.35, -0.45, 0.45)   # outside cave (left side,  -X)

SPAWN_Z = 0.05   # drop height above floor — pieces fall and settle via gravity

# ── Piece counts ──────────────────────────────────────────────────────────────
COUNTS = {
    "geodinium": {"cave": 12, "open": 6},
    "nebulite":  {"cave":  8, "open": 8},
}


def random_positions(zone, n, radius, min_separation=None):
    """Generate n non-overlapping random (x, y) positions within zone."""
    if min_separation is None:
        min_separation = radius * 2.5
    x_min, x_max, y_min, y_max = zone
    positions = []
    attempts = 0
    while len(positions) < n and attempts < 10000:
        attempts += 1
        x = random.uniform(x_min + radius, x_max - radius)
        y = random.uniform(y_min + radius, y_max - radius)
        # Check separation from existing pieces
        ok = all(math.hypot(x - px, y - py) >= min_separation
                 for px, py in positions)
        if ok:
            positions.append((x, y))
    if len(positions) < n:
        print(f"Warning: only placed {len(positions)}/{n} pieces in zone {zone}")
    return positions


def piece_sdf(name, mesh_file, mass, radius, x, y, z, visual_z_offset=0.0):
    ixx = sphere_inertia(mass, radius)
    visual_pose = f"<pose>0 0 {-visual_z_offset:.5f} 0 0 0</pose>\n          " if visual_z_offset else ""
    return f"""
    <model name="{name}">
      <static>false</static>
      <pose>{x:.4f} {y:.4f} {z:.4f} 0 0 0</pose>
      <link name="link">
        <inertial>
          <mass>{mass}</mass>
          <inertia>
            <ixx>{ixx:.8f}</ixx><ixy>0</ixy><ixz>0</ixz>
            <iyy>{ixx:.8f}</iyy><iyz>0</iyz>
            <izz>{ixx:.8f}</izz>
          </inertia>
        </inertial>
        <visual name="visual">
          {visual_pose}<geometry>
            <mesh>
              <uri>file://{MESH_DIR}/{mesh_file}</uri>
            </mesh>
          </geometry>
        </visual>
        <collision name="collision">
          <geometry>
            <sphere><radius>{radius}</radius></sphere>
          </geometry>
          <surface>
            <friction>
              <ode><mu>0.6</mu><mu2>0.6</mu2></ode>
            </friction>
          </surface>
        </collision>
      </link>
    </model>"""


def robot_sdf(x=0.0, y=0.0):
    """Static robot model. Switch <static> to false and add joints when ready to drive.
    STL is Y-axis-up, so a roll of +pi/2 is applied to make local Y point world-Z-up.
    After rotation: local Y -> world Z, local Z -> world -Y.
    """
    mass = 5.5          # kg — midpoint of 4–7 kg range
    # STL bounding box extents in metres (local frame, pre-rotation)
    w = 0.2587          # X extent
    d = 0.3128          # Y extent  (becomes world height after rotation)
    h = 0.2853          # Z extent
    ixx = (1/12) * mass * (d**2 + h**2)
    iyy = (1/12) * mass * (w**2 + h**2)
    izz = (1/12) * mass * (w**2 + d**2)
    # Collision box centre in local (pre-rotation) frame
    cx, cy, cz = 0.13056, 0.15945, 0.14385
    # roll=pi/2 maps local Y_min -> world Z_min; Y_min = 0.00303 m
    z = 0.0127 - 0.00303  # foam tile surface minus local Y_min
    roll = math.pi / 2
    return f"""
    <model name="robot">
      <static>true</static>
      <pose>{x} {y} {z:.5f} {roll:.5f} 0 0</pose>
      <link name="chassis">
        <inertial>
          <mass>{mass}</mass>
          <inertia>
            <ixx>{ixx:.6f}</ixx><ixy>0</ixy><ixz>0</ixz>
            <iyy>{iyy:.6f}</iyy><iyz>0</iyz>
            <izz>{izz:.6f}</izz>
          </inertia>
        </inertial>
        <visual name="visual">
          <geometry>
            <mesh>
              <uri>file://{MESH_DIR}/bot.STL</uri>
              <scale>0.001 0.001 0.001</scale>
            </mesh>
          </geometry>
          <material>
            <ambient>0.8 0.8 0.8 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
            <specular>0.3 0.3 0.3 1</specular>
          </material>
        </visual>
        <collision name="collision">
          <pose>{cx:.5f} {cy:.5f} {cz:.5f} 0 0 0</pose>
          <geometry>
            <box><size>{w:.4f} {d:.4f} {h:.4f}</size></box>
          </geometry>
          <surface>
            <friction><ode><mu>0.8</mu><mu2>0.8</mu2></ode></friction>
          </surface>
        </collision>
      </link>
    </model>"""


def generate():
    random.seed()  # different layout every run

    pieces_sdf = []
    idx = 0

    for piece_type, counts in COUNTS.items():
        if piece_type == "geodinium":
            mesh_file = "Geodiniumv2.gltf"
            mass, radius = GEODINIUM_MASS, GEODINIUM_RADIUS
            # Geodiniumv2 mesh Y-center is +0.00339m off origin → shift visual down
            visual_z_offset = 0.00339
        else:
            mesh_file = "nebulite.gltf"
            mass, radius = NEBULITE_MASS, NEBULITE_RADIUS
            visual_z_offset = -0.0127

        for zone_name, zone in [("cave", CAVE_ZONE), ("open", OPEN_ZONE)]:
            n = counts[zone_name]
            positions = random_positions(zone, n, radius)
            for (x, y) in positions:
                name = f"{piece_type}_{zone_name}_{idx}"
                pieces_sdf.append(piece_sdf(name, mesh_file, mass, radius, x, y, SPAWN_Z, visual_z_offset))
                idx += 1

    # Starting zone tape boundaries (blueprint measurements):
    #   Left tape left-edge:  24.25" from left wall  → inner edge at 25.25"
    #   Right tape right-edge: 54.75" from right wall → inner edge at 96-55.75 = 40.25" from left
    #   Zone centre X: (25.25 + 40.25) / 2 = 32.75" from left wall
    #   SDF X = -1.2192 + 32.75*0.0254 = -0.387m
    # Field is 47" wide (Y: ±0.597m). Y position is approximate — adjust after visual check.
    pieces_sdf.append(robot_sdf(x=-0.522, y=-0.283))
    pieces_block = "\n".join(pieces_sdf)

    sdf = f"""<?xml version="1.0"?>
<sdf version="1.9">
  <world name="field_world">

    <plugin filename="gz-sim-physics-system"
            name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-scene-broadcaster-system"
            name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-user-commands-system"
            name="gz::sim::systems::UserCommands"/>

    <gravity>0 0 -9.81</gravity>

    <light name="sun" type="directional">
      <pose>0 0 20 0 0 0</pose>
      <diffuse>1 1 1 1</diffuse>
      <specular>0.3 0.3 0.3 1</specular>
      <direction>-0.5 0.5 -1</direction>
      <cast_shadows>true</cast_shadows>
    </light>

    <light name="sun2" type="directional">
      <pose>0 0 20 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.1 0.1 0.1 1</specular>
      <direction>0.5 -0.5 -1</direction>
      <cast_shadows>false</cast_shadows>
    </light>

    <model name="game_field">
      <static>true</static>
      <pose>0 0 0 0 0 0</pose>
      <link name="field_link">
        <visual name="visual">
          <geometry>
            <mesh>
              <uri>file://{MESH_DIR}/field.gltf</uri>
              <scale>1 1 1</scale>
            </mesh>
          </geometry>
        </visual>
        <!-- DARTSim cannot use mesh collision from SDF; use a box for the floor -->
        <collision name="floor_collision">
          <!-- thick slab: top face at Z=0.0127m (foam tile surface), extends 0.20m down -->
          <pose>0 0 -0.0873 0 0 0</pose>
          <geometry>
            <box><size>2.50 1.30 0.20</size></box>
          </geometry>
          <surface>
            <friction>
              <ode><mu>0.6</mu><mu2>0.6</mu2></ode>
            </friction>
          </surface>
        </collision>
      </link>
    </model>
{pieces_block}

  </world>
</sdf>
"""

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "field.sdf")
    with open(out, "w") as f:
        f.write(sdf)
    print(f"Written {out} with {idx} game pieces.")


if __name__ == "__main__":
    generate()

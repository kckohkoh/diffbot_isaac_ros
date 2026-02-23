#!/usr/bin/env python3
"""Generate USD robot model diagram - physical layout + USD hierarchy."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, Arc, FancyArrowPatch
from matplotlib import font_manager as fm
import numpy as np

# ── Korean font setup ──
_ko_font_path = None
for fp in fm.findSystemFonts():
    if 'NotoSansCJK-Regular' in fp:
        _ko_font_path = fp
        break
if _ko_font_path is None:
    for fp in fm.findSystemFonts():
        if 'NotoSansCJK' in fp:
            _ko_font_path = fp
            break
if _ko_font_path:
    fm.fontManager.addfont(_ko_font_path)
    prop = fm.FontProperties(fname=_ko_font_path)
    plt.rcParams['font.family'] = prop.get_name()
    plt.rcParams['font.sans-serif'] = [prop.get_name()] + plt.rcParams.get('font.sans-serif', [])

# ── Colors ──
BG = '#0d1117'
C_BODY = '#3a86ff'
C_WHEEL = '#2d2d2d'
C_WHEEL_EDGE = '#6c757d'
C_CASTER = '#adb5bd'
C_SENSOR_LIDAR = '#06d6a0'
C_SENSOR_CAM = '#e76f51'
C_SENSOR_IMU = '#ffd166'
C_JOINT = '#ff006e'
C_DIM = '#8ecae6'
C_TEXT = '#f8f9fa'
C_GRID = '#1a1f2e'
C_USD_BG = '#16213e'
C_USD_NODE = '#0f3460'
C_USD_JOINT = '#7b2cbf'
C_USD_SENSOR = '#b07d1e'

fig = plt.figure(figsize=(20, 24))
fig.patch.set_facecolor(BG)

# ═══════════════════════════════════════
# Top: Robot Physical Layout - Top View
# ═══════════════════════════════════════
ax1 = fig.add_axes([0.02, 0.52, 0.48, 0.46])
ax1.set_xlim(-0.20, 0.20)
ax1.set_ylim(-0.18, 0.22)
ax1.set_aspect('equal')
ax1.set_facecolor('#0f1419')
ax1.set_title('Top View (위에서 본 모습)', fontsize=14, color='#4cc9f0',
              fontweight='bold', pad=12)

# Grid
for g in np.arange(-0.20, 0.21, 0.05):
    ax1.axhline(g, color=C_GRID, lw=0.3, zorder=0)
    ax1.axvline(g, color=C_GRID, lw=0.3, zorder=0)

# Body (top view - rectangle)
body_l, body_w = 0.20, 0.15
body = FancyBboxPatch((-body_l/2, -body_w/2), body_l, body_w,
                       boxstyle="round,pad=0.005",
                       facecolor=C_BODY, edgecolor='#5e9fff',
                       linewidth=2, alpha=0.7, zorder=2)
ax1.add_patch(body)
ax1.text(0, 0, 'body\n200x150x80mm\n2.0kg', ha='center', va='center',
         fontsize=8, color=C_TEXT, fontweight='bold', zorder=3)

# Forward arrow
ax1.annotate('', xy=(0.13, 0), xytext=(0.08, 0),
             arrowprops=dict(arrowstyle='->', color='#ff006e', lw=2), zorder=5)
ax1.text(0.14, 0, 'Front', fontsize=7, color='#ff006e', va='center', zorder=5)

# Left wheel (top view - thin rectangle)
wh_r, wh_w = 0.04, 0.02
half_base = 0.16 / 2  # wheel_base / 2

# Left wheel
lw_rect = FancyBboxPatch((-wh_r, half_base - wh_w/2), wh_r*2, wh_w,
                          boxstyle="round,pad=0.002",
                          facecolor=C_WHEEL, edgecolor=C_WHEEL_EDGE,
                          linewidth=1.5, zorder=3)
ax1.add_patch(lw_rect)
ax1.text(0, half_base + 0.015, 'left_wheel', ha='center', va='center',
         fontsize=6.5, color='#90e0ef', zorder=4)

# Right wheel
rw_rect = FancyBboxPatch((-wh_r, -half_base - wh_w/2), wh_r*2, wh_w,
                          boxstyle="round,pad=0.002",
                          facecolor=C_WHEEL, edgecolor=C_WHEEL_EDGE,
                          linewidth=1.5, zorder=3)
ax1.add_patch(rw_rect)
ax1.text(0, -half_base - 0.015, 'right_wheel', ha='center', va='center',
         fontsize=6.5, color='#90e0ef', zorder=4)

# Caster ball
caster_x = -0.08
caster = Circle((caster_x, 0), 0.015, facecolor=C_CASTER,
                edgecolor='#dee2e6', linewidth=1, zorder=3)
ax1.add_patch(caster)
ax1.text(caster_x, -0.03, 'caster', ha='center', va='center',
         fontsize=6.5, color='#ced4da', zorder=4)

# Sensors
# Lidar
lidar_x, lidar_y = 0.08, 0.0
lidar = Circle((lidar_x, lidar_y), 0.012, facecolor=C_SENSOR_LIDAR,
               edgecolor='#04b890', linewidth=1.5, zorder=4)
ax1.add_patch(lidar)
ax1.text(lidar_x, lidar_y + 0.022, 'RTX Lidar', ha='center', va='center',
         fontsize=6, color=C_SENSOR_LIDAR, fontweight='bold', zorder=5)
# Lidar FOV arc
angles = np.linspace(0, 2*np.pi, 60)
for a in angles[::3]:
    ax1.plot([lidar_x, lidar_x + 0.08*np.cos(a)],
             [lidar_y, lidar_y + 0.08*np.sin(a)],
             color=C_SENSOR_LIDAR, alpha=0.15, lw=0.5, zorder=1)

# Camera
cam_x, cam_y = 0.09, 0.0
ax1.annotate('', xy=(0.12, 0.03), xytext=(cam_x, cam_y),
             arrowprops=dict(arrowstyle='->', color=C_SENSOR_CAM, lw=1, ls='--'), zorder=4)
ax1.annotate('', xy=(0.12, -0.03), xytext=(cam_x, cam_y),
             arrowprops=dict(arrowstyle='->', color=C_SENSOR_CAM, lw=1, ls='--'), zorder=4)
ax1.text(0.09, -0.035, 'RGBD Camera', ha='center', va='center',
         fontsize=6, color=C_SENSOR_CAM, fontweight='bold', zorder=5)

# IMU
imu_marker = FancyBboxPatch((-0.008, -0.008), 0.016, 0.016,
                             boxstyle="round,pad=0.002",
                             facecolor=C_SENSOR_IMU, edgecolor='#d4a017',
                             linewidth=1, alpha=0.8, zorder=4)
ax1.add_patch(imu_marker)
ax1.text(0, 0.02, 'IMU', ha='center', va='center',
         fontsize=5.5, color=C_SENSOR_IMU, fontweight='bold', zorder=5)

# Dimension lines
def draw_dim(ax, x1, y1, x2, y2, label, offset=0.01, fontsize=6):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='<->', color=C_DIM, lw=1))
    mx, my = (x1+x2)/2, (y1+y2)/2
    ax.text(mx, my + offset, label, ha='center', va='center',
            fontsize=fontsize, color=C_DIM, fontweight='bold',
            bbox=dict(facecolor=BG, edgecolor='none', alpha=0.8, pad=1))

# wheel_base dimension
draw_dim(ax1, -0.15, -half_base, -0.15, half_base, f'wheel_base\n{0.16*1000:.0f}mm', offset=0.0)
# body length dimension
draw_dim(ax1, -body_l/2, 0.12, body_l/2, 0.12, f'body_length {body_l*1000:.0f}mm')

# Axis labels
ax1.set_xlabel('X (forward) [m]', fontsize=8, color='#6c757d')
ax1.set_ylabel('Y (left) [m]', fontsize=8, color='#6c757d')
ax1.tick_params(colors='#495057', labelsize=6)
for spine in ax1.spines.values():
    spine.set_color('#2d333b')

# ═══════════════════════════════════════
# Top-Right: Side View
# ═══════════════════════════════════════
ax2 = fig.add_axes([0.52, 0.52, 0.46, 0.46])
ax2.set_xlim(-0.18, 0.18)
ax2.set_ylim(-0.03, 0.20)
ax2.set_aspect('equal')
ax2.set_facecolor('#0f1419')
ax2.set_title('Side View (옆에서 본 모습)', fontsize=14, color='#4cc9f0',
              fontweight='bold', pad=12)

# Grid
for g in np.arange(-0.20, 0.25, 0.05):
    ax2.axhline(g, color=C_GRID, lw=0.3, zorder=0)
    ax2.axvline(g, color=C_GRID, lw=0.3, zorder=0)

# Ground plane
ax2.axhline(0, color='#495057', lw=2, zorder=1)
ax2.text(0.15, -0.01, 'Ground', fontsize=7, color='#495057', ha='right', zorder=1)

# Wheel (side view - circle)
wheel_center_z = wh_r  # wheel radius = center height
wheel_circle = Circle((0, wheel_center_z), wh_r, facecolor=C_WHEEL,
                       edgecolor=C_WHEEL_EDGE, linewidth=2, zorder=3)
ax2.add_patch(wheel_circle)
# Wheel hub
hub = Circle((0, wheel_center_z), 0.008, facecolor='#495057',
             edgecolor='#6c757d', linewidth=1, zorder=4)
ax2.add_patch(hub)
ax2.text(0, wheel_center_z, '+', ha='center', va='center',
         fontsize=8, color='#adb5bd', zorder=5)
ax2.text(0.05, wheel_center_z, f'wheel\nR={wh_r*1000:.0f}mm', ha='left', va='center',
         fontsize=6.5, color='#90e0ef', zorder=5)

# Body (side view - rectangle sitting on wheels)
body_h = 0.08
body_bottom_z = wheel_center_z - body_h/4  # body sits slightly below wheel center
body_side = FancyBboxPatch((-body_l/2, body_bottom_z), body_l, body_h,
                            boxstyle="round,pad=0.003",
                            facecolor=C_BODY, edgecolor='#5e9fff',
                            linewidth=2, alpha=0.7, zorder=2)
ax2.add_patch(body_side)
ax2.text(0, body_bottom_z + body_h/2, 'body\n80mm height', ha='center', va='center',
         fontsize=7, color=C_TEXT, fontweight='bold', zorder=3)

# Caster (side view)
caster_z = 0.015  # caster radius
caster_side = Circle((caster_x, caster_z), 0.015, facecolor=C_CASTER,
                      edgecolor='#dee2e6', linewidth=1, zorder=3)
ax2.add_patch(caster_side)
ax2.text(caster_x, -0.015, 'caster\nR=15mm', ha='center', va='top',
         fontsize=6, color='#ced4da', zorder=4)

# Lidar on top
lidar_z = body_bottom_z + body_h + 0.02
lidar_side = Circle((lidar_x, lidar_z), 0.012, facecolor=C_SENSOR_LIDAR,
                     edgecolor='#04b890', linewidth=1.5, zorder=4)
ax2.add_patch(lidar_side)
# Lidar mount stick
ax2.plot([lidar_x, lidar_x], [body_bottom_z + body_h, lidar_z - 0.012],
         color='#6c757d', lw=1.5, zorder=3)
ax2.text(lidar_x + 0.015, lidar_z, 'RTX Lidar\n(2D, 360°)', ha='left', va='center',
         fontsize=6.5, color=C_SENSOR_LIDAR, fontweight='bold', zorder=5)
# Lidar rays
for angle_deg in range(0, 360, 20):
    a = np.radians(angle_deg)
    ax2.plot([lidar_x, lidar_x + 0.06*np.cos(a)],
             [lidar_z, lidar_z + 0.06*np.sin(a)],
             color=C_SENSOR_LIDAR, alpha=0.12, lw=0.5, zorder=1)

# Camera at front
cam_z = body_bottom_z + body_h * 0.7
cam_rect = FancyBboxPatch((0.085, cam_z - 0.008), 0.012, 0.016,
                           boxstyle="round,pad=0.001",
                           facecolor=C_SENSOR_CAM, edgecolor='#c85a3e',
                           linewidth=1, zorder=4)
ax2.add_patch(cam_rect)
ax2.text(0.1, cam_z + 0.02, 'RGBD\nCamera', ha='center', va='bottom',
         fontsize=6, color=C_SENSOR_CAM, fontweight='bold', zorder=5)
# Camera FOV
ax2.plot([0.097, 0.15], [cam_z, cam_z + 0.04], color=C_SENSOR_CAM, alpha=0.3, lw=1, ls='--')
ax2.plot([0.097, 0.15], [cam_z, cam_z - 0.04], color=C_SENSOR_CAM, alpha=0.3, lw=1, ls='--')

# IMU inside body
imu_side = FancyBboxPatch((-0.008, body_bottom_z + body_h*0.3), 0.016, 0.016,
                           boxstyle="round,pad=0.001",
                           facecolor=C_SENSOR_IMU, edgecolor='#d4a017',
                           linewidth=1, alpha=0.8, zorder=4)
ax2.add_patch(imu_side)
ax2.text(-0.03, body_bottom_z + body_h*0.38, 'IMU', ha='center', va='center',
         fontsize=6, color=C_SENSOR_IMU, fontweight='bold', zorder=5)

# Joint indicators
# Wheel joint
joint_color = C_JOINT
ax2.annotate('RevoluteJoint\n(axis: Y, velocity drive)',
             xy=(0, wheel_center_z), xytext=(-0.10, 0.14),
             fontsize=6.5, color=joint_color, fontweight='bold',
             arrowprops=dict(arrowstyle='->', color=joint_color, lw=1.5),
             zorder=5)

# Caster joint
ax2.annotate('SphericalJoint\n(low friction)',
             xy=(caster_x, caster_z + 0.015), xytext=(-0.14, 0.09),
             fontsize=6.5, color=joint_color,
             arrowprops=dict(arrowstyle='->', color=joint_color, lw=1.5),
             zorder=5)

# Dimensions
draw_dim(ax2, 0.06, 0, 0.06, wheel_center_z, f'R={wh_r*1000:.0f}mm', offset=0.005)
draw_dim(ax2, -0.12, body_bottom_z, -0.12, body_bottom_z + body_h,
         f'{body_h*1000:.0f}mm', offset=0.0)

ax2.set_xlabel('X (forward) [m]', fontsize=8, color='#6c757d')
ax2.set_ylabel('Z (up) [m]', fontsize=8, color='#6c757d')
ax2.tick_params(colors='#495057', labelsize=6)
for spine in ax2.spines.values():
    spine.set_color('#2d333b')

# ═══════════════════════════════════════
# Bottom: USD Hierarchy Tree
# ═══════════════════════════════════════
ax3 = fig.add_axes([0.03, 0.02, 0.94, 0.46])
ax3.set_xlim(-0.5, 16.5)
ax3.set_ylim(-0.5, 13)
ax3.set_aspect('equal')
ax3.axis('off')
ax3.set_facecolor(BG)

ax3.text(8.0, 12.5, 'USD Hierarchy  (/World/DiffBot)', fontsize=16,
         ha='center', va='center', color='#4cc9f0', fontweight='bold')

def draw_usd_node(ax, x, y, label, sublabel='', color=C_USD_NODE, w=2.8, h=0.7):
    box = FancyBboxPatch((x - w/2, y - h/2), w, h,
                          boxstyle="round,pad=0.03",
                          facecolor=color, edgecolor='#4361ee',
                          linewidth=1.2, alpha=0.9, zorder=2)
    ax.add_patch(box)
    if sublabel:
        ax.text(x, y + 0.1, label, ha='center', va='center',
                fontsize=8, color=C_TEXT, fontweight='bold', zorder=3)
        ax.text(x, y - 0.15, sublabel, ha='center', va='center',
                fontsize=6.5, color='#adb5bd', zorder=3)
    else:
        ax.text(x, y, label, ha='center', va='center',
                fontsize=8, color=C_TEXT, fontweight='bold', zorder=3)

def draw_tree_line(ax, x1, y1, x2, y2, color='#4361ee'):
    ax.plot([x1, x1, x2], [y1, y2, y2], color=color, lw=1.2, zorder=1)

# Root
draw_usd_node(ax3, 8.0, 11.5, '/World/DiffBot', 'Xform + ArticulationRootAPI', w=3.5)

# Level 1: body, left_wheel, right_wheel, caster_ball
nodes_l1 = [
    (2.5, 9.5, '/body', 'Cube + RigidBody\n+ CollisionAPI + MassAPI', C_USD_NODE),
    (8.0, 9.5, '/left_wheel', 'Cylinder + RigidBody\n+ CollisionAPI', C_USD_NODE),
    (11.5, 9.5, '/right_wheel', 'Cylinder + RigidBody\n+ CollisionAPI', C_USD_NODE),
    (15.0, 9.5, '/caster_ball', 'Sphere + RigidBody\n+ CollisionAPI', C_USD_NODE),
]

for (nx, ny, lbl, sub, clr) in nodes_l1:
    draw_usd_node(ax3, nx, ny, lbl, sub, clr, w=3.0, h=0.9)
    draw_tree_line(ax3, 8.0, 11.1, nx, ny + 0.45)

# Level 2: Joints (under body)
joints = [
    (1.0, 7.3, 'left_wheel_joint', 'RevoluteJoint\naxis=Y, velocity drive\nstiffness=0, damping=1e4'),
    (4.5, 7.3, 'right_wheel_joint', 'RevoluteJoint\naxis=Y, velocity drive\nstiffness=0, damping=1e4'),
    (7.5, 7.3, 'caster_ball_joint', 'SphericalJoint\nlow friction'),
]

for (jx, jy, jlbl, jsub) in joints:
    draw_usd_node(ax3, jx, jy, jlbl, jsub, C_USD_JOINT, w=3.2, h=1.1)
    draw_tree_line(ax3, 2.5, 9.05, jx, jy + 0.55, color='#9b5de5')

# Joint connection labels
ax3.annotate('body0 → body1', xy=(8.0, 8.3), xytext=(6.0, 8.5),
             fontsize=6, color='#c77dff', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#c77dff', lw=1, ls='--'))

# Level 2: Sensor mounts (under body)
sensors = [
    (10.5, 7.0, 'lidar_mount', 'Xform', C_USD_SENSOR),
    (13.0, 7.0, 'camera_mount', 'Xform', C_USD_SENSOR),
    (15.5, 7.0, 'imu_sensor', 'IsaacImuSensor', C_USD_SENSOR),
]

for (sx, sy, slbl, ssub, sclr) in sensors:
    draw_usd_node(ax3, sx, sy, slbl, ssub, sclr, w=2.5, h=0.8)
    draw_tree_line(ax3, 2.5, 9.05, sx, sy + 0.4, color='#e9c46a')

# Level 3: Sensor prims
sensor_prims = [
    (10.5, 5.3, 'Lidar', 'IsaacRtxLidarSensorAPI\n360° FOV, 2D mode\n0.1-12m range'),
    (13.0, 5.3, 'Camera', 'UsdGeom.Camera\n640x480 RGBD\n30Hz'),
]

for (spx, spy, splbl, spsub) in sensor_prims:
    draw_usd_node(ax3, spx, spy, splbl, spsub, '#8a6d0a', w=2.8, h=1.0)
    draw_tree_line(ax3, spx, 6.6, spx, spy + 0.5, color='#e9c46a')

# Physics material annotation
ax3.text(15.5, 5.8, 'PhysicsMaterialAPI\nfriction=0.7 (wheels)\nfriction≈0 (caster)',
         ha='center', va='center', fontsize=6.5, color='#adb5bd',
         bbox=dict(facecolor='#1a1a2e', edgecolor='#495057', boxstyle='round,pad=0.3'),
         zorder=3)

# DriveAPI annotation
ax3.text(2.8, 5.8, 'DriveAPI (angular)\n• type = "force"\n• maxForce = 1000\n• damping = 10000\n• stiffness = 0',
         ha='center', va='center', fontsize=6.5, color='#e0aaff',
         bbox=dict(facecolor='#240046', edgecolor='#7b2cbf', boxstyle='round,pad=0.3'),
         zorder=3)

# Encoder data annotation
ax3.text(8.0, 4.0,
         'Encoder Data Access\n'
         '━━━━━━━━━━━━━━━━━━━━━━━━━━\n'
         'robot.get_joint_positions()  → [left_rad, right_rad]\n'
         'robot.get_joint_velocities() → [left_rad/s, right_rad/s]\n'
         'robot.get_wheel_positions()  → [left_rad, right_rad]\n'
         'robot.get_applied_joint_efforts() → [left_Nm, right_Nm]',
         ha='center', va='center', fontsize=7.5, color='#b7e4c7',
         fontfamily='monospace',
         bbox=dict(facecolor='#1b4332', edgecolor='#40916c',
                   boxstyle='round,pad=0.4', lw=1.5),
         zorder=3)

# ROS2 topic mapping
ax3.text(8.0, 1.8,
         'ROS2 Topic Mapping\n'
         '━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n'
         'Encoder  → /joint_states  (sensor_msgs/JointState)\n'
         'Lidar    → /scan          (sensor_msgs/LaserScan)\n'
         'Camera   → /camera/color  (sensor_msgs/Image RGB)\n'
         '         → /camera/depth  (sensor_msgs/Image Depth)\n'
         'IMU      → /imu/data      (sensor_msgs/Imu)\n'
         'Odometry → /odom          (nav_msgs/Odometry)',
         ha='center', va='center', fontsize=7.5, color='#95d5b2',
         fontfamily='monospace',
         bbox=dict(facecolor='#0d2818', edgecolor='#2d6a4f',
                   boxstyle='round,pad=0.4', lw=1.5),
         zorder=3)

# Legend
legend_items = [
    (0.5, 0.2, C_USD_NODE, 'Rigid Body / Geometry'),
    (4.0, 0.2, C_USD_JOINT, 'Joint (Revolute / Spherical)'),
    (8.0, 0.2, C_USD_SENSOR, 'Sensor Mount / Prim'),
    (12.0, 0.2, '#1b4332', 'Data Interface'),
]
for (lx, ly, lc, ll) in legend_items:
    box = FancyBboxPatch((lx, ly - 0.15), 0.3, 0.3,
                          boxstyle="round,pad=0.02",
                          facecolor=lc, edgecolor='#495057', lw=0.8, zorder=2)
    ax3.add_patch(box)
    ax3.text(lx + 0.5, ly, ll, fontsize=7, color='#adb5bd', va='center', zorder=3)

# ═══════════════════════════════════════
# Parameters table
# ═══════════════════════════════════════
ax3.text(15.0, 11.5,
         'Parameters\n'
         '(robot_params.yaml)\n'
         '─────────────────\n'
         'wheel_radius: 40mm\n'
         'wheel_base:  160mm\n'
         'wheel_width:  20mm\n'
         'body: 200x150x80mm\n'
         'body_mass:    2.0kg\n'
         'caster_R:     15mm\n'
         'max_speed: 20 rad/s',
         ha='center', va='top', fontsize=7, color='#d8f3dc',
         fontfamily='monospace',
         bbox=dict(facecolor='#1b4332', edgecolor='#40916c',
                   boxstyle='round,pad=0.3', lw=1.2),
         zorder=3)

plt.savefig('/home/amap/Project/docs/usd_model_diagram.png',
            dpi=180, bbox_inches='tight', facecolor=BG, edgecolor='none')
plt.close()
print("Saved: /home/amap/Project/docs/usd_model_diagram.png")

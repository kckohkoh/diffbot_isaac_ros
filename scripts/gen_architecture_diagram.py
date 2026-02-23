#!/usr/bin/env python3
"""Generate architecture diagram for Isaac Sim DiffBot + ROS2 C++ project."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager as fm
import numpy as np

# ── Korean font setup ──
_ko_font_path = None
for fp in fm.findSystemFonts():
    if 'NotoSansCJK' in fp and 'Regular' not in fp.split('/')[-1]:
        continue
    if 'NotoSansCJK-Regular' in fp or 'NotoSansCJK' in fp:
        _ko_font_path = fp
        break
if _ko_font_path is None:
    for fp in fm.findSystemFonts():
        if 'NotoSansCJK' in fp:
            _ko_font_path = fp
            break

if _ko_font_path:
    _ko_prop = fm.FontProperties(fname=_ko_font_path)
    plt.rcParams['font.family'] = _ko_prop.get_name()
    # Register with matplotlib
    fm.fontManager.addfont(_ko_font_path)
    plt.rcParams['font.sans-serif'] = [_ko_prop.get_name()] + plt.rcParams.get('font.sans-serif', [])
    print(f"Using Korean font: {_ko_font_path}")
else:
    print("Warning: No Korean font found, Korean text may not render correctly")

# ── Color palette ──
C_ISAAC_BG    = '#1a1a2e'
C_ISAAC_BOX   = '#16213e'
C_USD         = '#0f3460'
C_OMNIGRAPH   = '#533483'
C_ROS2_BG     = '#1b4332'
C_ROS2_BOX    = '#2d6a4f'
C_CPP_BG      = '#7f2b0a'
C_CPP_BOX     = '#b84a1e'
C_TOPIC_PUB   = '#40916c'
C_TOPIC_SUB   = '#e76f51'
C_ARROW       = '#adb5bd'
C_TEXT        = '#f8f9fa'
C_TITLE       = '#ffd166'
C_SENSOR      = '#e9c46a'
C_BRIDGE      = '#06d6a0'


def draw_rounded_box(ax, x, y, w, h, color, label='', fontsize=9,
                     edgecolor='#495057', alpha=0.9, text_color=C_TEXT,
                     bold=False, lw=1.5):
    """Draw a rounded rectangle with centered label."""
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.02",
                         facecolor=color, edgecolor=edgecolor,
                         linewidth=lw, alpha=alpha, zorder=2)
    ax.add_patch(box)
    if label:
        weight = 'bold' if bold else 'normal'
        ax.text(x + w/2, y + h/2, label,
                ha='center', va='center', fontsize=fontsize,
                color=text_color, fontweight=weight, zorder=3)
    return box


def draw_arrow(ax, x1, y1, x2, y2, color=C_ARROW, style='->', lw=1.5, ls='-'):
    """Draw an arrow between two points."""
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color,
                                lw=lw, ls=ls),
                zorder=4)


def draw_topic_box(ax, x, y, topic, msg_type, direction='pub'):
    """Draw a small topic indicator."""
    color = C_TOPIC_PUB if direction == 'pub' else C_TOPIC_SUB
    w, h = 2.2, 0.32
    draw_rounded_box(ax, x, y, w, h, color, '', fontsize=6, lw=1)
    ax.text(x + w/2, y + h*0.62, topic, ha='center', va='center',
            fontsize=6.5, color=C_TEXT, fontweight='bold', zorder=3)
    ax.text(x + w/2, y + h*0.25, msg_type, ha='center', va='center',
            fontsize=5.5, color='#d0d0d0', zorder=3)


fig, ax = plt.subplots(1, 1, figsize=(18, 22))
ax.set_xlim(-0.5, 17.5)
ax.set_ylim(-0.5, 22.5)
ax.set_aspect('equal')
ax.axis('off')
fig.patch.set_facecolor('#0d1117')

# ════════════════════════════════════════════
# Title
# ════════════════════════════════════════════
ax.text(8.5, 22.0, 'Isaac Sim DiffBot + ROS2 C++  System Architecture',
        ha='center', va='center', fontsize=16, color=C_TITLE,
        fontweight='bold', zorder=5)
ax.text(8.5, 21.55, 'Phase 1: Isaac Sim (Python)  |  Phase 2: C++ ROS2 Nodes',
        ha='center', va='center', fontsize=9, color='#adb5bd', zorder=5)

# ════════════════════════════════════════════
# Layer 1: Isaac Sim (top)
# ════════════════════════════════════════════
draw_rounded_box(ax, 0.3, 13.5, 16.9, 7.7, C_ISAAC_BG,
                 edgecolor='#4361ee', lw=2.5, alpha=0.95)
ax.text(8.5, 20.85, 'Isaac Sim 4.5  (Python)', ha='center', va='center',
        fontsize=13, color='#4cc9f0', fontweight='bold', zorder=5)

# ── USD Robot Model ──
draw_rounded_box(ax, 0.8, 14.0, 5.5, 6.8, C_USD,
                 edgecolor='#4361ee', lw=1.8, alpha=0.85)
ax.text(3.55, 20.35, 'USD Robot Model', ha='center', va='center',
        fontsize=10, color='#90e0ef', fontweight='bold', zorder=5)
ax.text(3.55, 19.95, '/World/DiffBot', ha='center', va='center',
        fontsize=8, color='#ced4da', zorder=5)

# Robot components
draw_rounded_box(ax, 1.2, 18.8, 4.7, 0.8, '#1b3a5c', 'body  (Cube + RigidBody)',
                 fontsize=8, bold=True)

draw_rounded_box(ax, 1.2, 17.7, 2.2, 0.8, '#264653', 'left_wheel\n(Cylinder)',
                 fontsize=7)
draw_rounded_box(ax, 3.7, 17.7, 2.2, 0.8, '#264653', 'right_wheel\n(Cylinder)',
                 fontsize=7)

draw_rounded_box(ax, 1.2, 16.7, 4.7, 0.7, '#2a4858',
                 'RevoluteJoint x2  (DriveAPI: velocity mode)', fontsize=7)

draw_rounded_box(ax, 1.2, 15.7, 4.7, 0.7, '#3a4750',
                 'caster_ball  (Sphere + SphericalJoint)', fontsize=7)

# Sensors
ax.text(3.55, 15.2, 'Sensors', ha='center', va='center',
        fontsize=9, color=C_SENSOR, fontweight='bold', zorder=5)
draw_rounded_box(ax, 1.2, 14.2, 1.4, 0.7, '#b07d1e', 'IMU', fontsize=8, bold=True)
draw_rounded_box(ax, 2.8, 14.2, 1.8, 0.7, '#b07d1e', 'RTX Lidar\n(2D)', fontsize=7, bold=True)
draw_rounded_box(ax, 4.8, 14.2, 1.3, 0.7, '#b07d1e', 'RGBD\nCamera', fontsize=7, bold=True)

# ── OmniGraph ──
draw_rounded_box(ax, 6.8, 14.0, 10.0, 6.8, C_OMNIGRAPH,
                 edgecolor='#9b5de5', lw=1.8, alpha=0.85)
ax.text(11.8, 20.35, 'OmniGraph  (ActionGraph)', ha='center', va='center',
        fontsize=10, color='#c77dff', fontweight='bold', zorder=5)
ax.text(11.8, 19.95, '/Graph/ROS_DiffBot', ha='center', va='center',
        fontsize=8, color='#ced4da', zorder=5)

# OG - Trigger
draw_rounded_box(ax, 9.8, 19.1, 2.5, 0.6, '#7b2cbf',
                 'OnPlaybackTick', fontsize=8, bold=True)

# OG - Subscribe chain
draw_rounded_box(ax, 7.2, 18.0, 2.0, 0.7, C_TOPIC_SUB,
                 'Subscribe\nTwist', fontsize=7, bold=True)
draw_rounded_box(ax, 7.2, 17.0, 2.0, 0.7, '#9b5de5',
                 'BreakVector3', fontsize=7)
draw_rounded_box(ax, 7.2, 16.0, 2.0, 0.7, '#5a189a',
                 'Differential\nController', fontsize=7, bold=True)
draw_rounded_box(ax, 7.2, 15.0, 2.0, 0.7, '#3c096c',
                 'Articulation\nController', fontsize=7)
draw_rounded_box(ax, 7.2, 14.2, 2.0, 0.5, '#240046',
                 '→ Robot Wheels', fontsize=7, text_color='#e0aaff')

# Arrows for subscribe chain
draw_arrow(ax, 10.0, 19.1, 8.2, 18.7, '#e76f51', lw=1.8)
draw_arrow(ax, 8.2, 18.0, 8.2, 17.7, '#e76f51', lw=1.5)
draw_arrow(ax, 8.2, 17.0, 8.2, 16.7, C_ARROW, lw=1.5)
draw_arrow(ax, 8.2, 16.0, 8.2, 15.7, C_ARROW, lw=1.5)
draw_arrow(ax, 8.2, 15.0, 8.2, 14.7, C_ARROW, lw=1.5)

# OG - Publishers
publishers = [
    (9.7, 18.0, 'Publish\nJointState', '#2d6a4f'),
    (12.0, 18.0, 'Compute\nOdometry', '#2d6a4f'),
    (14.3, 18.0, 'ReadIMU →\nPublishImu', '#2d6a4f'),
    (9.7, 16.8, 'Camera\nRenderProd', '#2d6a4f'),
    (12.0, 16.8, 'CameraHelper\n(RGB+Depth)', '#2d6a4f'),
    (14.3, 16.8, 'CameraInfo\nHelper', '#2d6a4f'),
    (9.7, 15.6, 'Lidar\nRenderProd', '#2d6a4f'),
    (12.0, 15.6, 'RtxLidar\nHelper', '#2d6a4f'),
    (14.3, 15.6, 'Publish\nOdometry', '#2d6a4f'),
    (9.7, 14.4, 'Publish\nClock', '#2d6a4f'),
    (12.0, 14.4, 'Publish TF\nTree', '#2d6a4f'),
    (14.3, 14.4, 'PublishRaw\nTF', '#2d6a4f'),
]

for (px, py, lbl, clr) in publishers:
    draw_rounded_box(ax, px, py, 2.0, 0.7, clr, lbl, fontsize=6.5)

# Arrows from Tick to publishers
for px in [9.7, 12.0, 14.3]:
    draw_arrow(ax, 11.05, 19.1, px + 1.0, 18.7, C_BRIDGE, lw=1.2)

# ════════════════════════════════════════════
# Layer 2: ROS2 Bridge separator
# ════════════════════════════════════════════
draw_rounded_box(ax, 2.0, 12.8, 13.5, 0.55, C_BRIDGE,
                 'ROS2 Bridge  (isaacsim.ros2.bridge)',
                 fontsize=10, bold=True, text_color='#0d1117',
                 edgecolor='#06d6a0', lw=2)

# ════════════════════════════════════════════
# Layer 3: ROS2 Topics
# ════════════════════════════════════════════
draw_rounded_box(ax, 0.3, 6.2, 16.9, 6.3, C_ROS2_BG,
                 edgecolor='#40916c', lw=2.5, alpha=0.95)
ax.text(8.5, 12.15, 'ROS2 Humble  (Topics)', ha='center', va='center',
        fontsize=13, color='#95d5b2', fontweight='bold', zorder=5)

# Published topics
ax.text(4.5, 11.5, 'Published Topics', ha='center', va='center',
        fontsize=9, color='#52b788', fontweight='bold', zorder=5)

pub_topics = [
    (0.7, 10.8, '/joint_states', 'JointState'),
    (3.2, 10.8, '/odom', 'Odometry'),
    (5.7, 10.8, '/imu/data', 'Imu'),
    (0.7, 10.1, '/scan', 'LaserScan'),
    (3.2, 10.1, '/camera/color', 'Image (RGB)'),
    (5.7, 10.1, '/camera/depth', 'Image (Depth)'),
    (0.7, 9.4, '/camera/info', 'CameraInfo'),
    (3.2, 9.4, '/tf', 'TFMessage'),
    (5.7, 9.4, '/clock', 'Clock'),
]
for (tx, ty, topic, msg) in pub_topics:
    draw_topic_box(ax, tx, ty, topic, msg, 'pub')

# Subscribed topic
ax.text(12.5, 11.5, 'Subscribed Topics', ha='center', va='center',
        fontsize=9, color='#e76f51', fontweight='bold', zorder=5)
draw_topic_box(ax, 11.4, 10.8, '/cmd_vel', 'geometry_msgs/Twist', 'sub')

# Encoder highlight
draw_rounded_box(ax, 0.7, 8.5, 7.2, 0.7, '#1b4332',
                 'Encoder Data:  /joint_states → position (rad), velocity (rad/s), effort (Nm)',
                 fontsize=7.5, edgecolor='#52b788', bold=True, text_color='#b7e4c7')

# Config
draw_rounded_box(ax, 8.5, 8.5, 4.5, 0.7, '#2d6a4f',
                 'config/robot_params.yaml\nwheel_radius | wheel_base | sensors | ros2',
                 fontsize=7, edgecolor='#52b788', text_color='#d8f3dc')

# Bridge arrows (down from Isaac to ROS2)
draw_arrow(ax, 5.0, 13.5, 5.0, 12.8, C_BRIDGE, lw=2.5, style='->')
draw_arrow(ax, 12.0, 13.5, 12.0, 12.8, C_BRIDGE, lw=2.5, style='->')
draw_arrow(ax, 8.5, 12.8, 8.5, 12.15, C_BRIDGE, lw=2.5, style='->')

# ════════════════════════════════════════════
# Arrow: ROS2 → Data flow
# ════════════════════════════════════════════
draw_arrow(ax, 8.5, 8.5, 8.5, 7.7, '#95d5b2', lw=1.5)
ax.text(8.5, 7.3, '▼  ROS2 Topics  ▼', ha='center', va='center',
        fontsize=8, color='#6c757d', zorder=5)

# ════════════════════════════════════════════
# Layer 4: C++ ROS2 Nodes (Phase 2)
# ════════════════════════════════════════════
draw_rounded_box(ax, 0.3, 0.3, 16.9, 5.8, C_CPP_BG,
                 edgecolor='#f4845f', lw=2.5, alpha=0.95)
ax.text(8.5, 5.75, 'C++ ROS2 Nodes  (Phase 2 - 추후 구현)', ha='center',
        va='center', fontsize=13, color='#ffc09f', fontweight='bold', zorder=5)

# diffbot_control
draw_rounded_box(ax, 0.8, 1.5, 5.5, 3.8, C_CPP_BOX,
                 edgecolor='#f4845f', lw=1.8)
ax.text(3.55, 5.0, 'diffbot_control', ha='center', va='center',
        fontsize=10, color='#ffd166', fontweight='bold', zorder=5)

control_items = [
    'diffbot_controller.hpp/cpp',
    'kinematics.hpp/cpp',
    'encoder_reader.hpp/cpp',
    '',
    'Sub: /joint_states, /imu/data',
    'Pub: /cmd_vel, /wheel_odom',
]
for i, item in enumerate(control_items):
    if item:
        color = '#ffc09f' if 'Sub:' in item or 'Pub:' in item else '#e0e0e0'
        ax.text(3.55, 4.4 - i*0.42, item, ha='center', va='center',
                fontsize=7, color=color, zorder=5)

# diffbot_description
draw_rounded_box(ax, 6.8, 1.5, 4.5, 3.8, C_CPP_BOX,
                 edgecolor='#f4845f', lw=1.8)
ax.text(9.05, 5.0, 'diffbot_description', ha='center', va='center',
        fontsize=10, color='#ffd166', fontweight='bold', zorder=5)
desc_items = [
    'diffbot.urdf.xacro',
    'diffbot_body.urdf.xacro',
    'diffbot_wheel.urdf.xacro',
    'diffbot_sensors.urdf.xacro',
    '',
    'Robot model for RViz/Nav2',
]
for i, item in enumerate(desc_items):
    if item:
        ax.text(9.05, 4.4 - i*0.42, item, ha='center', va='center',
                fontsize=7, color='#e0e0e0', zorder=5)

# diffbot_bringup
draw_rounded_box(ax, 11.8, 1.5, 5.0, 3.8, C_CPP_BOX,
                 edgecolor='#f4845f', lw=1.8)
ax.text(14.3, 5.0, 'diffbot_bringup', ha='center', va='center',
        fontsize=10, color='#ffd166', fontweight='bold', zorder=5)
bringup_items = [
    'sim.launch.py',
    'controller.launch.py',
    'navigation.launch.py',
    '',
    'robot_params.yaml',
    'nav2_params.yaml',
]
for i, item in enumerate(bringup_items):
    if item:
        ax.text(14.3, 4.4 - i*0.42, item, ha='center', va='center',
                fontsize=7, color='#e0e0e0', zorder=5)

# ── Arrows: ROS2 <-> C++ ──
draw_arrow(ax, 4.0, 6.2, 4.0, 5.3, '#f4845f', lw=2, style='->')
draw_arrow(ax, 13.0, 6.2, 13.0, 5.3, '#f4845f', lw=2, style='->')

# Data flow labels
ax.text(2.5, 6.7, 'sensor data ▼', ha='center', va='center',
        fontsize=7, color='#52b788', zorder=5)
ax.text(14.0, 6.7, '▲ cmd_vel', ha='center', va='center',
        fontsize=7, color='#e76f51', zorder=5)

# ════════════════════════════════════════════
# Legend
# ════════════════════════════════════════════
legend_y = 0.0
ax.text(0.8, legend_y, 'Legend:', fontsize=7, color='#adb5bd',
        fontweight='bold', zorder=5)

legend_items = [
    (2.5, C_USD, 'USD Model'),
    (4.5, C_OMNIGRAPH, 'OmniGraph'),
    (6.5, C_TOPIC_PUB, 'Publish Topic'),
    (8.8, C_TOPIC_SUB, 'Subscribe Topic'),
    (11.2, C_BRIDGE, 'ROS2 Bridge'),
    (13.5, C_CPP_BOX, 'C++ Package'),
]
for (lx, lc, ll) in legend_items:
    draw_rounded_box(ax, lx, legend_y - 0.15, 0.3, 0.3, lc, '', lw=0.5)
    ax.text(lx + 0.45, legend_y, ll, fontsize=6.5, color='#adb5bd',
            va='center', zorder=5)

plt.tight_layout()
plt.savefig('/home/amap/Project/docs/architecture_diagram.png',
            dpi=180, bbox_inches='tight', facecolor='#0d1117',
            edgecolor='none')
plt.close()
print("Saved: /home/amap/Project/docs/architecture_diagram.png")

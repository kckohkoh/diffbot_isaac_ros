#!/usr/bin/env python3
"""
Launch Isaac Sim with the DiffBot USD model.

Usage:
    python scripts/run_simulation.py                # GUI mode
    python scripts/run_simulation.py --headless      # Headless mode
"""
import argparse
import sys
import os

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


def log(msg):
    """Print to stderr (Isaac Sim captures stdout)."""
    sys.stderr.write(msg + "\n")
    sys.stderr.flush()


def main():
    parser = argparse.ArgumentParser(description="DiffBot Isaac Sim Simulation")
    parser.add_argument("--headless", action="store_true", help="Run without GUI")
    parser.add_argument("--config", type=str, default=None, help="Path to robot_params.yaml")
    parser.add_argument("--test-drive", action="store_true",
                        help="Auto-drive the robot in a test pattern")
    args = parser.parse_args()

    # ── 1) SimulationApp MUST be initialized first ──
    from isaacsim import SimulationApp

    sim_config = {"headless": args.headless}
    if args.headless:
        sim_config["enable_cameras"] = True
    simulation_app = SimulationApp(sim_config)

    # ── 2) Now safe to import Isaac/Omni modules ──
    import numpy as np
    from isaacsim.core.api.world import World
    from isaacsim.robot.wheeled_robots.robots.wheeled_robot import WheeledRobot
    from isaacsim.robot.wheeled_robots.controllers.differential_controller import (
        DifferentialController,
    )

    from src import load_robot_params
    from src.robot_builder import DiffBotBuilder

    # ── 3) Load parameters ──
    params = load_robot_params(args.config)
    rp = params["robot"]
    sim_p = params["simulation"]

    # ── 4) Create World ──
    world = World(
        stage_units_in_meters=1.0,
        physics_dt=sim_p["physics_dt"],
        rendering_dt=sim_p["rendering_dt"],
    )
    world.scene.add_default_ground_plane()

    # ── 5) Build robot USD model ──
    builder = DiffBotBuilder(params, root_path="/World/DiffBot")
    builder.build(world.stage)

    # Save USD for inspection
    usd_path = os.path.join(PROJECT_ROOT, "usd", "diffbot.usd")
    builder.save_usd(usd_path)
    log(f"[DiffBot] USD saved to: {usd_path}")

    # ── 6) Wrap with WheeledRobot for control ──
    robot = world.scene.add(
        WheeledRobot(
            prim_path="/World/DiffBot",
            name="diffbot",
            wheel_dof_names=["left_wheel_joint", "right_wheel_joint"],
        )
    )

    # ── 7) Create DifferentialController ──
    controller = DifferentialController(
        name="diff_controller",
        wheel_radius=rp["wheel_radius"],
        wheel_base=rp["wheel_base"],
    )

    # ── 8) Reset world ──
    world.reset()
    log("[DiffBot] World reset complete. Simulation running...")
    log(f"[DiffBot] wheel_radius={rp['wheel_radius']}m, wheel_base={rp['wheel_base']}m")

    if args.test_drive:
        log("[DiffBot] Test drive mode: forward -> turn -> forward -> stop")

    # ── 9) Simulation loop ──
    step = 0
    while simulation_app.is_running():
        world.step(render=True)

        if world.is_playing():
            if world.current_time_step_index == 0:
                world.reset()
                controller.reset()

            if args.test_drive:
                # Test drive pattern
                if step < 500:
                    command = np.array([0.2, 0.0])     # Forward
                elif step < 800:
                    command = np.array([0.1, 0.8])     # Turn left
                elif step < 1300:
                    command = np.array([0.2, 0.0])     # Forward
                elif step < 1600:
                    command = np.array([0.1, -0.8])    # Turn right
                elif step < 2000:
                    command = np.array([0.2, 0.0])     # Forward
                else:
                    command = np.array([0.0, 0.0])     # Stop
                    if step == 2000:
                        log("[DiffBot] Test drive complete.")
            else:
                command = np.array([0.0, 0.0])

            action = controller.forward(command=command)
            robot.apply_wheel_actions(action)

            # Print encoder data periodically
            if step % 200 == 0 and step > 0:
                try:
                    pos = robot.get_joint_positions()
                    vel = robot.get_joint_velocities()
                    world_pos, world_rot = robot.get_world_pose()
                    log(f"[Step {step:5d}] "
                          f"Encoder pos={pos}, vel={vel}, "
                          f"world_pos={world_pos}")
                except Exception:
                    pass  # Robot may not be fully initialized yet

            step += 1

        # Headless auto-exit after test drive
        if args.headless and args.test_drive and step > 2200:
            log("[DiffBot] Headless test complete. Exiting.")
            break

    simulation_app.close()
    log("[DiffBot] Simulation closed.")


if __name__ == "__main__":
    main()

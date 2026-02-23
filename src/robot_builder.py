"""Build a differential drive robot using USD Prim API (no external URDF/USD)."""

from pxr import Usd, UsdGeom, UsdPhysics, UsdShade, Sdf, Gf, PhysxSchema


class DiffBotBuilder:
    """Parametric differential drive robot builder using USD primitives."""

    def __init__(self, params: dict, root_path: str = "/World/DiffBot"):
        self.p = params["robot"]
        self.sensor_p = params.get("sensors", {})
        self.root_path = root_path
        self.stage = None

    def build(self, stage) -> str:
        """Build entire robot on the given stage. Returns root prim path."""
        self.stage = stage

        # Root Xform
        root_xform = UsdGeom.Xform.Define(stage, self.root_path)
        root_prim = stage.GetPrimAtPath(self.root_path)

        # Raise robot so wheels touch ground
        wheel_r = self.p["wheel_radius"]
        root_xform.AddTranslateOp().Set(Gf.Vec3d(0, 0, wheel_r))

        # Body
        self._create_body()

        # Wheels + joints
        self._create_wheel("left_wheel", y_offset=self.p["wheel_base"] / 2.0)
        self._create_wheel("right_wheel", y_offset=-self.p["wheel_base"] / 2.0)

        # Caster
        self._create_caster()

        # Sensor mounts
        self._create_sensor_mounts()

        # Articulation root (must be last, after all bodies/joints exist)
        UsdPhysics.ArticulationRootAPI.Apply(root_prim)
        physx_art = PhysxSchema.PhysxArticulationAPI.Apply(root_prim)
        physx_art.CreateEnabledSelfCollisionsAttr(False)

        return self.root_path

    # ─── Body ───────────────────────────────────────────

    def _create_body(self):
        path = f"{self.root_path}/body"
        body_geom = UsdGeom.Cube.Define(self.stage, path)

        # Cube size=1 → extents [-0.5, 0.5] in local space.
        # XformOps: Translate(0,0,H/2) * Scale(L,W,H)
        #   → body center at root-frame (0, 0, H/2)
        #   → body bottom at root-frame z=0  → world z=wheel_radius (above ground)
        body_geom.CreateSizeAttr(1.0)
        sx = self.p["body_length"]
        sy = self.p["body_width"]
        sz = self.p["body_height"]
        body_geom.AddTranslateOp().Set(Gf.Vec3d(0, 0, sz / 2.0))
        body_geom.AddScaleOp().Set(Gf.Vec3f(sx, sy, sz))

        prim = self.stage.GetPrimAtPath(path)

        # Physics
        UsdPhysics.RigidBodyAPI.Apply(prim)
        UsdPhysics.CollisionAPI.Apply(prim)

        mass_api = UsdPhysics.MassAPI.Apply(prim)
        mass_api.CreateMassAttr(self.p["body_mass"])

        # Color: blue
        self._apply_color(path, Gf.Vec3f(0.2, 0.4, 0.9))

    # ─── Wheel ──────────────────────────────────────────

    def _create_wheel(self, name: str, y_offset: float):
        wheel_path = f"{self.root_path}/{name}"
        joint_name = f"{name}_joint"
        joint_path = f"{self.root_path}/body/{joint_name}"

        r = self.p["wheel_radius"]
        h = self.p["wheel_width"]

        # Cylinder: default axis is Z, radius=1, height=2
        wheel_geom = UsdGeom.Cylinder.Define(self.stage, wheel_path)
        wheel_geom.CreateRadiusAttr(r)
        wheel_geom.CreateHeightAttr(h)
        wheel_geom.CreateAxisAttr("Y")  # Wheel rotates around Y

        # Position: offset from root in Y direction
        wheel_geom.AddTranslateOp().Set(Gf.Vec3d(0, y_offset, 0))

        prim = self.stage.GetPrimAtPath(wheel_path)

        # Physics
        UsdPhysics.RigidBodyAPI.Apply(prim)
        UsdPhysics.CollisionAPI.Apply(prim)

        mass_api = UsdPhysics.MassAPI.Apply(prim)
        mass_api.CreateMassAttr(self.p["wheel_mass"])

        # Friction material for wheel grip
        self._apply_physics_material(
            wheel_path, f"{wheel_path}/PhysMaterial",
            static_friction=self.p["wheel_friction"],
            dynamic_friction=self.p["wheel_friction"],
            restitution=0.0,
        )

        # Color: dark gray
        self._apply_color(wheel_path, Gf.Vec3f(0.15, 0.15, 0.15))

        # RevoluteJoint: body <-> wheel
        joint = UsdPhysics.RevoluteJoint.Define(self.stage, joint_path)
        joint.CreateAxisAttr("Y")
        joint.CreateBody0Rel().SetTargets([f"{self.root_path}/body"])
        joint.CreateBody1Rel().SetTargets([wheel_path])

        # Joint anchor positions (in local frames of each body)
        # Body has XformOps: Translate(0,0,H/2) * Scale(L,W,H)
        # Wheel axle is at root-frame (0, y_offset, 0).
        # In body-local space: y = y_offset/W, z = (0 - H/2)/H = -0.5
        body_local_y = y_offset / self.p["body_width"]
        joint.CreateLocalPos0Attr().Set(Gf.Vec3f(0, body_local_y, -0.5))
        joint.CreateLocalPos1Attr().Set(Gf.Vec3f(0, 0, 0))
        joint.CreateLocalRot0Attr().Set(Gf.Quatf(1, 0, 0, 0))
        joint.CreateLocalRot1Attr().Set(Gf.Quatf(1, 0, 0, 0))

        # Velocity Drive
        joint_prim = self.stage.GetPrimAtPath(joint_path)
        drive = UsdPhysics.DriveAPI.Apply(joint_prim, "angular")
        drive.CreateTypeAttr("force")
        drive.CreateMaxForceAttr(self.p["wheel_max_force"])
        drive.CreateDampingAttr(self.p["wheel_damping"])
        drive.CreateStiffnessAttr(self.p["wheel_stiffness"])

    # ─── Caster ─────────────────────────────────────────

    def _create_caster(self):
        caster_path = f"{self.root_path}/caster_ball"
        joint_path = f"{self.root_path}/body/caster_ball_joint"

        r = self.p["caster_radius"]
        offset_x = self.p["caster_offset_x"]

        # Sphere
        caster_geom = UsdGeom.Sphere.Define(self.stage, caster_path)
        caster_geom.CreateRadiusAttr(r)

        # Position: rear of body, touching ground level
        # caster center at z = caster_radius - wheel_radius (relative to root)
        z_offset = r - self.p["wheel_radius"]
        caster_geom.AddTranslateOp().Set(Gf.Vec3d(offset_x, 0, z_offset))

        prim = self.stage.GetPrimAtPath(caster_path)

        UsdPhysics.RigidBodyAPI.Apply(prim)
        UsdPhysics.CollisionAPI.Apply(prim)

        mass_api = UsdPhysics.MassAPI.Apply(prim)
        mass_api.CreateMassAttr(0.05)  # Light caster

        # Near-zero friction for free rolling
        self._apply_physics_material(
            caster_path, f"{caster_path}/PhysMaterial",
            static_friction=self.p["caster_friction"],
            dynamic_friction=self.p["caster_friction"],
            restitution=0.0,
        )

        # Color: light gray
        self._apply_color(caster_path, Gf.Vec3f(0.7, 0.7, 0.7))

        # SphericalJoint: body <-> caster
        joint = UsdPhysics.SphericalJoint.Define(self.stage, joint_path)
        joint.CreateBody0Rel().SetTargets([f"{self.root_path}/body"])
        joint.CreateBody1Rel().SetTargets([caster_path])

        # Anchor at caster mount point (body local frame)
        # Body has XformOps: Translate(0,0,H/2) * Scale(L,W,H)
        # Caster at root-frame (offset_x, 0, caster_r - wheel_r).
        # In body-local: x = offset_x/L, z = (z_offset - H/2)/H
        body_h = self.p["body_height"]
        body_local_x = offset_x / self.p["body_length"]
        body_local_z = (z_offset - body_h / 2.0) / body_h
        joint.CreateLocalPos0Attr().Set(Gf.Vec3f(body_local_x, 0, body_local_z))
        joint.CreateLocalPos1Attr().Set(Gf.Vec3f(0, 0, 0))

    # ─── Sensor Mounts ──────────────────────────────────

    def _sensor_to_body_local(self, pos):
        """Convert sensor position (root-frame) to body-local coords.

        Body XformOps: Translate(0,0,H/2) * Scale(L,W,H)
        Inverse: Scale(1/L,1/W,1/H) * Translate(0,0,-H/2)
        """
        half_h = self.p["body_height"] / 2.0
        return Gf.Vec3d(
            pos[0] / self.p["body_length"],
            pos[1] / self.p["body_width"],
            (pos[2] - half_h) / self.p["body_height"],
        )

    def _create_sensor_mounts(self):
        body_path = f"{self.root_path}/body"

        # Lidar mount
        if self.sensor_p.get("lidar", {}).get("enabled", False):
            lidar_mount_path = f"{body_path}/lidar_mount"
            lidar_mount = UsdGeom.Xform.Define(self.stage, lidar_mount_path)
            pos = self.sensor_p["lidar"]["position"]
            lidar_mount.AddTranslateOp().Set(self._sensor_to_body_local(pos))

            # Visual marker for lidar (small cylinder)
            lidar_vis = UsdGeom.Cylinder.Define(self.stage, f"{lidar_mount_path}/visual")
            lidar_vis.CreateRadiusAttr(0.015 / self.p["body_length"])
            lidar_vis.CreateHeightAttr(0.02 / self.p["body_height"])
            lidar_vis.CreateAxisAttr("Z")
            self._apply_color(f"{lidar_mount_path}/visual", Gf.Vec3f(0.0, 0.9, 0.6))

        # Camera mount
        if self.sensor_p.get("camera", {}).get("enabled", False):
            cam_mount_path = f"{body_path}/camera_mount"
            cam_mount = UsdGeom.Xform.Define(self.stage, cam_mount_path)
            pos = self.sensor_p["camera"]["position"]
            cam_mount.AddTranslateOp().Set(self._sensor_to_body_local(pos))

            # Visual marker for camera (small box)
            cam_vis = UsdGeom.Cube.Define(self.stage, f"{cam_mount_path}/visual")
            cam_vis.CreateSizeAttr(0.02 / self.p["body_length"])
            self._apply_color(f"{cam_mount_path}/visual", Gf.Vec3f(0.9, 0.4, 0.2))

        # IMU (inside body, just a marker)
        if self.sensor_p.get("imu", {}).get("enabled", False):
            imu_path = f"{body_path}/imu_marker"
            imu_vis = UsdGeom.Cube.Define(self.stage, imu_path)
            imu_vis.CreateSizeAttr(0.015 / self.p["body_length"])
            pos = self.sensor_p["imu"]["position"]
            imu_vis.AddTranslateOp().Set(self._sensor_to_body_local(pos))
            self._apply_color(imu_path, Gf.Vec3f(1.0, 0.85, 0.3))

    # ─── Helpers ────────────────────────────────────────

    def _apply_color(self, prim_path: str, color: Gf.Vec3f):
        """Apply a simple display color to a prim."""
        prim = self.stage.GetPrimAtPath(prim_path)
        if prim.IsValid():
            geom = UsdGeom.Gprim(prim)
            geom.CreateDisplayColorAttr([color])

    def _apply_physics_material(
        self, geom_path: str, mat_path: str,
        static_friction: float = 0.5,
        dynamic_friction: float = 0.5,
        restitution: float = 0.0,
    ):
        """Create and bind a physics material to a collision geometry."""
        mat = UsdShade.Material.Define(self.stage, mat_path)
        physics_mat = UsdPhysics.MaterialAPI.Apply(mat.GetPrim())
        physics_mat.CreateStaticFrictionAttr(static_friction)
        physics_mat.CreateDynamicFrictionAttr(dynamic_friction)
        physics_mat.CreateRestitutionAttr(restitution)

        # Bind material to the collision prim
        prim = self.stage.GetPrimAtPath(geom_path)
        if prim.IsValid():
            binding = UsdShade.MaterialBindingAPI.Apply(prim)
            binding.Bind(mat, UsdShade.Tokens.weakerThanDescendants, "physics")

    def save_usd(self, filepath: str):
        """Export the stage to a USD file."""
        self.stage.Export(filepath)

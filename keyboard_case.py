"""CadQuery model for a hand-wired, wireless Choc V1 split keyboard.

The script creates independent left/right cases and faceplates.  Dimensions are
kept near the top of the file so the first prototype can be adjusted without
rewriting the modeling operations.
"""

from dataclasses import dataclass
from pathlib import Path
import argparse
import math

import cadquery as cq


@dataclass(frozen=True)
class KeyboardParameters:
    # Matrix: 4 rows by 6 columns, using common Choc V1 spacing.
    rows: int = 4
    columns: int = 6
    key_pitch_x: float = 18.0
    key_pitch_y: float = 17.0
    switch_cutout: float = 13.8
    column_stagger: tuple[float, ...] = (0.0, 2.0, 5.0, 7.0, 4.0, 1.0)

    # Three-key thumb fan below the inner columns. Placements are mirrored for
    # the left half along with the rest of the model.
    thumb_key_count: int = 3
    thumb_pitch: float = 18.0
    thumb_drop: float = 20.5
    thumb_y_offsets: tuple[float, ...] = (0.0, -3.0, -1.0)
    thumb_angles: tuple[float, ...] = (8.0, 0.0, -8.0)

    # Palm key centered between the two pinky columns. The switch remains 1U;
    # these keycap dimensions reserve room for a 2U x 1.5U cap around it.
    palm_key_drop: float = 23.5
    palm_key_angle: float = 0.0
    palm_keycap_width: float = 36.0
    palm_keycap_depth: float = 25.5
    lower_extension: float = 30.0

    plate_thickness: float = 2.5
    switch_mount_thickness: float = 1.5
    switch_relief_size: float = 15.8
    key_margin: float = 7.0
    electronics_bay_width: float = 43.0

    case_height: float = 26.0
    floor_thickness: float = 2.0
    wall_thickness: float = 2.4
    corner_radius: float = 6.0

    screw_clearance_diameter: float = 2.4
    screw_pilot_diameter: float = 1.7
    standoff_diameter: float = 6.4
    faceplate_heatset_hole_diameter: float = 3.2
    faceplate_heatset_depth: float = 4.0

    # Component envelopes. They are mounting-space dimensions, not pockets.
    controller_width: float = 18.0
    controller_length: float = 34.0
    battery_width: float = 50.0
    battery_length: float = 35.0
    battery_clearance: float = 0.6
    battery_faceplate_post_clearance: float = 2.0
    battery_tab_width: float = 10.0
    battery_tab_height: float = 6.0
    retainer_height: float = 2.0
    retainer_thickness: float = 1.4

    usb_opening_width: float = 12.0
    usb_opening_height: float = 5.0

    # Right-side trackball. The opening retains the ball while the collar and
    # rails below reserve space for the ball and a generic optical sensor PCB.
    trackball_diameter: float = 34.0
    trackball_clearance: float = 0.6
    trackball_opening_diameter: float = 30.0
    trackball_faceplate_opening_diameter: float = 32.0
    trackball_x_offset: float = 1.8
    trackball_center_y: float = -48.5
    trackball_socket_wall: float = 2.0
    trackball_sensor_aperture_width: float = 8.0
    trackball_sensor_aperture_length: float = 12.0
    bearing_diameter: float = 2.5
    bearing_pocket_clearance: float = 0.1
    bearing_polar_angle: float = 50.0
    bearing_azimuths: tuple[float, ...] = (0.0, 120.0, 240.0)

    # Circular PMW3610 breakout, sensor side up. The posts place the PCB above
    # the floor so its 3/9 o'clock underside pins have unobstructed clearance.
    sensor_board_diameter: float = 32.0
    sensor_board_thickness: float = 1.6
    sensor_mount_radius: float = 13.5
    sensor_mount_y_offset: float = 2.0
    sensor_pin_clearance: float = 8.0
    sensor_unit_height: float = 2.5
    heatset_hole_diameter: float = 3.2
    heatset_depth: float = 4.0
    sensor_boss_diameter: float = 6.0
    sensor_boss_overlap: float = 0.6

    # Separate holder attachment to matching pilot-hole posts in the case.
    holder_mount_radius: float = 21.0
    holder_mount_angles: tuple[float, ...] = (30.0, 150.0, 210.0, 330.0)
    holder_flange_bottom: float = 21.0
    holder_flange_top: float = 25.0
    holder_flange_diameter: float = 7.0
    holder_bridge_inner_radius: float = 14.0
    holder_bridge_width: float = 5.0
    holder_post_clearance: float = 0.4
    holder_screw_head_diameter: float = 4.4
    holder_screw_head_depth: float = 2.0
    holder_case_heatset_hole_diameter: float = 3.2
    holder_case_heatset_depth: float = 4.0

    # Common PS2-style joystick module on the left half. The PCB mounts beneath
    # the faceplate with four M3 screws entering heat-set inserts from above.
    joystick_board_width: float = 34.0
    joystick_board_length: float = 26.0
    joystick_total_depth: float = 22.0
    joystick_opening_diameter: float = 24.0
    joystick_hole_spacing_x: float = 24.0
    joystick_hole_spacing_y: float = 20.0
    joystick_right_hole_outset: float = 2.1
    joystick_offset_toward_left_holes: float = 0.0
    joystick_board_offset: float = 17.0
    joystick_boss_diameter: float = 7.0
    joystick_heatset_hole_diameter: float = 4.2
    joystick_heatset_depth: float = 5.0

    def __post_init__(self) -> None:
        if len(self.column_stagger) != self.columns:
            raise ValueError("column_stagger must contain one value per column")
        if len(self.thumb_y_offsets) != self.thumb_key_count:
            raise ValueError("thumb_y_offsets must contain one value per thumb key")
        if len(self.thumb_angles) != self.thumb_key_count:
            raise ValueError("thumb_angles must contain one value per thumb key")
        if self.switch_mount_thickness > self.plate_thickness:
            raise ValueError("switch mount thickness cannot exceed plate thickness")
        if self.trackball_opening_diameter >= self.trackball_diameter:
            raise ValueError("trackball opening must be smaller than the ball")
        ball_radius = self.trackball_diameter / 2
        opening_radius = self.trackball_opening_diameter / 2
        ball_bottom = (
            self.case_height
            + math.sqrt(ball_radius**2 - opening_radius**2)
            - ball_radius
        )
        sensor_top = (
            self.floor_thickness
            + self.sensor_pin_clearance
            + self.sensor_board_thickness
            + self.sensor_unit_height
        )
        if sensor_top >= ball_bottom:
            raise ValueError("right case is too short for the trackball sensor")
        if self.joystick_board_offset >= self.case_height - self.floor_thickness:
            raise ValueError("joystick mounting plane is below the case floor")


P = KeyboardParameters()


def matrix_extents(p: KeyboardParameters = P) -> tuple[float, float, float, float]:
    """Return switch-cutout extents before centering: left, right, bottom, top."""
    half_switch = p.switch_cutout / 2
    left = -half_switch
    right = (p.columns - 1) * p.key_pitch_x + half_switch
    bottom = min(p.column_stagger) - half_switch
    top = (
        (p.rows - 1) * p.key_pitch_y
        + max(p.column_stagger)
        + half_switch
    )
    return left, right, bottom, top


def enclosure_size(p: KeyboardParameters = P) -> tuple[float, float]:
    left, right, bottom, top = matrix_extents(p)
    key_width = right - left + 2 * p.key_margin
    depth = top - bottom + 2 * p.key_margin + p.lower_extension
    return key_width + p.electronics_bay_width, depth


def enclosure_center_y(p: KeyboardParameters = P) -> float:
    """Keep the original matrix edge fixed while extending the case downward."""
    return -p.lower_extension / 2


def matrix_switch_centers(p: KeyboardParameters = P) -> list[tuple[float, float]]:
    """Switch centers for the canonical right half, whose bay is on the left."""
    width, depth = enclosure_size(p)
    _, _, raw_bottom, raw_top = matrix_extents(p)
    matrix_y_mid = (raw_bottom + raw_top) / 2
    first_x = -width / 2 + p.electronics_bay_width + p.key_margin + p.switch_cutout / 2

    return [
        (
            first_x + column * p.key_pitch_x,
            row * p.key_pitch_y + p.column_stagger[column] - matrix_y_mid,
        )
        for column in range(p.columns)
        for row in range(p.rows)
    ]


def thumb_switch_placements(
    p: KeyboardParameters = P,
) -> list[tuple[float, float, float]]:
    matrix = matrix_switch_centers(p)
    first_x = min(x for x, _ in matrix)
    bottom_y = min(y for _, y in matrix)
    return [
        (
            first_x + index * p.thumb_pitch,
            bottom_y - p.thumb_drop + p.thumb_y_offsets[index],
            p.thumb_angles[index],
        )
        for index in range(p.thumb_key_count)
    ]


def palm_switch_placement(p: KeyboardParameters = P) -> tuple[float, float, float]:
    """Place the palm key midway between the two outer (pinky) columns."""
    matrix = matrix_switch_centers(p)
    column_x_values = sorted({x for x, _ in matrix})
    palm_x = (column_x_values[-2] + column_x_values[-1]) / 2
    palm_y = min(y for _, y in matrix) - p.palm_key_drop
    return palm_x, palm_y, p.palm_key_angle


def switch_placements(p: KeyboardParameters = P) -> list[tuple[float, float, float]]:
    matrix = [(x, y, 0.0) for x, y in matrix_switch_centers(p)]
    return matrix + thumb_switch_placements(p) + [palm_switch_placement(p)]


def electronics_bay_center_x(p: KeyboardParameters = P) -> float:
    width, _ = enclosure_size(p)
    return -width / 2 + p.wall_thickness + (
        p.electronics_bay_width - p.wall_thickness
    ) / 2


def trackball_center(p: KeyboardParameters = P) -> tuple[float, float]:
    return electronics_bay_center_x(p) + p.trackball_x_offset, p.trackball_center_y


def holder_case_mount_centers(p: KeyboardParameters = P) -> list[tuple[float, float]]:
    center_x, center_y = trackball_center(p)
    return [
        (
            center_x + p.holder_mount_radius * math.cos(math.radians(angle)),
            center_y + p.holder_mount_radius * math.sin(math.radians(angle)),
        )
        for angle in p.holder_mount_angles
    ]


def joystick_center(p: KeyboardParameters = P) -> tuple[float, float]:
    """Joystick shaft center, offset toward the physical left-side holes."""
    center_x, center_y = joystick_board_center(p)
    # Canonical geometry is mirrored across YZ to create the physical left half.
    return center_x + p.joystick_offset_toward_left_holes, center_y


def joystick_board_center(p: KeyboardParameters = P) -> tuple[float, float]:
    """Canonical board and mounting-pattern center for the left half."""
    return trackball_center(p)


def joystick_mount_centers(p: KeyboardParameters = P) -> list[tuple[float, float]]:
    center_x, center_y = joystick_board_center(p)
    return [
        (center_x + x, center_y + y)
        # Canonical negative X becomes the physical right side after mirroring.
        for x in (
            -p.joystick_hole_spacing_x / 2 - p.joystick_right_hole_outset,
            p.joystick_hole_spacing_x / 2,
        )
        for y in (-p.joystick_hole_spacing_y / 2, p.joystick_hole_spacing_y / 2)
    ]


def case_height_for_side(side: str, p: KeyboardParameters = P) -> float:
    if side not in {"left", "right"}:
        raise ValueError("side must be 'left' or 'right'")
    return p.case_height


def screw_centers(p: KeyboardParameters = P) -> list[tuple[float, float]]:
    width, depth = enclosure_size(p)
    center_y = enclosure_center_y(p)
    edge_offset = p.wall_thickness + p.standoff_diameter / 2
    left = -width / 2 + edge_offset
    right = width / 2 - edge_offset
    bottom = center_y - depth / 2 + edge_offset
    top = center_y + depth / 2 - edge_offset
    bay_divider = -width / 2 + p.electronics_bay_width
    return [
        (left, bottom),
        (left, top),
        (bay_divider, bottom),
        (bay_divider, top),
        (right, bottom),
        (right, top),
    ]


def rounded_slab(width: float, depth: float, height: float, radius: float) -> cq.Workplane:
    slab = cq.Workplane("XY").box(width, depth, height, centered=(True, True, False))
    return slab.edges("|Z").fillet(radius)


def mirror_for_side(model: cq.Workplane, side: str) -> cq.Workplane:
    if side not in {"left", "right"}:
        raise ValueError("side must be 'left' or 'right'")
    return model.mirror("YZ") if side == "left" else model


def make_faceplate(side: str, p: KeyboardParameters = P) -> cq.Workplane:
    width, depth = enclosure_size(p)
    plate = rounded_slab(
        width, depth, p.plate_thickness, p.corner_radius
    ).translate((0, enclosure_center_y(p), 0))

    switch_tools = cq.Workplane("XY")
    switch_reliefs = cq.Workplane("XY")
    for x, y, angle in switch_placements(p):
        switch_tool = (
            cq.Workplane("XY")
            .rect(p.switch_cutout, p.switch_cutout)
            .extrude(p.plate_thickness)
            .rotate((0, 0, 0), (0, 0, 1), angle)
            .translate((x, y, 0))
        )
        switch_tools = switch_tools.union(switch_tool)
        relief = (
            cq.Workplane("XY")
            .rect(p.switch_relief_size, p.switch_relief_size)
            .extrude(p.plate_thickness - p.switch_mount_thickness)
            .rotate((0, 0, 0), (0, 0, 1), angle)
            .translate((x, y, 0))
        )
        switch_reliefs = switch_reliefs.union(relief)
    screw_tools = (
        cq.Workplane("XY")
        .pushPoints(screw_centers(p))
        .circle(p.screw_clearance_diameter / 2)
        .extrude(p.plate_thickness)
    )
    plate = plate.cut(switch_tools).cut(switch_reliefs).cut(screw_tools)
    if side == "right":
        trackball_tool = (
            cq.Workplane("XY")
            .center(*trackball_center(p))
            .circle(p.trackball_faceplate_opening_diameter / 2)
            .extrude(p.plate_thickness)
        )
        plate = plate.cut(trackball_tool)
    else:
        joystick_tool = (
            cq.Workplane("XY")
            .center(*joystick_center(p))
            .circle(p.joystick_opening_diameter / 2)
            .extrude(p.plate_thickness)
        )
        plate = plate.cut(joystick_tool)
    return mirror_for_side(plate, side)


def component_retainers(p: KeyboardParameters = P) -> cq.Workplane:
    """Create low locating rails around the controller."""
    bay_center_x = electronics_bay_center_x(p)
    z = p.floor_thickness

    rails = cq.Workplane("XY")
    rail_offset = p.controller_width / 2 + p.retainer_thickness / 2
    for x in (bay_center_x - rail_offset, bay_center_x + rail_offset):
        rail = (
            cq.Workplane("XY")
            .center(x, 21.0)
            .box(
                p.retainer_thickness,
                p.controller_length,
                p.retainer_height,
                centered=(True, True, False),
            )
            .translate((0, 0, z))
        )
        rails = rails.union(rail)
    return rails


def battery_tabs(p: KeyboardParameters = P) -> cq.Workplane:
    """Retain a rear-mounted battery on its three sides not against the wall."""
    _, depth = enclosure_size(p)
    width, _ = enclosure_size(p)
    bay_divider_x = -width / 2 + p.electronics_bay_width
    inner_rear_y = enclosure_center_y(p) + depth / 2 - p.wall_thickness
    battery_center_x = (
        bay_divider_x
        + p.standoff_diameter / 2
        + p.battery_faceplate_post_clearance
        + p.battery_width / 2
        + p.battery_clearance / 2
    )
    battery_center_y = inner_rear_y - p.battery_length / 2
    half_width = (p.battery_width + p.battery_clearance) / 2
    half_length = (p.battery_length + p.battery_clearance) / 2
    z = p.floor_thickness

    tabs = cq.Workplane("XY")
    for x in (battery_center_x - half_width, battery_center_x + half_width):
        side_tab = (
            cq.Workplane("XY")
            .center(x, battery_center_y)
            .box(
                p.retainer_thickness,
                p.battery_tab_width,
                p.battery_tab_height,
                centered=(True, True, False),
            )
            .translate((0, 0, z))
        )
        tabs = tabs.union(side_tab)

    front_tab = (
        cq.Workplane("XY")
        .center(battery_center_x, battery_center_y - half_length)
        .box(
            p.battery_tab_width,
            p.retainer_thickness,
            p.battery_tab_height,
            centered=(True, True, False),
        )
        .translate((0, 0, z))
    )
    return tabs.union(front_tab)


def make_trackball_holder(p: KeyboardParameters = P) -> cq.Workplane:
    """Create the removable spherical socket and PMW3610 board mount."""
    center_x, center_y = trackball_center(p)
    ball_radius = p.trackball_diameter / 2
    ball_clearance_radius = (p.trackball_diameter + p.trackball_clearance) / 2
    outer_radius = ball_clearance_radius + p.trackball_socket_wall
    opening_radius = p.trackball_opening_diameter / 2
    ball_center_z = p.case_height + math.sqrt(
        ball_radius**2 - opening_radius**2
    )

    outer_sphere = cq.Workplane("XY").sphere(outer_radius).translate(
        (center_x, center_y, ball_center_z)
    )
    inner_sphere = cq.Workplane("XY").sphere(ball_clearance_radius).translate(
        (center_x, center_y, ball_center_z)
    )
    lower_clip = (
        cq.Workplane("XY")
        .box(
            2 * outer_radius,
            2 * outer_radius,
            p.case_height,
            centered=(True, True, False),
        )
        .translate((center_x, center_y, 0))
    )
    holder = outer_sphere.cut(inner_sphere).intersect(lower_clip)

    board_bottom = p.floor_thickness + p.sensor_pin_clearance
    board_top = board_bottom + p.sensor_board_thickness

    # The breakout board screws upward into inserts installed from the bottom.
    sensor_boss_outer_radius = (
        p.sensor_mount_radius
        + p.sensor_mount_y_offset
        + p.sensor_boss_diameter / 2
    )
    sensor_boss_top = min(
        p.case_height,
        ball_center_z
        - math.sqrt(outer_radius**2 - sensor_boss_outer_radius**2)
        + p.sensor_boss_overlap,
    )
    sensor_mount_center_y = center_y + p.sensor_mount_y_offset
    for y in (
        sensor_mount_center_y - p.sensor_mount_radius,
        sensor_mount_center_y + p.sensor_mount_radius,
    ):
        boss = (
            cq.Workplane("XY")
            .center(center_x, y)
            .circle(p.sensor_boss_diameter / 2)
            .extrude(sensor_boss_top - board_top)
            .translate((0, 0, board_top))
        )
        insert_pocket = (
            cq.Workplane("XY")
            .center(center_x, y)
            .circle(p.heatset_hole_diameter / 2)
            .extrude(p.heatset_depth + 0.1)
            .translate((0, 0, board_top - 0.1))
        )
        holder = holder.union(boss).cut(insert_pocket)

    flange_height = p.holder_flange_top - p.holder_flange_bottom
    holder_center_x, holder_center_y = trackball_center(p)
    for x, y in holder_case_mount_centers(p):
        angle = math.degrees(math.atan2(y - holder_center_y, x - holder_center_x))
        bridge_length = p.holder_mount_radius - p.holder_bridge_inner_radius
        bridge_center_radius = (
            p.holder_mount_radius + p.holder_bridge_inner_radius
        ) / 2
        bridge = (
            cq.Workplane("XY")
            .box(
                bridge_length,
                p.holder_bridge_width,
                flange_height,
                centered=(True, True, False),
            )
            .rotate((0, 0, 0), (0, 0, 1), angle)
            .translate(
                (
                    holder_center_x
                    + bridge_center_radius * math.cos(math.radians(angle)),
                    holder_center_y
                    + bridge_center_radius * math.sin(math.radians(angle)),
                    p.holder_flange_bottom,
                )
            )
        )
        ear = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.holder_flange_diameter / 2)
            .extrude(flange_height)
            .translate((0, 0, p.holder_flange_bottom))
        )
        post_pocket = (
            cq.Workplane("XY")
            .center(x, y)
            .circle((p.standoff_diameter + p.holder_post_clearance) / 2)
            .extrude(p.holder_flange_bottom)
        )
        screw_hole = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.screw_clearance_diameter / 2)
            .extrude(flange_height + 0.2)
            .translate((0, 0, p.holder_flange_bottom - 0.1))
        )
        counterbore = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.holder_screw_head_diameter / 2)
            .extrude(p.holder_screw_head_depth + 0.1)
            .translate((0, 0, p.holder_flange_top - p.holder_screw_head_depth))
        )
        holder = (
            holder.union(bridge)
            .union(ear)
            .cut(post_pocket)
            .cut(screw_hole)
            .cut(counterbore)
        )

    aperture_straight_length = (
        p.trackball_sensor_aperture_length - p.trackball_sensor_aperture_width
    )
    sensor_aperture = (
        cq.Workplane("XY")
        .center(center_x, center_y)
        .rect(p.trackball_sensor_aperture_width, aperture_straight_length)
        .extrude(p.case_height + 0.2)
    )
    aperture_ends = (
        cq.Workplane("XY")
        .pushPoints(
            [
                (center_x, center_y - aperture_straight_length / 2),
                (center_x, center_y + aperture_straight_length / 2),
            ]
        )
        .circle(p.trackball_sensor_aperture_width / 2)
        .extrude(p.case_height + 0.2)
    )
    sensor_aperture = sensor_aperture.union(aperture_ends)
    holder = holder.cut(sensor_aperture)

    # Reapply the ball cavity after every union so bosses and flange ears cannot
    # leave bumps on the spherical surface that contacts the moving ball.
    holder = holder.cut(inner_sphere)

    # Three tangent bearing pockets equally spaced on the lower hemisphere.
    bearing_radius = (p.bearing_diameter + p.bearing_pocket_clearance) / 2
    contact_distance = ball_radius + p.bearing_diameter / 2
    polar = math.radians(p.bearing_polar_angle)
    radial_distance = contact_distance * math.sin(polar)
    bearing_z = ball_center_z - contact_distance * math.cos(polar)
    for azimuth_degrees in p.bearing_azimuths:
        azimuth = math.radians(azimuth_degrees)
        pocket = cq.Workplane("XY").sphere(bearing_radius).translate(
            (
                center_x + radial_distance * math.cos(azimuth),
                center_y + radial_distance * math.sin(azimuth),
                bearing_z,
            )
        )
        holder = holder.cut(pocket)
    return holder


def joystick_mount(p: KeyboardParameters = P) -> cq.Workplane:
    """Create M3 heat-set bosses for the left-side PS2 joystick module."""
    board_z = p.case_height - p.joystick_board_offset
    mount = cq.Workplane("XY")
    for x, y in joystick_mount_centers(p):
        boss = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.joystick_boss_diameter / 2)
            .extrude(board_z)
        )
        insert_pocket = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.joystick_heatset_hole_diameter / 2)
            .extrude(p.joystick_heatset_depth + 0.1)
            .translate((0, 0, board_z - p.joystick_heatset_depth))
        )
        mount = mount.union(boss.cut(insert_pocket))
    return mount


def make_case(side: str, p: KeyboardParameters = P) -> cq.Workplane:
    width, depth = enclosure_size(p)
    center_y = enclosure_center_y(p)
    case_height = case_height_for_side(side, p)
    case = rounded_slab(width, depth, case_height, p.corner_radius).translate(
        (0, center_y, 0)
    )

    inner_width = width - 2 * p.wall_thickness
    inner_depth = depth - 2 * p.wall_thickness
    inner_radius = max(p.corner_radius - p.wall_thickness, 0.5)
    cavity = rounded_slab(
        inner_width,
        inner_depth,
        case_height - p.floor_thickness + 0.2,
        inner_radius,
    ).translate((0, center_y, p.floor_thickness))
    case = case.cut(cavity)

    for x, y in screw_centers(p):
        post = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.standoff_diameter / 2)
            .extrude(case_height)
        )
        pilot = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(p.faceplate_heatset_hole_diameter / 2)
            .extrude(p.faceplate_heatset_depth + 0.1)
            .translate((0, 0, case_height - p.faceplate_heatset_depth))
        )
        case = case.union(post).cut(pilot)

    case = case.union(component_retainers(p)).union(battery_tabs(p))
    if side == "right":
        for x, y in holder_case_mount_centers(p):
            post = (
                cq.Workplane("XY")
                .center(x, y)
                .circle(p.standoff_diameter / 2)
                .extrude(p.holder_flange_bottom)
            )
            pilot = (
                cq.Workplane("XY")
                .center(x, y)
                .circle(p.holder_case_heatset_hole_diameter / 2)
                .extrude(p.holder_case_heatset_depth + 0.1)
                .translate(
                    (
                        0,
                        0,
                        p.holder_flange_bottom - p.holder_case_heatset_depth,
                    )
                )
            )
            case = case.union(post).cut(pilot)
    else:
        case = case.union(joystick_mount(p))

    # Opening through the rear wall for charging and controller programming.
    bay_center_x = electronics_bay_center_x(p)
    usb_opening = (
        cq.Workplane("XY")
        .center(bay_center_x, center_y + depth / 2)
        .box(
            p.usb_opening_width,
            2 * p.wall_thickness,
            p.usb_opening_height,
            centered=(True, True, False),
        )
        .translate((0, 0, p.floor_thickness))
    )
    return mirror_for_side(case.cut(usb_opening), side)


def build_models(p: KeyboardParameters = P) -> dict[str, cq.Workplane]:
    return {
        "left_case": make_case("left", p),
        "left_faceplate": make_faceplate("left", p),
        "right_case": make_case("right", p),
        "right_faceplate": make_faceplate("right", p),
        "right_trackball_holder": make_trackball_holder(p),
    }


def export_models(output_dir: Path, file_format: str, side: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    models = build_models()
    formats = ("step", "stl") if file_format == "both" else (file_format,)

    for name, model in models.items():
        if side != "both" and not name.startswith(side):
            continue
        for extension in formats:
            cq.exporters.export(model, str(output_dir / f"{name}.{extension}"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("exports"))
    parser.add_argument("--format", choices=("step", "stl", "both"), default="both")
    parser.add_argument("--side", choices=("left", "right", "both"), default="both")
    args = parser.parse_args()
    export_models(args.output_dir, args.format, args.side)


if "show_object" in globals():
    preview = build_models()
    show_object(preview["right_case"], name="right_case")
    show_object(preview["right_trackball_holder"], name="right_trackball_holder")
    show_object(
        preview["right_faceplate"].translate(
            (0, 0, case_height_for_side("right", P) + 5)
        ),
        name="right_faceplate",
    )


if __name__ == "__main__":
    main()

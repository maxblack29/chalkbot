"""Simplified 2D (top-down) model of ChalkBot. Units: meters, seconds, radians.

Two coordinate frames:
  world - fixed to the ground
  body  - fixed to the robot, origin at the center of the frame. The gantry beam
          spans body x and slides along body y. At theta = 0 the axes match world.
"""

import math

INCH = 0.0254 # for converting CAD dimensions to meters

# Square frame of 2040 extrusion, taken from CAD
FRAME_INNER = 23.33 * INCH
EXTRUSION_WIDTH = 0.020
FRAME_OUTER = FRAME_INNER + 2 * EXTRUSION_WIDTH

# Chalk travel, assumes chalk is centered on frame and can move 19.69 in the y as well. The centering of chalk might be a problem later on
GANTRY_TRAVEL = 19.69 * INCH
GANTRY_X_LIMITS = (-GANTRY_TRAVEL / 2, GANTRY_TRAVEL / 2)  # body frame has gantry centered as (0,0)
GANTRY_Y_LIMITS = (-GANTRY_TRAVEL / 2, GANTRY_TRAVEL / 2)  # body frame has gantry centered as (0,0)

GANTRY_MAX_SPEED = 0.3  # m/s, placeholder until we have a better model of the gantry dynamics


def clamp(value, limits):
    """helper to keep a value within a range. It'll return nearest limit value if not within the range)"""
    return max(limits[0], min(limits[1], value))


class Gantry:
    """The gantry reduced to one point: the chalk tip, in the body frame.

    y is where the beam sits on the side rails, x is where the carriage sits on
    the beam. The Z axis is just chalk_down.
    """

    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.target = (0.0, 0.0) # can change this once we get the gcode working
        self.chalk_down = False

    def can_reach(self, x, y):
        return (GANTRY_X_LIMITS[0] <= x <= GANTRY_X_LIMITS[1]
                and GANTRY_Y_LIMITS[0] <= y <= GANTRY_Y_LIMITS[1])

    def set_target(self, x, y):
        """Set the body-frame goal for the gantry"""
        self.target = (clamp(x, GANTRY_X_LIMITS), clamp(y, GANTRY_Y_LIMITS))

    def step(self, dt):
        """Move straight toward the target at up to GANTRY_MAX_SPEED."""
        dx = self.target[0] - self.x
        dy = self.target[1] - self.y
        distance = math.hypot(dx, dy)
        max_move = GANTRY_MAX_SPEED * dt
        if distance <= max_move:
            self.x, self.y = self.target
        else:
            self.x += dx / distance * max_move
            self.y += dy / distance * max_move


class Robot:
    """Mecanum base (can move in any direction without turning) plus a gantry."""

    def __init__(self, x=0.0, y=0.0, theta=0.0):
        self.x = x
        self.y = y
        self.theta = theta
        self.vx = 0.0  # body-frame velocity
        self.vy = 0.0
        self.omega = 0.0 # angular velocity
        self.gantry = Gantry() # create and initialize gantry 
        self.strokes = []  # chalk marks: a list of strokes, each a list of world points
        self._drawing = False

    def set_velocity(self, vx, vy, omega=0.0):
        self.vx, self.vy, self.omega = vx, vy, omega

    def body_to_world(self, bx, by):
        c, s = math.cos(self.theta), math.sin(self.theta)
        return self.x + c * bx - s * by, self.y + s * bx + c * by

    def world_to_body(self, wx, wy):
        c, s = math.cos(self.theta), math.sin(self.theta)
        dx, dy = wx - self.x, wy - self.y
        return c * dx + s * dy, -s * dx + c * dy

    def chalk_position(self):
        """Chalk tip in the world frame."""
        return self.body_to_world(self.gantry.x, self.gantry.y)

    def can_reach(self, wx, wy):
        """Can the gantry reach this world point without moving the base?"""
        return self.gantry.can_reach(*self.world_to_body(wx, wy))

    def step(self, dt, chalk_target=None):
        """Advance the simulation by dt.

        chalk_target is an optional world point for the chalk to track. It is
        converted after the base moves, so the gantry cancels out base motion.
        Without it, the gantry keeps heading for its last body-frame target.
        """
        c, s = math.cos(self.theta), math.sin(self.theta)
        self.x += (c * self.vx - s * self.vy) * dt
        self.y += (s * self.vx + c * self.vy) * dt
        self.theta += self.omega * dt

        if chalk_target is not None:
            self.gantry.set_target(*self.world_to_body(*chalk_target))
        self.gantry.step(dt)

        if self.gantry.chalk_down:
            if not self._drawing:
                self.strokes.append([])
            self.strokes[-1].append(self.chalk_position())
        self._drawing = self.gantry.chalk_down

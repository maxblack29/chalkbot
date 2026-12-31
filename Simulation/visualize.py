"""Animated demo: the base drives straight while the gantry draws loops.

Needs matplotlib (pip install matplotlib). Run: python Simulation/visualize.py
"""

import math

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from robot import (FRAME_INNER, FRAME_OUTER, GANTRY_X_LIMITS, GANTRY_Y_LIMITS,
                   Robot)

DT = 0.02
STEPS_PER_FRAME = 2
DURATION = 20.0
BASE_SPEED = 0.10
LOOP_RADIUS = 0.15
LOOP_RATE = 1.5  # rad/s


def loop_path(t):
    """World point the chalk should be at, at time t."""
    return (BASE_SPEED * t + LOOP_RADIUS * math.sin(LOOP_RATE * t),
            LOOP_RADIUS * math.cos(LOOP_RATE * t))


def rectangle(robot, x_limits, y_limits):
    """World x and y lists for a closed body-frame rectangle."""
    (x0, x1), (y0, y1) = x_limits, y_limits
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    return zip(*(robot.body_to_world(x, y) for x, y in corners))


def main():
    robot = Robot()
    # Start with the chalk already at the beginning of the path.
    robot.gantry.x, robot.gantry.y = loop_path(0)
    robot.gantry.chalk_down = True
    robot.set_velocity(BASE_SPEED, 0.0)

    fig, ax = plt.subplots(figsize=(11, 4))
    ax.set_aspect("equal")
    ax.set_xlim(-0.5, BASE_SPEED * DURATION + 0.5)
    ax.set_ylim(-0.5, 0.5)
    ax.set_xlabel("world x (m)")
    ax.set_ylabel("world y (m)")

    inner = (-FRAME_INNER / 2, FRAME_INNER / 2)
    outer = (-FRAME_OUTER / 2, FRAME_OUTER / 2)
    outer_line, = ax.plot([], [], color="black", lw=1.5, label="frame")
    inner_line, = ax.plot([], [], color="black", lw=1.5)
    reach_line, = ax.plot([], [], color="gray", ls="--", lw=1, label="gantry reach")
    beam_line, = ax.plot([], [], color="tab:blue", lw=4, label="gantry beam")
    chalk_dot, = ax.plot([], [], "o", color="tab:red", label="chalk", zorder=5)
    mark_line, = ax.plot([], [], color="tab:orange", lw=2, label="drawn line")
    ax.legend(loc="upper right", ncols=5, fontsize="small")

    def update(frame):
        for i in range(STEPS_PER_FRAME):
            t = (frame * STEPS_PER_FRAME + i + 1) * DT
            robot.step(DT, chalk_target=loop_path(t))

        outer_line.set_data(*rectangle(robot, outer, outer))
        inner_line.set_data(*rectangle(robot, inner, inner))
        reach_line.set_data(*rectangle(robot, GANTRY_X_LIMITS, GANTRY_Y_LIMITS))
        beam_ends = [robot.body_to_world(x, robot.gantry.y) for x in outer]
        beam_line.set_data(*zip(*beam_ends))
        cx, cy = robot.chalk_position()
        chalk_dot.set_data([cx], [cy])
        # NaN points break the line between separate strokes.
        points = [p for stroke in robot.strokes for p in stroke + [(math.nan, math.nan)]]
        if points:
            mark_line.set_data(*zip(*points))
        return outer_line, inner_line, reach_line, beam_line, chalk_dot, mark_line

    frames = round(DURATION / (DT * STEPS_PER_FRAME))
    # init_func stops matplotlib from running update(0) an extra time at startup.
    animation = FuncAnimation(fig, update, frames=frames, init_func=lambda: (),
                              interval=DT * STEPS_PER_FRAME * 1000, repeat=False)
    plt.show()
    return animation


if __name__ == "__main__":
    main()

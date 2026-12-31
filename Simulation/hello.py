"""ChalkBot will write Hello on a 5x5m canvas. The robot will start at the origin
and move to the right after writing each letter. The robot will move at a constant speed of 0.1 m/s."""


# matplotlib imports
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# robot outline and gantry imports
from robot import FRAME_INNER, FRAME_OUTER, GANTRY_X_LIMITS, GANTRY_Y_LIMITS, Robot, GANTRY_MAX_SPEED

# global variables
DT = 0.01 # refresh rate on steps
XLIM = (-2.5, 2.5) # x limits of the canvas
YLIM = (-2.5, 2.5) # y limits of the canvas 

def main():
    robot = Robot()
    robot.gantry.x, robot.gantry.y = 0.0, 0.0
    robot.set_velocity(0.1, 0.0) # move to the right at 0.1 m/s

    fig, ax = plt.subplots(figsize=(11,4))
    ax.set_aspect("equal")
    ax.set_xlim(XLIM)
    ax.set_ylim(YLIM)
    ax.set_xlabel("world x (m)")
    ax.set_ylabel("world y (m)")

    plt.show()

if __name__ == "__main__":
    main()
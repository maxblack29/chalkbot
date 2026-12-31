"""ChalkBot will write Hello on a 5x5m canvas. The robot will start at the origin
and move to the right after writing each letter. The robot will move at a constant speed of 0.1 m/s."""


# matplotlib imports
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# robot outline and gantry imports
from robot import FRAME_INNER, FRAME_OUTER, GANTRY_X_LIMITS, GANTRY_Y_LIMITS, Robot, GANTRY_MAX_SPEED

# global variables
DT = 0.01 # refresh rate on steps
XLIM = (0, 5) # x limits of the canvas
YLIM = (0, 5) # y limits of the canvas 
ROBOT_SPEED = 0.1 # m/s , robot's only velocity for now


def main():
    robot = Robot() # create instance of Robot
    robot.gantry.x, robot.gantry.y = 0.0, 0.0 # initialize gantry position at origin
    robot.set_velocity(0.1, 0.0) # move to the right at 0.1 m/s

    fig, ax = plt.subplots(figsize=(11,4)) # plotting stuff
    ax.set_aspect("equal")
    ax.set_xlim(XLIM)
    ax.set_ylim(YLIM)
    ax.set_xlabel("world x (m)")
    ax.set_ylabel("world y (m)")

    inner = (-FRAME_INNER/2, FRAME_INNER/2) # make robot origin in the middle of the body
    outer = (-FRAME_OUTER/2, FRAME_OUTER/2)
    outer_line, = ax.plot([], [], color="black", lw=1.5, label = "frame") # draws the outside frame of the robot
    inner_line, = ax.plot([], [], color = "black", lw = 1.5) # inner frame of the robot
    reach_line = ax.plot([], [], color="gray", linestyle="--", label = "gantry reach") # dotted box marking the reach of the chalk toolhead
    beam_line, = ax.plot([], [], color="tab:blue", lw=4, label="gantry beam") # draws the CoreXY gantry beam that the toolhead currently sits on
    chalk_dot, = ax.plot([], [], "o", color="tab:red", label="chalk", zorder=5) # draws the chalk toolhead as a simple red dot for now
    mark_line, = ax.plot([], [], color="tab:orange", lw=2, label="drawn line") # draws the chalk line as the robot moves
    ax.legend(loc = "upper right", ncols = 5, fontsize = "small")
    plt.show()

if __name__ == "__main__":
    main()
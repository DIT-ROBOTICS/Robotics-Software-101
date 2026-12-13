# camera (30 frames/s) -> detector (50 ms per frame) -> controller (prints the age of each result)
#   ros2 launch pipeline.launch.py            detector's queue holds 10 images
#   ros2 launch pipeline.launch.py depth:=1   detector keeps only the newest image
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration

HERE = os.path.dirname(os.path.abspath(__file__))


def node(*args):
    return ExecuteProcess(cmd=['python3', '-u', os.path.join(HERE, args[0]), *args[1:]],
                          name=args[0][:-3], output='screen')


def generate_launch_description():
    os.environ['RCUTILS_CONSOLE_OUTPUT_FORMAT'] = '[{name}] {message}'
    return LaunchDescription([
        DeclareLaunchArgument('depth', default_value='10'),
        node('camera.py'),
        node('detector.py', LaunchConfiguration('depth')),
        node('controller.py'),
    ])

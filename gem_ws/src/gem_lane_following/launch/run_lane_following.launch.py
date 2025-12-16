from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='gem_lane_following',
            executable='lane_following_node',
            name='lane_following_node',
            output='screen',
            parameters=[
                {'rate_hz': 20},
                {'look_ahead': 5.0},
                {'wheelbase': 2.57},
                {'desired_speed': 1.5},
                {'max_steering_angle': 35.0}
            ]
        )
    ])

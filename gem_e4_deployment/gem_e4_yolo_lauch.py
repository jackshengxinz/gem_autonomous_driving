from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    # 1. Define the arguments (Input variables)
    model_path_arg = DeclareLaunchArgument(
        'model_path',
        # YOUR SPECIFIC PATH
        default_value='/home/gem/Documents/Team FSD/ECE484_YoloV8-main/best.pt',
        description='Path to YOLO model .pt file'
    )
    
    camera_topic_arg = DeclareLaunchArgument(
        'camera_topic',
        # YOUR ZED TOPIC
        default_value='/zed/zed_node/rgb/image_rect_color',
        description='Camera topic'
    )

    # 2. Define the Node
    detector_node = Node(
        package='gem_e4_detector',
        executable='gem_e4_yolo_ros2.py',
        name='gem_e4_yolo_detector',
        output='screen',
        # CRITICAL CHANGE: Use 'arguments' to pass flags to argparse, NOT 'parameters'
        arguments=[
            '--model', LaunchConfiguration('model_path'),
            '--camera-topic', LaunchConfiguration('camera_topic'),
            '--conf', '0.5',
            '--iou', '0.4',
            '--img-size', '640',
            # Uncomment the next line if you want to disable the popup window
            # '--no-display' 
        ]
    )

    return LaunchDescription([
        model_path_arg,
        camera_topic_arg,
        detector_node
    ])
import launch
import launch_ros
from ament_index_python import get_package_share_directory

import os

def generate_launch_description():
    #get urdf path
    urdf_package_path=get_package_share_directory('hjjbot_description')
    default_urdf_path=os.path.join(urdf_package_path,'URDF','first_robot.urdf')
    default_rviz_path=os.path.join(urdf_package_path,'config','display_launch_model.rviz')
    #declare urdf parameters to change path coveniently

    action_declare_launch_node=launch.actions.DeclareLaunchArgument(
        name='model',default_value=str(default_urdf_path),description='loading model file'
    )

    #through path to gain content from file
    substitutions_command_result=launch.substitutions.Command(['xacro ',launch.substitutions.LaunchConfiguration('model')])
    robnot_description_value=launch_ros.parameter_descriptions.ParameterValue(substitutions_command_result,value_type=str)

    action_robot_publisher_node=launch_ros.actions.Node(package='robot_state_publisher',
                                                        executable='robot_state_publisher',
                                                        parameters=[{'robot_description':robnot_description_value}]
                                                        
                                                        )

    action_joint_publisher_node=launch_ros.actions.Node(package='joint_state_publisher',
                                                        executable='joint_state_publisher'
                                                        
                                                        )
    action_rviz_publisher_node=launch_ros.actions.Node(package='rviz2',
                                                        executable='rviz2',
                                                        arguments=['-d',default_rviz_path]
                                                        )
    


    return launch.LaunchDescription(
        #ACTION 
        [action_declare_launch_node,
         action_robot_publisher_node,
         action_joint_publisher_node,
         action_rviz_publisher_node]
    )
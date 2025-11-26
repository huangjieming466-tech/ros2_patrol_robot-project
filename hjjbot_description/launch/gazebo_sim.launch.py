import launch
import launch_ros
from ament_index_python import get_package_share_directory
from launch.event_handlers import OnProcessExit
import os

def generate_launch_description():
    #get share  path 
    urdf_package_path=get_package_share_directory('hjjbot_description')
    default_xacro_path=os.path.join(urdf_package_path,'URDF','hjjbot/hjjrobot.urdf.xacro')
    #default_rviz_path=os.path.join(urdf_package_path,'config','display_launch_model.rviz')
    default_gazebo_world_path=os.path.join(urdf_package_path,'world','custom_room.world')
    #declare urdf parameters to change path coveniently

    action_declare_launch_node=launch.actions.DeclareLaunchArgument(
        name='model',default_value=str(default_xacro_path),description='loading model file'
    )

    #through path to gain content from file
    substitutions_command_result=launch.substitutions.Command(['xacro ',launch.substitutions.LaunchConfiguration('model')])
    robot_description_value=launch_ros.parameter_descriptions.ParameterValue(substitutions_command_result,value_type=str)

    action_robot_publisher_node=launch_ros.actions.Node(package='robot_state_publisher',
                                                        executable='robot_state_publisher',
                                                        parameters=[{'robot_description':robot_description_value}]
                                                        
                                                        )

    action_gazebo_launch_node=launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource(
            [get_package_share_directory('gazebo_ros'),'/launch','/gazebo.launch.py']
        ),
        launch_arguments=[('world',default_gazebo_world_path),('verbose','true')]

    )

    action_spawn_entity=launch_ros.actions.Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic','/robot_description','-entity','hjjbot']

    )


    # action_rviz_publisher_node=launch_ros.actions.Node(package='rviz2',
    #                                                     executable='rviz2',
    #                                                     arguments=['-d',default_rviz_path]
    #                                                     )
    
    action_load_joint_state_controller=launch.actions.ExecuteProcess(
        cmd='ros2 control load_controller hjjbot_joint_state_broadcast --set-state active'.split(' '),
        output='screen'
    )

    # action_load_effort_controller=launch.actions.ExecuteProcess(
    #     cmd='ros2 control load_controller hjjbot_effort_controller --set-state active'.split(' '),
    #     output='screen'
    # )

    action_load_diff_drive_controller=launch.actions.ExecuteProcess(
        cmd='ros2 control load_controller hjjbot_diff_drive_controller --set-state active'.split(' '),
        output='screen'
    )




    return launch.LaunchDescription([
        #ACTION 
        action_declare_launch_node,
        action_robot_publisher_node,
        action_gazebo_launch_node,
        action_spawn_entity,
        #action_rviz_publisher_node,
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=action_spawn_entity,
                on_exit=[action_load_joint_state_controller],
            )
        ),

        # launch.actions.RegisterEventHandler(
        #     event_handler=launch.event_handlers.OnProcessExit(
        #         target_action=action_load_joint_state_controller,
        #         on_exit=[action_load_effort_controller],
                
         
        #     )
        # ),
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                 target_action=action_load_joint_state_controller,
                 on_exit=[action_load_diff_drive_controller],
                
         
             )
         ),
    ])
import launch
import launch_ros
from ament_index_python import get_package_share_directory
from launch.event_handlers import OnProcessExit
import os

def generate_launch_description():
    #get share  path 
    autopartol_robot_path=get_package_share_directory('autopartol_robot')
    default_config_path=os.path.join(autopartol_robot_path,'config','partol_control.yaml')
    
  

    action_partol_node=launch_ros.actions.Node(package='autopartol_robot',
                                                        executable='partol_node',
                                                        output='screen',
                                                        parameters=[default_config_path]
                                                        
                                                        )

   

    action_speaker_node=launch_ros.actions.Node(package='autopartol_robot',
                                                        executable='speaker',
                                                        output='screen',
                                                        
                                                        
                                                        )




    return launch.LaunchDescription([
        #ACTION 
        action_partol_node,
        action_speaker_node,
       
        ]
        )

     
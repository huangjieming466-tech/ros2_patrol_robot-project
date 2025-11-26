import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener,Buffer #publish static 
import rclpy.time
from tf_transformations import euler_from_quaternion 
import math


class ListenTF(Node):
    def __init__(self):
        super().__init__('dynamic_tf')
        self.buffer=Buffer()
        self.listener_ =TransformListener(self.buffer,self)
        
        self.timer=self.create_timer(1,self.get_transform)


    def get_transform(self):
        """
        check tf

        """
        try:
            result=self.buffer.lookup_transform('map','base_footprint',rclpy.time.Time(seconds=0.0),rclpy.time.Duration(seconds=1.0))
            transform=result.transform
            self.get_logger().info(f'translation: {transform.translation}')
            self.get_logger().info(f'rotation:{transform.rotation}')
            rotation_euler=euler_from_quaternion([
            transform.rotation.x,
            transform.rotation.y,
            transform.rotation.z,
            transform.rotation.w]
                                                 )
            self.get_logger().info(f'euler_rotation:{rotation_euler}')

        except Exception as e:
            self.get_logger().warn(f'ERROR! result:{e}')
        

            


       

def main():
    rclpy.init()
    node=ListenTF()
    rclpy.spin(node)
    rclpy.shutdown()
    
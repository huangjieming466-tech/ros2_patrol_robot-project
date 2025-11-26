from geometry_msgs.msg import PoseStamped,Pose
from nav2_simple_commander.robot_navigator import BasicNavigator,TaskResult
from rclpy.node import Node
from tf2_ros import TransformListener,Buffer #publish static position listener
import rclpy.time
from tf_transformations import euler_from_quaternion,quaternion_from_euler #euler to quaternion ,quaternion to euler
import math
import rclpy
from autopartol_interface.srv import SpeechText
import time
from cv_bridge import CvBridge  #transformation form
import cv2
from sensor_msgs.msg import Image

class partol_node(BasicNavigator):
    def __init__(self,node_name='partol_node'):
        super().__init__(node_name)
        # declare parameter
        self.declare_parameter('init_pose_point',[0.0,0.0,0.0])
        self.declare_parameter('target_pose_point',[0.0,0.0,0.0, 1.0,1.0,1.57])
        self.declare_parameter('image_save_path','')
        self.init_point=self.get_parameter('init_pose_point').value
        self.target_point=self.get_parameter('target_pose_point').value
        self.image_path=self.get_parameter('image_save_path').value

        self.buffer=Buffer()
        self.listener_ =TransformListener(self.buffer,self)

        self.speech_client=self.create_client(SpeechText,'speech_txt')
        self.cv_bridge=CvBridge()
        self.latest_image=None
        self.img_sub_=self.create_subscription(Image,'/camera_sensor/image_raw',self.image_callback,1)
        

    def image_callback(self,msg):
        self.latest_image=msg


    def save_image(self):
        if self.latest_image is not None:
            pose=self.get_current_pose()
            cv_image=self.cv_bridge.imgmsg_to_cv2(self.latest_image)
            cv2.imwrite(
                f'{self.image_path}img_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}.png',cv_image
            )

    def get_pose_by_xyyaw(self,x,y,yaw):
        """return posestamped subject
        for nav need pose from quaternion 
        need to transform
        
        """
        pose=PoseStamped()
        pose.header.frame_id='map'
        pose.pose.position.x=x
        pose.pose.position.y=y
        qua=quaternion_from_euler(0,0,yaw)
        # return order to quaternion x y z w 
        pose.pose.orientation.x=qua[0]
        pose.pose.orientation.y=qua[1]
        pose.pose.orientation.z=qua[2]
        pose.pose.orientation.w=qua[3]
        return pose
    

    def init_robot_pose(self):
        """ init robot pose"""
        self.init_point=self.get_parameter('init_pose_point').value
        init_pose=self.get_pose_by_xyyaw(self.init_point[0],self.init_point[1],
                                          self.init_point[2])
        self.setInitialPose(init_pose)
        self.waitUntilNav2Active() #wait navigation ready


    def get_target_point(self):
        """  by parameter get target group"""
        points=[]
        self.target_point=self.get_parameter('target_pose_point').value
        for index in range(int(len(self.target_point)/3)): 
            x=self.target_point[index*3]
            y=self.target_point[index*3+1]
            yaw=self.target_point[index*3+2]
            points.append([x,y,yaw])
            self.get_logger().info(f'print target point:{index+1}, positon {x,y,yaw}')
        return points
    

    def nav_to_pose(self,target_point):
        """  by target point to navigate to pose """
        self.goToPose(target_point)
        while not self.isTaskComplete():
            feedback=self.getFeedback()
            self.get_logger().info(
            f'remaining distance: {feedback.distance_remaining},remaining time:{feedback.estimated_time_remaining.sec}'
            )
        result=self.getResult()
        self.get_logger().info(f'navigation result: {result}')

    def get_current_pose(self):
        """get robot current pose"""
        while rclpy.ok():

            try:
                result=self.buffer.lookup_transform('map','base_footprint',rclpy.time.Time(seconds=0.0),rclpy.time.Duration(seconds=1.0))
                transform=result.transform
                self.get_logger().info(f'translation: {transform.translation}')
                self.get_logger().info(f'rotation: {transform.rotation}')
               
                return transform
            except Exception as e:
                self.get_logger().warn(f'ERROR! result:{e}')


    def speech_text(self, text):
        # to use service request to speech
        while not self.speech_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info(f'waiting for service to be online')
        request=SpeechText.Request()
        request.text=text
        future=self.speech_client.call_async(request)
        rclpy.spin_until_future_complete(self,future)
        if future.result is not None:
            response =future.result()

            if response.result==True:
                self.get_logger().info(f"speech read sucessfully")

            else:
                self.get_logger().info(f"speech read failed")
        else:
             self.get_logger().warn(f"service request failed")




def main():
    rclpy.init()
    partol=partol_node()
    partol.speech_text('initiating position')
    partol.init_robot_pose()
    partol.speech_text('position initilized complete')
    time.sleep(3)
    partol.speech_text('begin to navigate')
    time.sleep(3)

    while rclpy.ok():
        points=partol.get_target_point()
        for point in points:
            x,y,yaw=point[0],point[1],point[2]
            target_pose=partol.get_pose_by_xyyaw(x,y,yaw)
            partol.speech_text(f'ready to navigate to position {x},{y}')
            partol.nav_to_pose(target_pose)
            partol.speech_text(f'already get to position {x},{y} preparing to save image')
            partol.save_image()
            partol.speech_text(f'already saved image ')


    rclpy.shutdown()

    
    




from rclpy.node import Node
import rclpy
from autopartol_interface.srv import SpeechText
import espeakng


class Speaker(Node):
    def __init__(self):
        super().__init__('speaker')
        self.speech_service_=self.create_service(SpeechText,'speech_txt',self.speech_text_callback)
        self.speaker=espeakng.ESpeakNG()
        self.speaker.voice='en'

    def speech_text_callback(self,request,response):
        self.get_logger().info(f'ready to read : {request.text} ')
        self.speaker.say(request.text)
        
        response.result=True
        return response
    

def main():
    rclpy.init()
    node=Speaker()
    rclpy.spin(node)
    rclpy.shutdown()
        



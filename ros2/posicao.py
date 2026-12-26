import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from px4_msgs.msg import VehicleLocalPosition


class Posicao(Node):
    def __init__(self):
        super().__init__('posicao')
        self.create_subscription(
            VehicleLocalPosition,
            '/fmu/out/vehicle_local_position_v1',
            self.processa_mensagem,
            qos_profile_sensor_data)          # PX4 publica em best effort

    def processa_mensagem(self, mensagem):
        leste, norte, cima = mensagem.y, mensagem.x, -mensagem.z
        self.get_logger().info(
            f'leste {leste:6.1f}  norte {norte:6.1f}  cima {cima:6.1f}',
            throttle_duration_sec=1.0)


rclpy.init()
try:
    rclpy.spin(Posicao())
except (KeyboardInterrupt, ExternalShutdownException):
    pass
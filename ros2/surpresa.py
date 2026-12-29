"""Surpresa: um poste surge na quina, a tantos metros do drone.

Uso: python3 surpresa.py 2.5
"""
import sys

import rclpy
from px4_msgs.msg import VehicleLocalPosition
from rclpy.qos import qos_profile_sensor_data
from ros_gz_interfaces.srv import SpawnEntity

QUINA = -11.5  # norte: onde o poste surge, na linha em que o drone vem
DISTANCIA = float(sys.argv[1])  # m entre os dois quando ele surge
POSTE = """<sdf version="1.9"><model name="surpresa"><static>true</static><link name="l">
<collision name="c"><geometry><box><size>0.4 0.4 10</size></box></geometry></collision>
<visual name="v"><geometry><box><size>0.4 0.4 10</size></box></geometry></visual>
</link></model></sdf>"""

rclpy.init()
no = rclpy.create_node("surpresa")
cria = no.create_client(SpawnEntity, "/world/walls/create")
pos = [0.0, 0.0]


def recebe(m):
    pos[:] = m.y, m.x  # leste, norte


no.create_subscription(
    VehicleLocalPosition,
    "/fmu/out/vehicle_local_position_v1",
    recebe,
    qos_profile_sensor_data,
)
if not cria.wait_for_service(timeout_sec=10):
    raise SystemExit("sem ligação com o Gazebo: o serviço camera está no ar?")
print("à espera do drone na quina")
while not (pos[1] < QUINA + DISTANCIA and pos[0] < 5):
    rclpy.spin_once(no)
pedido = SpawnEntity.Request()
pedido.entity_factory.name = "surpresa"
pedido.entity_factory.sdf = POSTE
leste, norte = pos[0], QUINA
lugar = pedido.entity_factory.pose.position
lugar.x, lugar.y, lugar.z = leste, norte, 5.0
cria.call_async(pedido)  # a resposta não volta pela ponte: não espere por ela
rclpy.spin_once(no, timeout_sec=1)
print(f"poste em E{leste:.1f} N{norte:.1f}, drone em E{pos[0]:.1f} N{pos[1]:.1f}")

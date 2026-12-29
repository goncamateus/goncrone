"""Vigia: a velocidade do voo, e quanto ele anda para onde a câmera não olha.

Só escuta, não comanda.
"""
import math

import rclpy
from px4_msgs.msg import VehicleLocalPosition
from rclpy.executors import ExternalShutdownException
from rclpy.qos import qos_profile_sensor_data

MEIA_VISTA = 36  # graus para cada lado do nariz
andou = cego = 0.0  # metros
antes = None
velocidades = []  # m/s, com o drone no alto


def recebe(m):
    global andou, cego, antes
    agora = (m.y, m.x)  # leste, norte
    if m.z < -4:
        velocidades.append(math.hypot(m.vx, m.vy))
    if antes is None or math.dist(antes, agora) >= 0.1:
        if antes is not None:
            passo = math.dist(antes, agora)
            rumo = math.atan2(agora[0] - antes[0], agora[1] - antes[1])
            desvio = abs(math.degrees(math.remainder(rumo - m.heading, math.tau)))
            andou += passo
            if desvio > MEIA_VISTA:
                cego += passo
                print(f"  às cegas em E{m.y:.1f} N{m.x:.1f}: {desvio:.0f} graus do nariz")
        antes = agora


rclpy.init()
no = rclpy.create_node("vigia")
no.create_subscription(
    VehicleLocalPosition,
    "/fmu/out/vehicle_local_position_v1",
    recebe,
    qos_profile_sensor_data,
)
try:
    rclpy.spin(no)
except (KeyboardInterrupt, ExternalShutdownException):
    pass
print(f"andou {andou:.1f} m, {cego:.1f} m às cegas")
if velocidades:
    velocidades.sort()
    meio, topo = (velocidades[int(len(velocidades) * f)] for f in (0.5, 0.95))
    print(f"velocidade típica {meio:.1f} m/s, nos trechos rápidos {topo:.1f} m/s")

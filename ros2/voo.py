import math
import os

import numpy as np
import rclpy
from geometry_msgs.msg import PoseStamped
from mapa import anota
from mapa3d import anota as anota3d
from mostra import caminho, grade, pose
from mostra3d import grade as grade3d, nuvem
from nav_msgs.msg import OccupancyGrid, Path
from planejador import ALTURA, livre, planeja
from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleAttitude,
    VehicleCommand,
    VehicleLocalPosition,
    VehicleStatus,
)
from rclpy.clock import Clock, ClockType
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, LaserScan, PointCloud2

NAN = float("nan")
OLHA = math.radians(25)  # nariz mais torto que isto: para e gira


def enu_para_ned(leste, norte, cima):
    return [float(norte), float(leste), -float(cima)]


class Voo(Node):
    def __init__(self):
        super().__init__("voo")
        self.atual = 0  # índice do ponto que estamos buscando
        self.ciclos = 0
        self.ciclos_sem_pos = 0
        self.ciclos_sem_lidar = 0
        self.ciclos_sem_imagem = 0
        self.pos = None
        self.proa = None
        self.status = None
        self.no_comando = False
        self.scan = None
        self.sem_rota = False
        self.parado = None  # onde esperar, quando não há rota
        self.imagem = None
        self.q = None  # orientação completa, do corpo para NED
        self.olhando = None  # onde parou para girar o nariz
        self.is_depth_camera = "depth" in os.getenv("PX4_SIM_MODEL")
        self.rota = planeja()

        self.create_publishers()
        self.create_subscriptions()

        # 10 vezes por segundo, em um relógio que nunca volta no tempo
        self.create_timer(
            0.1, self.ciclo, clock=Clock(clock_type=ClockType.STEADY_TIME)
        )

    def create_publishers(self):
        self.modo_pub = self.create_publisher(
            OffboardControlMode, "/fmu/in/offboard_control_mode", 10
        )
        self.alvo_pub = self.create_publisher(
            TrajectorySetpoint, "/fmu/in/trajectory_setpoint", 10
        )
        self.comando_pub = self.create_publisher(
            VehicleCommand, "/fmu/in/vehicle_command", 10
        )
        self.drone_pub = self.create_publisher(PoseStamped, "/drone", 1)
        self.rota_pub = self.create_publisher(Path, "/rota", 1)
        self.mapa_pub = self.create_publisher(OccupancyGrid, "/mapa", 1)

        if self.is_depth_camera:
            self.nuvem_pub = self.create_publisher(PointCloud2, "/nuvem", 1)

    def create_subscriptions(self):
        self.create_subscription(
            VehicleLocalPosition,
            "/fmu/out/vehicle_local_position_v1",
            self.recebe_pos,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            VehicleStatus,
            "/fmu/out/vehicle_status_v4",
            self.recebe_status,
            qos_profile_sensor_data,
        )
        if self.is_depth_camera:
            self.create_subscription(
                Image, "/depth_camera", self.recebe_imagem, qos_profile_sensor_data
            )
            self.create_subscription(
                VehicleAttitude,
                "/fmu/out/vehicle_attitude",
                self.recebe_atitude,
                qos_profile_sensor_data,
            )
        else:
            self.create_subscription(
                LaserScan, "/scan", self.recebe_scan, qos_profile_sensor_data
            )

    def mostra(self):
        """Publica o que o RViz desenha."""
        if self.is_depth_camera:
            self.nuvem_pub.publish(nuvem())
            self.mapa_pub.publish(grade3d())
        else:
            self.mapa_pub.publish(grade())
        norte, leste, baixo = self.pos
        self.rota_pub.publish(caminho(self.rota[self.atual :]))
        self.drone_pub.publish(pose(leste, norte, -baixo, self.proa))

    def recebe_pos(self, m):
        self.pos = [m.x, m.y, m.z]  # NED
        self.proa = m.heading
        self.ciclos_sem_pos = 0

    def recebe_status(self, m):
        self.status = m

    def recebe_scan(self, mensagem):
        self.scan = mensagem
        self.ciclos_sem_lidar = 0

    def recebe_imagem(self, m):
        self.ciclos_sem_imagem = 0
        if self.pos is None or self.q is None:
            return
        imagem = np.frombuffer(m.data, np.float32).reshape(m.height, m.width)
        self.imagem = imagem, self.pos, self.q  # e de onde ela foi tirada

    def recebe_atitude(self, m):
        self.q = m.q

    def envia_comando_drone(self, comando, param1=0.0, param2=0.0):
        self.comando_pub.publish(
            VehicleCommand(
                command=comando,
                param1=param1,
                param2=param2,
                target_system=1,
                target_component=1,
                source_system=1,
                source_component=1,
                from_external=True,
            )
        )

    def vivo(self):
        if self.pos is None or self.status is None:
            return False
        # 1. Prova de vida e alvo, em todo ciclo
        if self.is_depth_camera:
            self.ciclos_sem_imagem += 1
        else:
            self.ciclos_sem_lidar += 1
        self.ciclos += 1
        self.ciclos_sem_pos += 1

        if self.ciclos_sem_pos > 10:
            self.get_logger().error("Enlace mudo, saindo")
            raise SystemExit
        return True

    def sensores_mudos(self):
        if self.ciclos_sem_imagem > 10:
            self.get_logger().info("Camera de profundidade muda, pairando...")
            return True
        if self.ciclos_sem_lidar > 10:
            self.get_logger().info("LIDAR mudo, pairando...")
            return True
        return False

    def checa_sensores(self, baixo):
        if self.is_depth_camera:
            if self.imagem is None or self.q is None:
                return False
        else:
            if self.scan is None or -baixo < ALTURA - 2:
                return False
        return True

    def anota_rota(self):
        """Anota o que o lidar viu."""
        norte, leste, baixo = self.pos
        if not self.checa_sensores(baixo):
            return

        anota3d(*self.imagem) if self.is_depth_camera else anota(
            self.scan, leste, norte, self.proa
        )

    def tenho_caminho(self):
        barrada = not all(livre((l, n)) for l, n, _ in self.rota[self.atual :])
        return not (barrada or self.sem_rota)

    def replaneja(self):
        norte, leste, _ = self.pos
        try:
            self.rota, self.atual = planeja(leste, norte), 0
            self.sem_rota = False
            aviso = f"rota barrada, nova com {len(self.rota)} pontos"
        except RuntimeError:
            if not self.sem_rota:
                self.parado = self.pos
            self.sem_rota = True
            aviso = "sem rota, esperando abrir"
        self.get_logger().info(aviso, throttle_duration_sec=2.0)

    def trata_direcao_proa(self):
        """Proa que aponta o nariz 2 m adiante na rota."""
        l, n, _ = self.rota[min(self.atual + 4, len(self.rota) - 1)]
        norte, leste, _ = self.pos
        if math.dist((l, n), (leste, norte)) < 1.0:
            return NAN  # perto demais para ter direção: mantém a proa
        return math.atan2(l - leste, n - norte)

    def rumo(self):
        """Direção do próximo ponto da rota, como proa."""
        l, n, _ = self.rota[self.atual]
        norte, leste, _ = self.pos
        if math.dist((l, n), (leste, norte)) < 0.3:
            return NAN  # em cima do ponto não há direção: mantém a proa
        return math.atan2(l - leste, n - norte)

    def trata_alvo(self):
        if self.sem_rota:  # gira, procurando
            return self.parado, math.remainder(self.proa + 0.5, math.tau)
        rumo = self.rumo()
        if abs(math.remainder(rumo - self.proa, math.tau)) > OLHA:
            self.olhando = self.olhando or self.pos  # guarda só a primeira
            return self.olhando, rumo
        self.olhando = None
        return enu_para_ned(*self.rota[self.atual]), rumo

    def define_trajetoria(self):
        self.anota_rota()
        if not self.tenho_caminho():
            self.replaneja()
        alvo, proa = self.trata_alvo()
        self.alvo_pub.publish(
            TrajectorySetpoint(
                position=alvo,
                velocity=[NAN] * 3,
                acceleration=[NAN] * 3,
                yaw=proa,
                yawspeed=NAN,
            )
        )
        return alvo

    def pede_comando(self, offboard, armado):
        if not self.no_comando:
            if offboard and armado:
                self.no_comando = True
                self.get_logger().info("no comando")
            elif self.ciclos % 10 == 0 and self.status.pre_flight_checks_pass:
                self.envia_comando_drone(
                    VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0
                )
                self.envia_comando_drone(
                    VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0
                )
            return False
        return True

    def checa_comando(self, offboard, armado):
        if not (offboard and armado):
            self.get_logger().warning("perdi o comando, saindo")
            raise SystemExit

    def node_comandando(self):
        offboard = self.status.nav_state == VehicleStatus.NAVIGATION_STATE_OFFBOARD
        armado = self.status.arming_state == VehicleStatus.ARMING_STATE_ARMED
        if not self.pede_comando(offboard, armado):
            return False
        self.checa_comando(offboard, armado)
        return True

    def trata_objetivo(self, alvo):
        if self.sem_rota or self.olhando:
            return
        if not self.sem_rota and math.dist(self.pos, alvo) < 1.0:
            self.get_logger().info(f"cheguei em {self.rota[self.atual]}")
            self.atual += 1
            if self.atual == len(self.rota):
                self.envia_comando_drone(VehicleCommand.VEHICLE_CMD_NAV_LAND)
                self.get_logger().info("fim da rota, pousando")
                raise SystemExit

    def ciclo(self):

        if not self.vivo():
            return

        self.modo_pub.publish(OffboardControlMode(position=True))

        if self.sensores_mudos():
            return

        alvo = self.define_trajetoria()

        self.mostra()

        if not self.node_comandando():
            return

        self.trata_objetivo(alvo)


rclpy.init()
try:
    rclpy.spin(Voo())
except (KeyboardInterrupt, ExternalShutdownException, SystemExit):
    pass

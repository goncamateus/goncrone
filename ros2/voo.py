import math
import rclpy
from rclpy.clock import Clock, ClockType
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleCommand,
    VehicleLocalPosition,
    VehicleStatus,
)
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
from sensor_msgs.msg import LaserScan

from mapa import anota
from mostra import caminho, grade, pose
from planejador import ALTURA, livre, planeja

NAN = float("nan")


def enu_para_ned(leste, norte, cima):
    return [float(norte), float(leste), -float(cima)]


class Voo(Node):
    def __init__(self):
        super().__init__("voo")
        self.rota = planeja()
        self.atual = 0  # índice do ponto que estamos buscando
        self.ciclos = 0
        self.ciclos_sem_pos = 0
        self.ciclos_sem_lidar = 0
        self.pos = None
        self.proa = None
        self.status = None
        self.no_comando = False
        self.scan = None
        self.sem_rota = False
        self.parado = None  # onde esperar, quando não há rota

        self.modo = self.create_publisher(
            OffboardControlMode, "/fmu/in/offboard_control_mode", 10
        )
        self.alvo = self.create_publisher(
            TrajectorySetpoint, "/fmu/in/trajectory_setpoint", 10
        )
        self.comando = self.create_publisher(
            VehicleCommand, "/fmu/in/vehicle_command", 10
        )
        self.pub_mapa = self.create_publisher(OccupancyGrid, "/mapa", 1)
        self.pub_rota = self.create_publisher(Path, "/rota", 1)
        self.pub_drone = self.create_publisher(PoseStamped, "/drone", 1)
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
        self.create_subscription(
            LaserScan, "/scan", self.recebe_scan, qos_profile_sensor_data
        )
        # 10 vezes por segundo, em um relógio que nunca volta no tempo
        self.create_timer(
            0.1, self.ciclo, clock=Clock(clock_type=ClockType.STEADY_TIME)
        )

    def mostra(self):
        """Publica o que o RViz desenha."""
        norte, leste, baixo = self.pos
        self.pub_mapa.publish(grade())
        self.pub_rota.publish(caminho(self.rota[self.atual :]))
        self.pub_drone.publish(pose(leste, norte, -baixo, self.proa))

    def recebe_pos(self, m):
        self.pos = [m.x, m.y, m.z]  # NED
        self.proa = m.heading
        self.ciclos_sem_pos = 0

    def recebe_status(self, m):
        self.status = m

    def recebe_scan(self, mensagem):
        self.scan = mensagem
        self.ciclos_sem_lidar = 0

    def para_onde_vou(self):
        """Proa que aponta o nariz 2 m adiante na rota."""
        l, n, _ = self.rota[min(self.atual + 4, len(self.rota) - 1)]
        norte, leste, _ = self.pos
        if math.dist((l, n), (leste, norte)) < 1.0:
            return NAN  # perto demais para ter direção: mantém a proa
        return math.atan2(l - leste, n - norte)

    def ve(self):
        """Anota o que o lidar viu. Se a rota foi barrada, faz outra."""
        norte, leste, baixo = self.pos
        if self.scan is None or -baixo < ALTURA - 2:
            return  # perto do chão, o próprio chão parece muro
        anota(self.scan, leste, norte, self.proa)
        barrada = not all(livre((l, n)) for l, n, _ in self.rota[self.atual :])
        if not (barrada or self.sem_rota):
            return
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

    def ciclo(self):
        if self.pos is None or self.status is None:
            return
        # 1. Prova de vida e alvo, em todo ciclo
        self.ciclos_sem_lidar += 1
        self.ciclos += 1
        self.ciclos_sem_pos += 1

        if self.ciclos_sem_pos > 10:
            self.get_logger().error("Enlace mudo, saindo")
            raise SystemExit

        self.modo.publish(OffboardControlMode(position=True))
        if self.ciclos_sem_lidar > 10:
            self.get_logger().info("LIDAR mudo, pairando...")
            return
        self.ve()
        if self.ciclos % 5 == 0:
            self.mostra()
        if self.sem_rota:
            alvo = self.parado
            proa = math.remainder(self.proa + 0.5, math.tau)  # gira, procurando
        else:
            alvo = enu_para_ned(*self.rota[self.atual])
            proa = self.para_onde_vou()
        self.alvo.publish(
            TrajectorySetpoint(
                position=alvo,
                velocity=[NAN] * 3,
                acceleration=[NAN] * 3,
                yaw=proa,
                yawspeed=NAN,
            )
        )

        # 2. Pede o comando, até o PX4 aceitar
        offboard = self.status.nav_state == VehicleStatus.NAVIGATION_STATE_OFFBOARD
        armado = self.status.arming_state == VehicleStatus.ARMING_STATE_ARMED
        if not self.no_comando:
            if offboard and armado:
                self.no_comando = True
                self.get_logger().info("no comando")
            elif self.ciclos % 10 == 0 and self.status.pre_flight_checks_pass:
                self.envia(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)
                self.envia(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
            return

        # 3. Alguém assumiu? Solta o drone e sai
        if not (offboard and armado):
            self.get_logger().warning("perdi o comando, saindo")
            raise SystemExit

        # 4. Chegou? Próximo ponto; no fim da rota, pousa
        if not self.sem_rota and math.dist(self.pos, alvo) < 1.0:
            self.get_logger().info(f"cheguei em {self.rota[self.atual]}")
            self.atual += 1
            if self.atual == len(self.rota):
                self.envia(VehicleCommand.VEHICLE_CMD_NAV_LAND)
                self.get_logger().info("fim da rota, pousando")
                raise SystemExit

    def envia(self, comando, param1=0.0, param2=0.0):
        self.comando.publish(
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


rclpy.init()
try:
    rclpy.spin(Voo())
except (KeyboardInterrupt, ExternalShutdownException, SystemExit):
    pass

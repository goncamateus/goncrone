"""Traduz o mapa, a rota e o drone para as mensagens que o RViz desenha."""
import math
from array import array

from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path

from mapa import CELULA, NOTAS
from planejador import LIMITE

LADO = int(2 * LIMITE / CELULA) + 1  # células em cada lado do desenho


def grade():
    """-1 = nunca vista, 0 = livre, 100 = ocupada."""
    m = OccupancyGrid()
    m.header.frame_id = "map"
    m.info.resolution = CELULA
    m.info.width = m.info.height = LADO
    m.info.origin.position.x = m.info.origin.position.y = -LIMITE - CELULA / 2
    dados = array("b", [-1]) * (LADO * LADO)
    for (l, n), nota in NOTAS.items():
        coluna, linha = l + LADO // 2, n + LADO // 2
        if 0 <= coluna < LADO and 0 <= linha < LADO:
            dados[linha * LADO + coluna] = 100 if nota > 0 else 0
    m.data = dados
    return m


def pose(leste, norte, cima, proa=math.pi / 2):
    p = PoseStamped()
    p.header.frame_id = "map"
    p.pose.position.x, p.pose.position.y = float(leste), float(norte)
    p.pose.position.z = float(cima)
    giro = math.pi / 2 - proa  # da bússola para a matemática
    p.pose.orientation.z = math.sin(giro / 2)
    p.pose.orientation.w = math.cos(giro / 2)
    return p


def caminho(pontos):
    m = Path()
    m.header.frame_id = "map"
    m.poses = [pose(*p) for p in pontos]
    return m

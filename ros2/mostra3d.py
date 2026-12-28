"""Traduz o mapa 3D para as mensagens que o RViz desenha."""
import numpy as np
from nav_msgs.msg import OccupancyGrid
from sensor_msgs.msg import PointCloud2, PointField

from mapa3d import CELULA, LADO, NOTAS, ORIGEM, camadas
from planejador import LIMITE


def grade():
    """O mapa visto pelo planejador: -1 = nunca visto, 0 = livre, 100 = ocupado."""
    m = OccupancyGrid()
    m.header.frame_id = "map"
    m.info.resolution = CELULA
    m.info.width = m.info.height = LADO
    m.info.origin.position.x = m.info.origin.position.y = -LIMITE - CELULA / 2
    faixa = NOTAS[:, :, camadas()]
    dados = np.where((faixa != 0).any(axis=2), 0, -1)
    dados[(faixa > 0).any(axis=2)] = 100
    m.data = dados.T.ravel().tolist()
    return m


def nuvem():
    """O centro de cada cubo ocupado, sem o chão."""
    indices = np.argwhere(NOTAS > 0)
    pontos = (ORIGEM + indices * CELULA).astype(np.float32)
    pontos = pontos[pontos[:, 2] > 0.5]
    m = PointCloud2(height=1, width=len(pontos), point_step=12, is_dense=True)
    m.header.frame_id = "map"
    m.row_step = 12 * len(pontos)
    m.fields = [
        PointField(name=n, offset=4 * i, datatype=PointField.FLOAT32, count=1)
        for i, n in enumerate("xyz")
    ]
    m.data = pontos.tobytes()
    return m

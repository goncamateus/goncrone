import math

import numpy as np

from planejador import ALTURA, LIMITE, MARGEM, PASSO, PROIBIDO

LARGURA, LINHAS, FOCO = 640, 480, 432.5  # da câmera, em pixels
SALTO = 16  # usa 1 pixel a cada 16, nos dois sentidos: 40 x 30 raios
CAMERA = np.array([0.13, 0, -0.02])  # onde ela fica no drone: frente, direita, baixo
ALCANCE = 10  # m
CELULA = 0.25  # m; lado de cada cubo do mapa
BATEU, PASSOU = 3, -1  # quanto cada raio muda a nota do cubo
PISO, TETO = -5, 10  # limites da nota
FOLGA = 0.75  # m; o que estiver mais acima ou abaixo do drone não atrapalha

# O mapa: uma nota por cubo. Positiva: ocupado. Zero: nunca visto
LADO = 2 * round(LIMITE / CELULA) + 1
ORIGEM = np.array([-LIMITE, -LIMITE, -1])  # leste, norte, cima do cubo [0, 0, 0]
NOTAS = np.zeros((LADO, LADO, 45), np.int8)
ALTURAS = ORIGEM[2] + CELULA * np.arange(NOTAS.shape[2])  # de cada camada


def direcoes():
    """Para onde olha cada pixel usado: (frente, direita, baixo), com frente = 1."""
    v, u = np.mgrid[SALTO // 2 : LINHAS : SALTO, SALTO // 2 : LARGURA : SALTO]
    frente = np.ones(u.size)
    direita = (u.ravel() - LARGURA / 2) / FOCO
    baixo = (v.ravel() - LINHAS / 2) / FOCO
    return np.column_stack([frente, direita, baixo])


def rotacao(q):
    """Matriz que leva do corpo (frente, direita, baixo) a NED. q vem do PX4."""
    w, x, y, z = q
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )


def corpo_para_mundo(pontos, pos, q):
    """De (frente, direita, baixo) no drone a (leste, norte, cima) no mundo."""
    rotacionado = pontos @ rotacao(q).T
    ned = rotacionado + pos
    return ned[:, [1, 0, 2]] * [1, 1, -1]


def camadas():
    """Quais camadas do mapa podem atingir o drone, que voa em ALTURA?"""
    return np.abs(ALTURAS - ALTURA) <= FOLGA


DIRECOES = direcoes()
PASSOS = np.arange(0, ALCANCE, 0.2)  # m; onde conferir cada raio


def cubos(pontos, pos, q):
    """Índices dos cubos que contêm os pontos, sem os que caem fora do mapa."""
    indices = np.rint((corpo_para_mundo(pontos, pos, q) - ORIGEM) / CELULA).astype(int)
    dentro = ((indices >= 0) & (indices < NOTAS.shape)).all(axis=1)
    return tuple(indices[dentro].T)


def anota(imagem, pos, q):
    """Atualiza o mapa com uma imagem: onde cada raio bateu e por onde passou."""
    frente = imagem[SALTO // 2 :: SALTO, SALTO // 2 :: SALTO].ravel()
    bateu = CAMERA + DIRECOES * np.where(frente < ALCANCE, frente, np.nan)[:, None]
    bateu = bateu[np.isfinite(bateu).all(axis=1)]
    raio, passo = np.nonzero(PASSOS < frente[:, None])
    passou = CAMERA + DIRECOES[raio] * PASSOS[passo][:, None]

    muda = np.zeros_like(NOTAS)
    muda[cubos(passou, pos, q)] = PASSOU
    muda[cubos(bateu, pos, q)] = BATEU  # por último: na dúvida, vale o que bateu
    np.clip(NOTAS + muda, PISO, TETO, out=NOTAS)
    proibe()


def proibe():
    """Refaz as células proibidas ao planejador: perto de algo na altura do voo."""
    PROIBIDO.clear()
    raio = math.ceil(MARGEM / PASSO)
    ocupado = (NOTAS[:, :, camadas()] > 0).any(axis=2)
    for cl, cn in np.argwhere(ocupado).tolist():
        ponto = cl * CELULA - LIMITE, cn * CELULA - LIMITE
        centro_l, centro_n = (round(v / PASSO) for v in ponto)
        for l in range(centro_l - raio, centro_l + raio + 1):
            for n in range(centro_n - raio, centro_n + raio + 1):
                no = (l * PASSO, n * PASSO)
                if math.dist(no, ponto) <= MARGEM:
                    PROIBIDO.add(no)


if __name__ == "__main__":  # testa sem drone
    AQUI, RETO = [0, 0, -5], [1, 0, 0, 0]  # a 5 m de altura, nivelado, nariz ao norte
    COS, SEN = math.cos(math.radians(5)), math.sin(math.radians(5))

    def confere(nome, certo):
        print("ok  " if certo else "ERRO", nome)

    def leva(q, certo):
        """Um ponto 10 m à frente do drone cai onde deveria?"""
        ponto = corpo_para_mundo(np.array([[10.0, 0, 0]]), AQUI, q)
        return np.allclose(ponto, certo, atol=0.01)

    def tem(cima):
        """Há algum cubo ocupado nesta altura?"""
        return (NOTAS[:, :, round((cima - ORIGEM[2]) / CELULA)] > 0).any()

    parede = np.full((LINHAS, LARGURA), 4.0)  # 4 m à frente, na imagem toda
    nada = np.full((LINHAS, LARGURA), np.inf)
    v = np.arange(LINHAS)[:, None] - LINHAS / 2
    mesa = np.where(v > 0, 2 * FOCO / np.maximum(v, 1), np.inf) * np.ones(LARGURA)

    confere("1: o canto de cima, à esquerda, olha para lá", (DIRECOES[0, 1:] < 0).all())
    borda = math.degrees(math.atan(DIRECOES[:, 1].max()))
    confere("1: a borda da imagem fica a uns 36 graus", 35 < borda < 37)
    confere(
        "2: nariz a leste", leva([math.sqrt(0.5), 0, 0, math.sqrt(0.5)], [10, 0, 5])
    )
    confere("2: nariz 10 graus para baixo", leva([COS, 0, -SEN, 0], [0, 9.85, 3.26]))
    anota(mesa, AQUI, RETO)
    confere("3: a mesa 2 m abaixo entra no mapa", tem(3))
    confere("3: mas não barra o caminho", not PROIBIDO)
    for _ in range(300):
        anota(parede, AQUI, RETO)
    confere("a parede à frente barra", tem(5) and (0, 4) in PROIBIDO)
    for _ in range(15):
        anota(nada, AQUI, RETO)
    confere("a parede saiu: o caminho abre", not PROIBIDO)

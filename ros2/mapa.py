import math

from planejador import MARGEM, PASSO, PROIBIDO

ALCANCE = 10  # m; mais longe, um raio inclinado pode bater no chão
SALTO = 8  # usa 1 a cada 8 raios: um a cada 2 graus


def raio_para_mundo(angulo, distancia, leste, norte, proa):
    """Onde o raio bateu: (leste, norte). Ângulos em radianos."""
    direcao = math.pi / 2 - proa + angulo
    return (
        leste + distancia * math.cos(direcao),
        norte + distancia * math.sin(direcao),
    )


def marca(ponto):
    """Proíbe as células a menos de MARGEM do ponto."""
    centro_l, centro_n = (round(v / PASSO) for v in ponto)
    raio = math.ceil(MARGEM / PASSO)
    for l in range(centro_l - raio, centro_l + raio + 1):
        for n in range(centro_n - raio, centro_n + raio + 1):
            celula = (l * PASSO, n * PASSO)
            if math.dist(celula, ponto) <= MARGEM:
                PROIBIDO.add(celula)


def anota(scan, leste, norte, proa):
    """Põe no mapa tudo o que esta varredura viu."""
    for i in range(0, len(scan.ranges), SALTO):
        distancia = scan.ranges[i]
        if scan.range_min < distancia < ALCANCE:  # inf = nada no caminho
            angulo = scan.angle_min + i * scan.angle_increment
            marca(raio_para_mundo(angulo, distancia, leste, norte, proa))


if __name__ == "__main__":  # testa sem drone
    casos = [  # ângulo do raio, proa, onde o muro está
        ("nariz a leste, raio à frente", 0, math.pi / 2, (4, 0)),
        ("nariz a leste, raio à esquerda", math.pi / 2, math.pi / 2, (0, 4)),
        ("nariz ao norte, raio à frente", 0, 0, (0, 4)),
        ("nariz ao norte, raio à esquerda", math.pi / 2, 0, (-4, 0)),
    ]
    for nome, angulo, proa, certo in casos:
        l, n = raio_para_mundo(angulo, 4, 0, 0, proa)
        ok = math.dist((l, n), certo) < 0.01
        print("ok  " if ok else "ERRO", nome, f"-> leste {l:.1f}, norte {n:.1f}")

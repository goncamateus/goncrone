import math

from planejador import MARGEM, PASSO, PROIBIDO

ALCANCE = 10  # m; mais longe, um raio inclinado pode bater no chão
SALTO = 8  # usa 1 a cada 8 raios: um a cada 2 graus
CELULA = 0.25  # m; lado de cada célula do mapa
BATEU, PASSOU = 3, -1  # quanto cada raio muda a nota da célula
PISO, TETO = -5, 10  # limites da nota

NOTAS = {}  # célula -> nota. Positiva: ocupada. Ausente: nunca vista


def raio_para_mundo(angulo, distancia, leste, norte, proa):
    """Onde o raio bateu: (leste, norte). Ângulos em radianos."""
    direcao = math.pi / 2 - proa + angulo
    return (
        leste + distancia * math.cos(direcao),
        norte + distancia * math.sin(direcao),
    )


def celula(ponto):
    return round(ponto[0] / CELULA), round(ponto[1] / CELULA)


def soma(cel, pontos):
    """Soma pontos à nota da célula, sem passar de PISO nem de TETO."""
    nota_final = max(min(NOTAS.get(cel, 0) + pontos, TETO), PISO)
    NOTAS[cel] = nota_final


def anota(scan, leste, norte, proa):
    """Atualiza o mapa com uma varredura: onde bateu e por onde passou."""
    bateu, passou = set(), set()
    for i in range(0, len(scan.ranges), SALTO):
        angulo = scan.angle_min + i * scan.angle_increment
        distancia = scan.ranges[i]
        if scan.range_min < distancia < ALCANCE:
            bateu.add(celula(raio_para_mundo(angulo, distancia, leste, norte, proa)))
        fim = min(distancia, ALCANCE)  # inf = nada no caminho
        # TODO 2: ponha em passou as células do raio, do drone até fim
        for d_celula in range(int(fim / CELULA)):
            celula_ = celula(
                raio_para_mundo(angulo, d_celula * CELULA, leste, norte, proa)
            )
            passou.add(celula_)

    for cel in bateu:
        soma(cel, BATEU)
    for cel in passou - bateu:  # raios vizinhos discordam? vale o que bateu
        soma(cel, PASSOU)
    proibe()


def proibe():
    """Refaz as células proibidas ao planejador: perto de algo ocupado."""
    PROIBIDO.clear()
    raio = math.ceil(MARGEM / PASSO)
    for (cl, cn), nota in NOTAS.items():
        if nota <= 0:
            continue
        ponto = cl * CELULA, cn * CELULA
        centro_l, centro_n = (round(v / PASSO) for v in ponto)
        for l in range(centro_l - raio, centro_l + raio + 1):
            for n in range(centro_n - raio, centro_n + raio + 1):
                no = (l * PASSO, n * PASSO)
                if math.dist(no, ponto) <= MARGEM:
                    PROIBIDO.add(no)


if __name__ == "__main__":  # testa sem drone
    from types import SimpleNamespace

    def varre(existe, vezes):
        """Drone em (0, 0), nariz a leste. Uma parede a 4 m, ou nada."""
        angulos = [math.radians(g / 4) for g in range(-540, 540)]
        scan = SimpleNamespace(
            range_min=0.1,
            angle_min=angulos[0],
            angle_increment=math.radians(0.25),
            ranges=[
                4 / math.cos(a) if existe and abs(a) < 1 else math.inf for a in angulos
            ],
        )
        for _ in range(vezes):
            anota(scan, 0, 0, math.pi / 2)

    def confere(nome, certo):
        print("ok  " if certo else "ERRO", nome)

    def nota(leste, norte):
        return NOTAS.get(celula((leste, norte)), 0)

    varre(True, 1)
    confere("a parede aparece na primeira varredura", nota(4, 0) > 0)
    confere("o caminho até ela fica livre", nota(2, 0) < 0)
    varre(True, 300)
    confere("300 varreduras depois, continua lá", nota(4, 0) > 0)
    varre(False, 15)
    confere("a parede saiu: some em 15 varreduras", nota(4, 0) <= 0)
    varre(True, 3)
    confere("a parede voltou: reaparece em 3", nota(4, 0) > 0)

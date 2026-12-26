import heapq
import math

# Muros do mundo "walls": centro e tamanho (leste, norte), em metros
MUROS = [
    ((5, 0), (1, 20)),
    ((-3, 5), (10, 1)),
    ((13, -10), (17, 1)),
    ((12, 0), (1, 20)),
]
INICIO, DESTINO, ALTURA = (0, 0), (8.5, -6), 5
PASSO = 0.5  # tamanho da célula da grade
MARGEM = 0.8  # distância mínima até um muro
LIMITE = 25  # a busca não sai deste quadrado


def livre(ponto):
    """O ponto p está a mais de MARGEM de todos os muros?"""
    if max(abs(ponto[0]), abs(ponto[1])) > LIMITE:
        return False
    for (centro_l, centro_n), (tamanho_l, tamanho_n) in MUROS:
        if (
            abs(ponto[0] - centro_l) <= tamanho_l / 2 + MARGEM
            and abs(ponto[1] - centro_n) <= tamanho_n / 2 + MARGEM
        ):
            return False
    return True


def estimativa(ponto):
    """Quanto falta, no mínimo, de p até o destino."""
    return math.dist(ponto, DESTINO)


def vizinhos(ponto):
    for dl in (-PASSO, 0, PASSO):
        for dn in (-PASSO, 0, PASSO):
            vertice = (ponto[0] + dl, ponto[1] + dn)
            if vertice != ponto and livre(vertice):
                yield vertice


def a_estrela():
    custo, veio_de = {INICIO: 0.0}, {}
    fila = [(estimativa(INICIO), INICIO)]
    fechados = set()
    while fila:
        _, p = heapq.heappop(fila)  # o mais promissor
        if p == DESTINO:
            caminho = [p]
            while p in veio_de:  # refaz o caminho de trás para a frente
                p = veio_de[p]
                caminho.append(p)
            return caminho[::-1], len(fechados)
        if p in fechados:
            continue
        fechados.add(p)
        for v in vizinhos(p):
            novo = custo[p] + math.dist(p, v)
            if novo < custo.get(v, math.inf):
                custo[v], veio_de[v] = novo, p
                heapq.heappush(fila, (novo + estimativa(v), v))
    raise RuntimeError("não existe rota")


def planeja():
    """Devolve a rota: pontos (leste, norte, cima), em metros."""
    return [(l, n, ALTURA) for l, n in a_estrela()[0]]


if __name__ == "__main__":  # testa sem drone
    caminho, visitados = a_estrela()
    total = sum(math.dist(a, b) for a, b in zip(caminho, caminho[1:]))
    print(f"{total:.1f} m, {visitados} células visitadas")
    for n in range(16, -14, -1):
        print(
            "".join(
                (
                    "I"
                    if (l, n) == INICIO
                    else (
                        "o"
                        if any(math.dist((l, n), c) < 0.6 for c in caminho)
                        else (
                            "#"
                            if any(
                                abs(l - cl) <= tl / 2 and abs(n - cn) <= tn / 2
                                for (cl, cn), (tl, tn) in MUROS
                            )
                            else "."
                        )
                    )
                )
                for l in range(-14, 26)
            )
        )

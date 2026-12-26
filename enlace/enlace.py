"""O enlace entre o PX4 e o Agent: repassa pacotes UDP, com defeitos sob encomenda.

Sem argumentos, é o enlace. Com argumentos, ajusta o que já está rodando:
    python3 enlace.py atraso=300 perda=30     # ms em cada sentido, % dos pacotes
    python3 enlace.py corte=3                 # segundos de silêncio total
"""
import asyncio
import json
import random
import socket
import sys
import time

AGENT = ('agent', 8888)
AJUSTE = ('127.0.0.1', 9999)
estado = {'atraso': 0.0, 'perda': 0.0, 'mudo_ate': 0.0}


def repassa(envia, pacote):
    """Chamada a cada pacote, nos dois sentidos. envia(pacote) entrega na hora."""
    if time.monotonic() < estado['mudo_ate']:
        return
    if random.uniform(0, 100) < estado['perda']:
        return
    asyncio.get_running_loop().call_later(estado['atraso'] / 1000, envia, pacote)


class LadoAgent(asyncio.DatagramProtocol):
    """Um socket por cliente, para o Agent responder ao PX4 certo."""

    def __init__(self, devolve):
        self.devolve = devolve

    def datagram_received(self, pacote, _):
        repassa(self.devolve, pacote)


class LadoPX4(asyncio.DatagramProtocol):
    def __init__(self):
        self.agents = {}                     # endereço do PX4 -> caminho até o Agent

    def connection_made(self, transporte):
        self.transporte = transporte

    def datagram_received(self, pacote, px4):
        if px4 not in self.agents:           # PX4 novo ou reiniciado
            self.agents[px4] = None
            asyncio.ensure_future(self.abre(px4))
        elif self.agents[px4]:
            repassa(self.agents[px4].sendto, pacote)

    async def abre(self, px4):
        try:
            self.agents[px4], _ = await asyncio.get_running_loop().create_datagram_endpoint(
                lambda: LadoAgent(lambda p: self.transporte.sendto(p, px4)),
                remote_addr=AGENT, family=socket.AF_INET)
            print('PX4 em', px4, flush=True)
        except OSError:                      # Agent fora do ar: tenta no próximo pacote
            del self.agents[px4]


class Ajuste(asyncio.DatagramProtocol):
    def datagram_received(self, dados, _):
        novo = json.loads(dados)
        if 'corte' in novo:
            estado['mudo_ate'] = time.monotonic() + novo.pop('corte')
        estado.update(novo)
        print(f"atraso {estado['atraso']:g} ms, perda {estado['perda']:g} %, "
              f"mudo por {max(0, estado['mudo_ate'] - time.monotonic()):.1f} s", flush=True)


async def main():
    loop = asyncio.get_running_loop()
    await loop.create_datagram_endpoint(LadoPX4, local_addr=('0.0.0.0', 8888))
    await loop.create_datagram_endpoint(Ajuste, local_addr=AJUSTE)
    print('enlace no ar', flush=True)
    await asyncio.Event().wait()


if len(sys.argv) > 1:
    novo = {}
    for arg in sys.argv[1:]:
        nome, _, valor = arg.partition('=')
        if nome not in ('atraso', 'perda', 'corte') or not valor.replace('.', '', 1).isdigit():
            sys.exit('uso: enlace.py [atraso=ms] [perda=%] [corte=s]')
        novo[nome] = float(valor)
    socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(json.dumps(novo).encode(), AJUSTE)
else:
    asyncio.run(main())

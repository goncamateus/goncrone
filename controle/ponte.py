import json
from aiohttp import web
from pymavlink import mavutil

POSITION, LAND = (3, 0), (4, 6)              # modos do PX4: principal, secundário
PX4 = mavutil.mavlink.MAV_AUTOPILOT_PX4

px4 = mavutil.mavlink_connection('udpin:127.0.0.1:14540', source_system=254)
px4.wait_heartbeat()                         # descobre o endereço do PX4
print('PX4 encontrado', flush=True)


def limita(v):
    return max(-1.0, min(1.0, v))


def envia_sticks(esq_x, esq_y, dir_x, dir_y):
    """Sticks de -1 a 1; no navegador, para cima é negativo."""
    px4.mav.manual_control_send(
        px4.target_system,
        x=0,      # TODO frente:  -1000 a 1000
        y=0,      # TODO direita: -1000 a 1000
        z=500,    # TODO subir:   0 a 1000, 500 = parado
        r=0,      # TODO girar:   -1000 a 1000
        buttons=0)


def comando(numero, *p):
    p = list(p) + [0] * (7 - len(p))
    px4.mav.command_long_send(px4.target_system, 1, numero, 0, *p)


def executa(nome):
    m = mavutil.mavlink
    if nome == 'armar':
        comando(m.MAV_CMD_DO_SET_MODE, 1, *POSITION)
        comando(m.MAV_CMD_COMPONENT_ARM_DISARM, 1)
    elif nome == 'position':
        comando(m.MAV_CMD_DO_SET_MODE, 1, *POSITION)
    elif nome == 'pousar':
        comando(m.MAV_CMD_DO_SET_MODE, 1, *LAND)


async def sticks(pedido):
    ws = web.WebSocketResponse()
    await ws.prepare(pedido)
    async for msg in ws:                     # sem mensagem da página, silêncio
        dados = json.loads(msg.data)
        if dados.get('comando'):
            executa(dados['comando'])
        envia_sticks(*dados['eixos'])
        while (m := px4.recv_match(blocking=False)) is not None:
            # o QGC também manda heartbeat neste enlace
            if m.get_type() == 'HEARTBEAT' and m.autopilot == PX4:
                armado = m.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
                await ws.send_json({'modo': mavutil.mode_string_v10(m),
                                    'armado': bool(armado)})
    return ws


async def pagina(pedido):
    return web.FileResponse('index.html')


app = web.Application()
app.add_routes([web.get('/', pagina), web.get('/sticks', sticks)])
web.run_app(app, port=8000)

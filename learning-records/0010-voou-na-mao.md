# Voou na mão e completou a lição 9 no Mac

Concluiu a lição 9 no Mac e versionou a ponte completa. Sobre o nó morto dar Position em vez de Return, acertou a ideia (a ponte dá ao PX4 um sinal que antes não havia), mas nomeou a mensagem errada: disse heartbeat. A ponte só recebe `HEARTBEAT`; o que ela envia continuamente é `MANUAL_CONTROL`, e é a presença de um piloto que permite cair em Position. Contraexemplo dado: na lição 7 o QGC já enviava heartbeat, e mesmo assim houve Return.

**Implications**:
- Mistura os sinais de vida. Cobrar de novo, em outro contexto: `HEARTBEAT` (estação de solo), `MANUAL_CONTROL` (piloto), `offboard_control_mode` (código); cada um tem seu próprio failsafe.
- A lição de enlace ruim, com PX4 e ROS 2 em redes separadas, exercita exatamente essa distinção.

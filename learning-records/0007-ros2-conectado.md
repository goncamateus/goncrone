# Ponte ROS 2 funcionando e conversão NED → ENU de primeira

Montou a imagem, os serviços e o nó `posicao.py`, e acertou a conversão de eixos sozinho. Sobre a queda do Agent sem efeito, disse que ele "comunica apenas com meus nós ROS" e que perder a comunicação com o PX4 causaria falha.

**Implications**:
- Falta o conceito de dependência: o Agent também fala com o PX4; a queda foi inofensiva porque o modo de voo não dependia dele. A lição 7 repete o experimento em Offboard; cobrar a explicação.
- Não vai refazer o teste do `COM_DLL_EXCEPT` (escolha dele). Não insistir.

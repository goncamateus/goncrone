# Primeira missão completa: a meta inicial foi alcançada

Planejou no QGC e voou no Gazebo em um lugar escolhido por ele. Explicou sem consulta que o QGC planeja, o PX4 guarda e executa, e que o QGC mantém uma cópia.

**Implications**:
- Ao desligar a estação, o drone voltou no meio da rota: foi o failsafe, então `COM_DLL_EXCEPT` não estava ativo naquele voo (causa desconhecida). Criar o hábito de conferir com `px4-param show` antes de voar e refazer o experimento.
- Na lição 4 o drone só pairou, por causa do `NAV_DLL_ACT: 0`; já removido.
- Pode seguir para ROS 2 e Offboard, rumo ao próprio planejador de rotas.

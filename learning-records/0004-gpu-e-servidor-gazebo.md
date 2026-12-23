# Cálculo x desenho na GPU e servidor x janela do Gazebo entendidos

Explicou sem consulta que `gpus: all` entrega só cálculo no WSL2 e que o drone voa sem janela porque o servidor de simulação é outro processo. Mediu 287% → 157% de CPU ao passar o desenho para a RTX 4070.

**Implications**: pode diagnosticar problemas gráficos separando quem calcula de quem desenha. Não reensinar o caminho d3d12; reutilizá-lo no container do QGC.

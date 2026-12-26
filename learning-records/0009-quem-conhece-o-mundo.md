# Separa o mundo físico do que o software sabe dele

Concluiu o A* e explicou que só o planejador e o Gazebo conhecem o muro: o PX4 não tem sensor para vê-lo. Propôs margem de 1 m em ambiente fechado e 5 m em campo aberto, da experiência com DJI. O código dele ficou com `MARGEM = 0.8`.

**Implications**:
- Já voa drones comerciais: usar essa experiência como ponte (Position ≈ DJI) e não explicar pilotagem básica.
- Pronto para percepção (câmera de profundidade ou lidar no lugar do mapa fixo).

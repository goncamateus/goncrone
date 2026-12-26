# Põe o que o lidar vê no mapa do mundo

Concluiu a lição 11 no Linux nativo. Sem consultar, listou o que falta para marcar um muro: proa, ângulo e comprimento do raio, posição do drone. Explicou que isso leva do referencial do drone ao do mundo. Não separou de onde vem cada dado (posição e proa do PX4, ângulo e distância do lidar).

No lidar mudo, fez um conserto próprio: mantém a prova de vida e deixa de enviar alvo, e o PX4 segura o último. Em teste, pairou 12 s e retomou. Mas `ve()` roda antes da verificação de idade, e a varredura velha ainda entra no mapa: em um de dois voos o nó morreu com `não existe rota`. O `return` antecipado também pula a proteção contra enlace mudo da lição 10 (visto no código, não exercitado em voo).

**Implications**:
- Domina a transformação de referenciais em 2D; pronto para 3D ou para um mapa que também apaga.
- Conhece a regra da idade, mas a aplicou depois do uso do dado. Cobrar a ordem: verificar, depois usar.
- Cobrar proteções que se anulam: um `return` antecipado desliga o que vem abaixo.

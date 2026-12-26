# Comandou o drone em Offboard e desenhou uma varredura

Escreveu uma rota própria em zigue-zague, com faixas a cada 10 m e volta ao início. Ela cobre 30 × 10 m, um terço do terreno pedido (30 × 30 m). O commit usa a solução parametrizada da lição. Explicou o failsafe pelo limite de 1 segundo.

**Implications**:
- Conhece o mecanismo (1 s); falta dizer a causa: em Offboard o alvo vem de fora, então o PX4 depende do elo. Cobrar de novo, em outro contexto.
- Quer a lição "o que muda no drone real" e praticar como se tivesse um. Chamou de hardware-in-the-loop; o que temos é SITL.

# Mapa 3D com câmera de profundidade

Completou os três `TODO` do `mapa3d.py` (autoteste 8/8) e, por conta própria, refez o `voo.py` para aceitar lidar ou câmera, escolhidos pelo modelo do drone. Relatou o voo como funcionando. O RViz ficou vazio porque `mostra()` não era chamada depois da refatoração; ele mesmo consertou.

Na pergunta final (onde o campo de visão de 73° falha), suspeitou das quinas, mas descartou, porque a câmera as vê. Também descartou o que está acima e abaixo. Propôs voar em diagonal, para ver a parede e o caminho livre. Não chegou à diferença entre a direção do movimento e a do nariz.

**Implications**:
- Cobrar, espaçado: só avançar para onde a câmera olhou; subir e descer também são movimentos sem visão.
- Refatora com desenvoltura; cobrar que cada comportamento antigo continue sendo chamado, e uma única vez (`anota3d` rodava em dobro).

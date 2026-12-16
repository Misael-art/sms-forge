# Arte indexada e composição em camadas no Master System

Este é o padrão de produção do Fates of Masters para cutscenes, cenários, personagens e efeitos. A aplicação inicial acompanha o prólogo de Alis. O corredor e a fera aprovados são a referência para continuidade de identidade, planos de luz e composição.

## Desenho e cor

1. Fixe o enquadramento, os materiais, a origem e a autoridade visual de cada camada. Uma cena vizinha conserva a arquitetura, o modelo e as famílias de cor estabelecidas. Registre os hashes das fontes e o papel de cada referência.
2. Escolha as tintas antes de pintar. Use as cores físicas do SMS, com canais em `0, 85, 170, 255`. Cada tabela tem 16 entradas. Em sprites, o índice 0 reserva a transparência, deixando 15 índices opacos. No fundo, o índice 0 é uma tinta visível. Inclua as cores de texto e efeitos no orçamento da página.
3. Defina sombra, base e luz por material. Pinte faces delimitadas por juntas, vincos e contornos. Trabalhe com campos sólidos e bordas duras. Evite gradientes, dithering, halos e confete. Proteja olhos, linhas e pequenos brilhos que tenham função.
4. Preserve a fonte editável. Para uma prancha RGB, nomeie as amostras que identificam as tintas e faça o mapeamento para índices fixos uma única vez. Os fotogramas usam os mesmos índices durante o recorte e a redução por vizinho mais próximo. Revise planos uniformes, especialmente as bordas de vigas e sombras amplas. Se uma face ainda estiver quebrada, corrija a região de pintura identificada.

## Composição e atuação

1. Separe fundo, atores, letras e efeitos. Defina o que permanece imóvel, quais partes se movem e o motivo de cada movimento. Preserve pivôs, linha do piso e apoios entre exposições.
2. Aproveite o mapa de fundo para o cenário e para massas largas que se movem pouco. Reserve sprites para partes independentes, como rosto, seta, saliva, raios ou atores em deslocamento. Um diálogo pode ter fundo fixo e só mudar o cel de boca. O corredor em primeira pessoa pede mapas sucessivos com o mesmo ponto de fuga.
3. Empacote padrões e mapas a partir dos PNGs indexados. Registre padrões residentes, bytes transferidos em cada pior quadro, máximo na SAT e máximo por scanline. O limite físico é de 64 objetos na SAT e oito por linha. Em cada troca de pose, publique o mapa e a SAT no mesmo VBlank.

## Retratos grandes e atuação

O painel de Motávia foi aprovado com o retrato da abertura como referência de escala, traço e cor. Use a referência nativa para escolher o enquadramento e fixar as tintas de cada material, inclusive pele, cabelo, metal e tecido. Revisar o recorte em 256 × 192 e na ampliação por vizinho mais próximo antes de aprovar poses de ação. [Painel aprovado no Emulicious](../out/candidates/fates_alis_painel_v3/evidencia-painel-replay/alis-no-painel-revisao.gif)

Quando os sprites de um retrato largo excederem o limite por linha do VDP, componha a figura com tiles do mapa e escolha P0 ou P1 por tile. Inclua na paleta os pixels do cenário que continuam visíveis na borda da figura. A seta do painel fica na SAT. Os padrões que saem de cena podem emprestar slots à atuação seguinte depois de uma verificação do mapa visível. Carregue o novo conjunto em lotes medidos antes de referenciá-lo. [Mapa e orçamento do painel](../out/diagnostics/alis_painel_v3/pages.json)

Se dois quadros de ação juntos ultrapassarem a VRAM, procure uma pose intermediária que tenha função dramática e libere parte dos padrões antes da troca seguinte. Na guarda da rampa, Alis ergue o escudo, firma a postura e só então levanta a espada. O empacotador carrega os padrões do próximo gesto em slots fora do mapa vigente e só troca o mapa depois da última carga. Myau retoma a respiração quando a guarda está montada. [Janelas de residência da rampa](../out/diagnostics/alis_rampa_v3/pages.json)

Registre cabeça, ombros e apoios antes de desenhar as variações. Mude o menor recorte que comunica o gesto. No painel, a boca ocupa uma região de 7 × 3 pixels e alterna enquanto as letras entram a cada dois quadros NTSC. A fala termina com a boca fechada, seguida pelo preparo do braço e pela pose que aponta. A duração desses tempos faz parte da direção da cena. [Sequência verificada na ROM](../out/candidates/fates_alis_painel_v3/evidencia-painel-replay/observations.json)

## Texto progressivo

Revele falas e narração da esquerda para a direita, uma letra a cada dois quadros NTSC. Para falas identificadas na caixa de texto, publique o prefixo completo com o nome do falante antes da primeira letra. Termine cada fala antes de começar a seguinte. Na rampa, os prefixos `ALIS -` e `MYAU -` ficam no mapa de base e o mesmo publicador do painel escreve os tiles das frases na ordem do diálogo. Use a captura nativa para conferir os limites de cada fala e as pausas entre elas. [Diretriz do projeto](00-diretrizes-agente.md#texto-de-cutscene)

Associe as capturas ao SHA da ROM e ao quadro apresentado. No painel, o quadro completo ficou disponível um passo depois do estado publicado pela sonda. O replay confirmou a relação antes de comparar a imagem, registrou 306 publicações dentro do VBlank e mediu duas janelas acima de 58 FPS. [Captura e medições](../out/candidates/fates_alis_painel_v3/evidencia-painel-replay/observations.json)

## Aceite

Para curadoria de cutscene cel, o construtor demonstra o método em uma
cena antes de replicar a solução. Rode
`audit_art_review_checklist.py --require-cel-cutscene` com a prova do
Fates of Masters. O checklist exige paleta definida durante a preparação,
camadas registradas, amostras sólidas e revisão independente. Em correção
de granulação, registre a comparação no mesmo recorte. Vincule o
resultado e o SHA da composição no contrato de entrega visual.
[Regra da fábrica](../../../tools/sms_wrapper/.agent/workflows/art-review.md#curadoria-de-cutscene-em-cel-shading)

Revise a composição nativa e sua ampliação por vizinho mais próximo. Confira identidade, silhueta, material, planos de cor, legibilidade e movimento. Compare as camadas e a composição com o framebuffer do mesmo SHA em sessão privada. Observe entrada, início e fim de cada exposição, efeito, ação de avanço e corte seguinte. Registre os prazos de VBlank e as janelas de FPS conforme o contrato da fábrica. A aprovação artística e a prova do VDP são observações distintas.

[Aplicação no prólogo](13-spec-cenas.md#seleção-e-prólogo-de-alis) · [Padrão de prova técnica](asset_conversion_proof_standard_v4.md) · [Arquitetura do prólogo](15-tdd.md#prólogo-de-alis--bancos-e-entrada)

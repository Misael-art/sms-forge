# 13-spec-cenas — master_of_fighters

## V005 · Palma, deslocamento e leitura da sequência

O plano de 256 × 192 conserva o chão em Y=144. Entre X=44 e X=211,
o contato de dois lutadores de pé exige separação de 24 px. Os testes
de bordo devem incluir o empurrão nos dois sentidos e a soltura antes
da parede. A animação continua nos dois passos de esforço entre avanços.

| Elemento | Área reservada | Composição |
| --- | --- | --- |
| Combo P1 | X=16–47, Y=24–31 | Quatro células do fundo, da dezena até HITS |
| Combo P2 | X=208–239, Y=24–31 | Mesmo tamanho, fixo no canto oposto |
| Pássaros | Y=32–39 | Duas aves afastadas, fora dos indicadores |
| Poeira | Y=136–143 | Até três células por marca, seis escritas numa troca de origem por lutador |

O primeiro golpe fica sem texto. Testar P1 acertando no canto direito e
P2 no esquerdo. A fila de 47 comandos é compartilhada com efeitos, ambiente
e medidores. A marca usa cinco padrões de 32 bytes pré-carregados sem novo
sprite. O [TDD](15-tdd.md) detalha os índices e a
[retrospectiva](retrospectiva-movimento-palma-v005.md) orienta a regressão.
A contagem de escritas é um limite de projeto. A aprovação de desempenho
depende da medição de cada janela do replay.

## Guardiões de Algol · planos sustentados de 15/12/2026

Janela de 224 × 112 em 256 × 192 NTSC. Oito planos de Alis e seus aliados, mais a reação do defensor. Os 392 padrões exatos da ilustração substituem o agrupamento aproximado. Pico simulado de oito sprites por linha e 25 na SAT. [Relatório](../out/diagnostics/algol_sms04/report.json) · [Campos do Emulicious](../out/qa/algol_sms04/campos.json). A arena não participa do orçamento.

## Seleção R3 e cortes do J.J.

A grade usa 201 padrões fixos. A área reaproveitada contém o contorno
durante a entrada e recebe a miniatura e o nome no assentamento. A cena
de Alis ocupa os 448 padrões. O simulador mede até 34 sprites com pico de
[6 por linha em Alis](../out/diagnostics/fighters_select_r3/sat-0-1.json.log)
e [8 em Hayato](../out/diagnostics/fighters_select_r3/sat-1-1.json.log).
A janela do rosto fica protegida nos 48 campos de confirmação.
O [mapa de transferências](../out/diagnostics/fighters_select_r3/cortes.json)
separa as oito antecipações no mapa oculto das nove mudanças de plano
com reconstrução da VRAM. O plano de custos é uma estimativa. O tempo
observado está nos replays ligados ao SHA da candidata.

## Entrada de combate · perfil 2

[Plano por campo](../tools/fighters_title/plano.md) e
[contagens do empacotador](../out/diagnostics/fighters_journey/origem.json).
Picos calculados para os pacotes visíveis de entrada, encontro e porto
de 238, 256 e 132 bytes. As faíscas ocupam até dois sprites por linha.
Carga de até 1792 bytes por campo com vídeo desligado. Na arena os avisos
reutilizam os padrões 432–447. O primeiro aviso atualiza também o placar
de Hayato em dois lotes de 96 bytes. O corredor de sondas mantém
[33 bytes de folga](../out/candidates/journey_04/corridor.json).

## Cenas 04 e 01 · integração v003 e estudo de seleção

O retorno comum às cinco duplas é o campo 783. O disparo começa em 1239,
o clarão em 1261 e a passagem à marca definitiva em 1305. Conferir todo o
intervalo do J.J. por framebuffer, incluindo o azul da transição.
Na candidata, a grade começa em (88,56) com nove células de 32 × 32.
A etiqueta 1P acompanha o cartão ativo. A miniatura de 32 × 40 em (55,125)
alterna duas guardas a cada 16 campos. Termina em x86, y164, antes da
grade e da placa do nome. O painel direito contém só a identificação 2P.
A revisão 2 usa 443 padrões com Alis e 445 com Hayato. As quatro
combinações usam 22 sprites com pico de quatro por linha na simulação.
[Fontes, cores e hashes](../out/diagnostics/fighters_select_r2/origem.json).

## Shinobi · A Boca do Sol · estudo isolado NTSC

[Plano e marcas](../tools/ritual_piloto/plano.md). Candidata 09 em 256 × 192,
544 campos. Seis poses do lutador, close de 256 × 80 e máscara por 192
campos, dos quais 144 com boca aberta. Até seis faíscas de 8 × 8. Pico de
347 posições de padrão na transição às palmas abertas. Transferência por
campo de até 384 bytes de padrões ou 512 de PNT, mais 19 de SAT e 16 de CRAM.
Cada fala inicia com 35 bytes e depois transfere 16 de CRAM e seis de
SAT por campo, mais a seleção da PNT. Pior publicação na linha 246, campo
319 na contagem iniciada em 1. Retomada da luta fora deste estudo.

## Versões da pista no Versus

V1, V2 e V3 ocupam bancos de cenário distintos. O cartão de cada versão usa o retrato de confronto de cada lado, a paleta verde de P2 e 21 posições para a câmera. Ao entrar no round, a seleção define o mapa da pista, os motivos que recompõem o fundo sob os especiais, as coordenadas da torre e do leitor de passaportes e a rotina de rolagem. A História usa o mapa da V2.

A V3 foi desenhada com o terminal em perspectiva oblíqua e a nave esquerda próxima da câmera. A conversão para 256 × 192 dispõe de 123 padrões residentes de cenário, de 8 × 8 pixels, além dos reservados para animações, letras e combate. São 75 na região alta e 48 nas caudas livres dos oito slots de lutadores. A V3 reaproveita módulos da fachada e a junta e as duas luminárias recortadas da pintura. O céu, os terminais e a pista têm faixas de rolagem próprias. O guarda e o leitor ficam junto ao terminal. [Prancha de origem e registro das versões](../data/source_art/scenes/alis_espacoporto/versoes.json)

Na V3, o foco sob o trem de pouso à esquerda, seu reflexo no piso e duas balizas usam trechos da pintura já residente. Cada evento altera uma única palavra de dois bytes no padrão de um tile exclusivo. A tabela tem 64 passos, com 38 transições. Durante a luta ela avança a cada segunda preparação do cenário e adia a troca se faltar espaço na fila que publica no VBlank. Cinco células de controle conservam a pintura original. As cores do céu, do traje e do HUD usam as paletas normais da cena. A cadência observada depende das apresentações efetivas da luta. [Contrato das regiões](../tools/palma_lighting.py) · [Caderno de curadoria](curadoria_capitulo_alis.md)

### Emenda do paralaxe e margens de vida da V3

Nos 320 quadros da [gravação anterior do Terminal](../out/qa/palma_luzes_r2/v3/terminal.mp4), a linha 48 ainda acompanha as nuvens. As linhas 49 e 50 já acompanham o pátio. A revisão reserva a cor 16 do céu para toda a linha 48 e usa o tile de céu residente nas quatro margens externas aos medidores de vida. As dez células de cada medidor e as duas do relógio conservam suas funções.

A comparação dos dois mapas decodificados encontrou exatamente 34 pixels corrigidos na emenda e 640 nas margens. Os demais pixels coincidem. As duas exposições do sinal da torre também têm céu na emenda. O bloco da arena ocupa 10.553 bytes e o programa das luminárias conserva 38 transições. SHA-256 do bloco de cenário revisto: `a3d1a1836883c02163c14ac36043e9b67729fd2e9419b1dbf11f77bb378c369c`. Após autorização do dono para compilar em conjunto com o motor, conferir no framebuffer a linha 48 durante a deriva e as margens de P1/P2 antes e depois de dano, inclusive com vida crítica.

## Pista, nuvens e guarda do posto de passaportes

Na revisão do horizonte, o HUD ocupa as linhas 0–23. As duas aves compartilham o céu limpo das linhas 24–31 com 17 colunas de separação. Entre 32 e 47, as nuvens derivam um pixel a cada oito quadros do VDP, somado à metade do deslocamento do pátio. A faixa 48–95 contém as naves, as montanhas, a torre e o guarda. A pista próxima começa na linha 160. As mudanças de rolagem usam o registrador horizontal do VDP. As escarpas compartilham a rolagem das naves. A crista distante usa o azul-violeta 53, um degrau de vermelho acima do céu 52 na CRAM. Os contornos das três nuvens, do guarda e das juntas da pista têm padrões reservados. O conversor aproveita o espelhamento horizontal e vertical do VDP nos demais motivos e compõe os projéteis sobre cada orientação efetivamente usada.

Na moldura do Versus, a vista do pátio percorre 80 pixels e as nuvens percorrem 40. A conversão reserva os padrões dos retratos, das letras e do guarda antes de ajustar as demais células ao orçamento de 448 padrões.

## Apresentação do confronto de Alis

O cartão usa o fundo de 256 × 192 e as fontes do jogo. O mesmo retrato de pré-luta ocupa (16, 6) em P1 e (160, 86) em P2, espelhado horizontalmente em P2. O recorte da pista ocupa 144 × 72 pixels a partir de (16, 94). A câmera percorre as posições 80 a 0 do panorama em passos de 4 pixels. Cada exposição usa os padrões já residentes, com troca de 18 × 10 entradas de mapa durante o VBlank. P1 e P2 usam Barlow SemiBold, com 59 × 20 pixels de tinta para o nome ALIS. O nome de P2 termina em x=235, acima do retrato. A segunda subpaleta troca o tecido para os verdes 24 e 44 do combate. Os dois nomes, os retratos, o X e a identificação do estágio permanecem fixos. No Versus a apresentação avança automaticamente ou pelo botão 1. A faixa do adversário continua do cartão à luta.

## Guardiões de Algol · 26/11/2026

A F. Anime reúne sete planos por execução. O último seleciona uma reação pela identidade da vítima e sobrepõe o corte independente. A atuação alterna exposições locais em letterbox. Noah e o voo de Myau reservam três entradas próprias de CRAM. [Registro da produção e orçamentos por plano](curadoria_guardioes_de_algol.md).

## Proposta alternativa · controle de passaportes do Espaçoporto de Palma

A E2 adapta o estudo para o VDP. As duas naves, o guarda e a torre ocupam a mesma faixa móvel para que suas silhuetas permaneçam inteiras. Duas aves cruzam o céu em alturas distintas. O piso tem juntas diagonais próprias no primeiro plano. O enquadramento responde ao ponto médio das lutadoras. Nos dois extremos testados, o cenário deu deslocamento de 5 px nas naves e 11 px nas juntas, com o placar fixo. [Quadro de luta em História](../out/qa/alis_20261125/espacoporto_de_palma_e2/story/arena.png) · [Medida em Versus](../out/qa/alis_20261125/espacoporto_de_palma_e2/port-versus/observations.json)

| Plano | Movimento na prévia |
|---|---|
| Horizonte | As colinas e o terminal se deslocam a ¼ do percurso da câmera. Duas aves atravessam o céu em alturas diferentes, alternando asa alta, horizontal e baixa. |
| Pátio de embarque | A grade, as duas naves, o guarda e a torre percorrem ½ do deslocamento. A torre emite dois pulsos curtos. O leitor acende num ritmo próprio. |
| Pista de luta | As marcas pintadas acompanham a câmera em escala integral. A Alis rosa e a verde usam poses da C5r na escala original para conferir a leitura contra o fundo. |

A composição usa 256 × 192 pixels. O GIF amplia cada pixel a 2× e percorre a pista em um ciclo de 10,24 segundos. O estudo deixa em aberto a implementação da paralaxe e das animações no VDP e sua medição com os dois lutadores em ação. [Pista limpa](../out/diagnostics/alis_espacoporto_proposta/pista_256x192.png) · [Duelo no tamanho nativo](../out/diagnostics/alis_espacoporto_proposta/duelo_256x192.png) · [Fontes e conversão](../data/source_art/scenes/alis_espacoporto/lineage.json)

## Capítulo 01 · rua das três lojas de Camineet

| Elemento | Desenho e teste a 256×192 |
|---|---|
| Título e menu | Título em duas linhas, retrato decidido, comando 1. Menu separado com três entradas. Uma borda vertical percorre exatamente uma opção. Em Opções, testar som e meta de uma ou duas vitórias, sair com 2. |
| Diálogo | A fala de Myau abre à direita. Alis responde em expressão preocupada e assume o rosto firme diante do eco. Testar 1 por fala, 2 para pular e terminais novos depois de vitória e derrota. |
| Rua | Três quiosques alinhados, cúpulas azul e âmbar, portinhola circular à direita. A jarra ao lado da casa azul alude ao pote de Lacônia entregue por Nekise. A luz da grade pulsa como um sinal de passagem, homenagem à saída do mapa. O centro fica livre para espada e escudo. |
| Rounds | ROUND, FIGHT! e K.O. aparecem acima do par. Nomes, energia, tempo e medidor mantêm áreas próprias. A cada ataque, confrontar antecipação, quadro de contato com a arma e primeiro tick jogável. Espelhar os comandos. |
| Áudio | Melodia em tom 0 e baixo em tom 1. Metal/ruído ocupam 2/3. Ouvir a transição apresentação → duelo → vitória e cada acerto contra o swing no vazio. Capturar diretamente da sessão. |

As três lojas centrais, as casas abobadadas e a saída gradeada vêm do mapa de Camineet em Palma. A direção de arte pedida pelo dono em 25/11 usa como referência de desenho as cápsulas Hoi-Poi de Dragon Ball, de Akira Toriyama. A casa turquesa ganha uma escotilha lateral e junta rebitada. As três lojas têm coberturas curvas vermelhas, marquises e vitrines recuadas. O disco à direita representa a saída da cidade. A jarra perto da casa lembra o presente de Nekise.

A referência para a economia de movimento é o uso de elementos localizados nos palcos de Mai e Terry em Fatal Fury no Game Boy. Em Camineet muda uma entrada da name table com a luz. A área ocupada por pixels de armas em P0 preserva os padrões de fundo usados na pré-composição. Medir transferências na janela que combina as duas lutadoras, armas, luz e HUD. Os limites funcionais continuam em 60 FPS de alvo e 58 em cada janela, com revisão do pior frame e teste de reconhecimento com o nome oculto. [Camineet no original](https://www.smspower.org/Maps/PhantasyStar-SMS?gallerypage=Palma+-+Camineet) · [Casa de Nekise e pote](https://pscave.com/ps1/towns/camineet.shtml)


> **DECISÃO VIGENTE DO PROPRIETÁRIO — 04/11/2026: SOCIAL IN-GAME CONGELADO.**
> Os sprites e animações atuais do Dr. Social não devem ser continuados,
> retocados, convertidos, integrados ou promovidos. Retomada futura: novo desenho
> do zero, a partir do concept/model sheet e das referências de tamanho mantidos.
> A cena D01 fica experimental. J.J. e Hayato/Kenseiden permanecem validados no
> recorte realizado. [Registro do congelamento](dr_social_ingame_freeze_20261104.md).
> As orientações anteriores para produzir o Social ficam históricas/suspensas.

A cena D01 é somente um experimento preservado de composição. Sua captura
contém o Social antigo congelado; não autoriza usar esse sprite como arte final.
Cenas e storyboards abaixo continuam nos seus estados próprios de projeto.

## Cena 10 — apresentação de golpes

Direção do dono em 2026-11-01; [contrato completo](character_move_showcase_standard_v1.md).
**Documentado, sem implementação/budget/aceite.** Não altera IDs 01–09/D01.

- Finalidade: reconhecer nome/função e aprender o comando real observando ação,
  consequência e retorno. Entrada: acesso de revisão; acesso de produto/menu
  ainda pendente. Saída: retorna ao chamador em estado conhecido, input limpo.
- Ações propostas: selecionar, assistir/repetir, experimentar, voltar; comandos
  de navegação aguardam GD01, sem competir com botões durante prática.
- Hierarquia: nome/receita → atuação no palco → resultado → navegação. Controle
  SMS com direcional/1/2, sequência e etapa ativa legíveis; forma acompanha cor.
  Controle não espelha seus números; setas respeitam o lado lógico do lutador.
- Simultâneos: ator, rival quando exigido, arma/objeto/FX do golpe, piso/fundo,
  nome, sequência, controle, feedback e áudio pertinente. Retrato grande/HUD
  completo não são obrigatórios. Medir simultaneidade de UI+golpe, não somar
  aprovações isoladas. Planejar P0/P1, tiles/fontes, SAT/linha, RAM/ROM, VRAM,
  transferências e pior frame; todos os valores integrados estão pendentes.
- Extremos/falhas: nome/comando longo, acentos, etapas simultâneas, hold/release,
  lado invertido, canto, resource vazio, input errado, replay/skip durante objeto,
  troca de ação e retorno. Fonte/comando ausente não gera demonstração falsa.
- Qualidade: controle autoral reconhecível, contraste e tipografia consistentes,
  sem sobreposição a rosto/arma; playback normal não desacelerado para caber texto.
  Legibilidade em 1× e movimento contínuo. Arte/clareza exigem revisão humana.
- Aceite: comando da UI e reconhecedor iguais; entrada → ação → resultado →
  recuperação na mesma ROM; vídeo+estado/input, orçamento, áudio e piso58 por
  janela sem arredondamento. Modo lento/step explicitamente revisão. Catálogo
  parcial não aprova o personagem completo. Desbloqueio futuro fora deste lote.

## Cenas da direção de fã — 2026-11-01

Vínculo: [GDD](11-gdd.md#direção-de-fã-e-campanha--proprietário-2026-11-01),
[roteiro](12-roteiro.md) e [TDD](15-tdd.md#campanha-apresentação-e-progressão--contrato-futuro-2026-11-01).
**Contratos documentados; implementação, orçamento e aceite em emulador
pendentes em todos os itens desta seção.** IDs 01/02/03 preservados; 04–09
são novas cenas autorizadas pela direção, não telas que já existem.

### Regras comuns de composição e transição

Informação principal de cada fase deve poder ser compreendida em 256×192,
em escala nativa e em vídeo contínuo. Fonte legível, contraste, ordem de
leitura e foco não dependem apenas de cor ou áudio. Repetição não deve tornar
as apresentações um obstáculo: skip/avanço convergem a endpoints limpos;
botão mantido não atravessa páginas e começa um golpe sem intenção.

Nenhum budget numérico novo é presumido. Para cada fase, engenharia deve
preencher RAM/ROM, tiles BG, tiles de atores atuais/próximos, PNT, SAT/pico
por scanline, cores P0/P1, uploads e pior VBlank, ciclos/áudio e janelas FPS
no SHA do teste. Medir transições além do estado estável. Enquanto a medição
não existe, o valor é **pendente**, nunca zero ou “cabe porque é cutscene”.
Palco encenado com três atores, retratos e efeito não herda budget de duelo
com dois. Roteiro permite escalonar aparições, mas mudança de função/qualidade
é tradeoff registrado, não corte silencioso.

### Cena 04 — abertura

- **Finalidade/informação:** apresentar elenco e ruptura com empolgação; logo
  conclui a montagem. Beats A1–A5 no roteiro são proposta executável a revisar.
- **Entrada/saída:** boot válido → sequência; término ou skip → 05 título.
  Replay e política de exibição inicial dependem FC02. Reset volta ao boot
  determinístico, sem estado parcial da montagem.
- **Ações/feedback:** avanço/skip com comando definido em GD01/FC02; feedback
  discreto e inequívoco, sem consumir a confirmação também no título.
- **Hierarquia/simultâneos:** uma composição focal por beat; retratos/corpos,
  ambiente, ruptura e música conforme timeline; logo substitui o foco anterior.
  Mostrar nove heróis ao longo da sequência, não exigir nove sprites juntos.
  Sem HUD de combate. Elenco/cena que não estiver residente precisa carga selada.
- **Extremos/falhas:** skip durante upload, logo, efeito e música; som desligado;
  repetição; botão mantido. Fonte ausente ou quadro corrompido bloqueia build,
  não vira tela preta longa chamada “suspense”.
- **Aceite:** reconhecer elenco, ameaça e nome; ritmo funciona sem áudio;
  montagem tem preparação, contraste e encerramento. Vídeo completo/skip,
  memória/VDP/FPS e áudio integrado na mesma ROM. Não aprovar só screenshot do logo.

### Cena 05 — título e acesso

- **Finalidade/informação:** identidade do jogo e próximo passo claro.
- **Entrada e saída.** No perfil Fighters of Masters o último acorde de 04
  apresenta a mesma marca de 05. PRESS BUTTON ONE OR TWO aguarda 1 ou 2
  sem limite. A tecla mantida ao pular ou entrar perde a borda. RESET no
  título repete a abertura com sorteio. No menu, 2 retorna ao título.
- **Foco.** Cima e baixo circulam por Arcade, História, Versus, Training e
  Options. 1 confirma. As quatro primeiras entradas vão para 01. O botão 2
  na seleção e a saída de 06 restauram o foco. No beta, Arcade é uma partida
  contra a CPU. Training mantém o alvo parado, restaura a vida e congela o
  cronômetro. Baixo com 1 e 2 devolve o controle ao menu.
- **Composição.** [Planta e contrato tipográfico](../tools/fighters_title/plano.md).
  Usar a fonte inclinada para a marca, o convite e os nomes de modos.
  Reservar as capitais pequenas para navegação e informações legais.
- **Hierarquia/simultâneos:** logo, convite/menu e fundo autoral; eventual movimento
  não compete com foco. Música de título/cursor/confirmação com prioridade definida;
  sem HUD nem lutadores de combate simultâneos por inferência.
- **Extremos/falhas:** seleção mantida, extremos da lista, modo não implementado,
  retorno de opções e repetição. Protótipo pode sinalizar indisponibilidade;
  entrega não pode apresentar modos prometidos como links vazios.
- **Aceite:** jogador identifica modo escolhido e entra uma vez; foco e opção
  correspondem; logo permanece íntegro; teste inclui todos os retornos.

### Cena 06 — opções

- **Finalidade/informação:** ajustar comportamento real com estado atual visível.
- **Entrada e saída.** Options → 06. Cima e baixo escolhem Música, Vitórias
  ou Retorno. 1 e esquerda/direita alternam música ou meta de uma ou duas
  vitórias. As mudanças se aplicam imediatamente nesta sessão. 1 em Retorno
  ou 2 em qualquer linha volta a Options em 05.
- **Hierarquia/simultâneos:** nomes/valores/foco/instrução; fundo discreto, sem
  atores necessários. Prévia sonora não pode sobrepor canais ou continuar ao sair.
- **Extremos/falhas:** mínimos/máximos, mudo, repetição de input, saída/reentrada,
  reinício. Persistência explicitada; não prometer save sem solução implementada.
- **Aceite:** cada opção altera algo verificável; estado mostrado corresponde
  ao estado aplicado; player consegue restaurar/recuar sem ficar preso.

### Cena 07 — narrativa no palco e diálogos

- **Finalidade/informação:** compreender quem chegou, por que lutam e o que muda
  após o duelo. H1–H7 e cameo têm contratos distintos no roteiro.
- **Entrada/saída:** nó da campanha → setup de palco → encenação/diálogo → estado
  competitivo inicial da 02; após resultado → conversa/03/próximo nó ou 09.
  No cameo, entrada da 02 → sequência → mesmo estado inicial sem dano.
- **Ações/feedback:** avançar página, completar texto se revelação gradual for
  escolhida, skip para endpoint definido. Corpo indica reação enquanto retrato,
  nome e caixa identificam falante. Comando exato pendente; não adivinhar texto
  a partir de balão fora da tela.
- **Hierarquia/simultâneos:** no diálogo, fala/rosto/falante são foco e palco
  contextual permanece claro; em ação, retirar caixa que oculta ameaça. Piloto
  prevê Hayato+monstro, chegada do visitante com presença potencial dos três,
  portal/raios, depois retrato/caixa; cada combinação exige budget próprio.
  Cameo prevê rival+meteoro, rival+Alex+balão, fumaça/transição, rival+Shinobi;
  não manter Alex e Shinobi residentes sem justificar custo. Música, SFX e voz
  são trilhas com prioridades, não promessa de tocar tudo simultaneamente.
- **Extremos/falhas:** texto longo/acento/nome, páginas repetidas, skip no impacto,
  mudança de falante, input mantido, rival com guarda diferente, borda, som mudo.
  Monstro/cameo não participa de placar, IA competitiva ou seleção por acidente.
- **Aceite:** entender motivação sem explicação externa; super encenado atinge
  monstro e não o futuro rival; sequência e skip resultam em mesmos lutadores,
  posições, recursos e controle. Ver ação → consequência → conversa → round
  → resultado → conversa, com todos os resíduos eliminados.

### Cena 08 — vitória e evolução de Alis

- **Finalidade/informação:** celebrar desempenho e decidir crescimento de forma
  rápida e informada, sem quebrar a personalidade da heroína.
- **Entrada/saída:** duelo vencido na História e resultado único → pose/cue →
  ganho de nível/pontos → prévia de atributos → confirmar → destino da campanha.
  Versus e outros personagens não entram aqui. Derrota/continue dependem FC01.
- **Ações/feedback:** navegar quatro atributos; acrescentar/reverter proposta;
  conferir antes/depois; confirmar uma vez. Sugerir saída com pontos guardados
  somente se regra for aprovada; até lá skip nunca descarta/gasta pontos em
  silêncio. Teto, pontos disponíveis e efeito precisam leitura inequívoca.
- **Hierarquia/simultâneos:** primeiro vitória/Alis; depois nível/pontos e opções;
  pose pode permanecer em repouso legível. Não exigir rival animado atrás do
  painel. Retrato/ícones só se necessários e orçados. Cue Phantasy Star tem
  proveniência/versão pendentes; animação, texto e sinal sonoro concordam.
- **Extremos/falhas:** zero pontos, todos os tetos, múltiplos níveis, 1–2 versus
  1–3 em testes de balanceamento, confirmação repetida, retry, último chefe,
  reset, texto de ganho e valores máximos. Se não houver outro combate após
  o chefe final, decidir recompensa/epílogo em vez de forçar escolha sem efeito.
- **Aceite:** jogador sabe o que ganhou e como a próxima luta muda; prévia não
  altera stats antes de confirmar; prêmio nunca duplicado. Testar início/meio/
  fim, builds puras e mistas, habilidade variada e ausência de influência no Versus.

### Cena 09 — encerramento

- **Finalidade/informação:** resolver ameaça e recompensar o percurso com epílogo
  coerente com o herói, retomando motivo da abertura.
- **Entrada/saída:** último confronto resolvido → desfecho FC04 → epílogo →
  retorno a 05/01 conforme FC02. Nenhum chefe extra por suposição.
- **Ações/feedback:** avanço/skip preserva resultado/desbloqueio único e destino;
  sinal claro de conclusão. Replay/créditos são propostas a fechar, não sistemas
  já aprovados automaticamente.
- **Hierarquia/simultâneos:** resultado, consequência no mundo, gesto do herói e
  mensagem final em sequência; texto, quadro/atores e música por beat, sem HUD
  competitivo esquecido nem todos os personagens obrigatoriamente em cena.
- **Extremos/falhas:** vitória final com recompensa Alis pendente, skip/reset,
  replay, derrota final/continue conforme GD04, dados de epílogo ausentes.
- **Aceite:** reconhecer o que foi resolvido e o destino do herói; partida termina
  e pode ser reiniciada sem objetos/comandos/save indevidos. Final não é só KO.

### Cena 02 — arena Kenseiden e fases de apresentação

**Direção do dono:** ambiente japonês escuro e belo, colunas, templo/castelo ao
fundo, possível estátua budista; Alex Kidd incorporado à pedra como easter egg;
papéis/fitas/selos ao vento, lanternas com luz perceptível e folhas ocasionais.
Estátua, desenho dos selos e arquitetura precisam referência identificada:
não tratar todos os símbolos religiosos como ornamentos intercambiáveis.
O rosto na pedra precisa confronto com captura da referência Kenseiden antes
da arte; memória do local exato não é prova. A presença desejada já é direção
válida do proprietário, independente dessa verificação histórica pendente.

**Composição e leitura:** chão e faixa de combate primeiro; colunas enquadram
sem cortar silhuetas, fundo dá profundidade por desenho/contraste. Easter egg
na faixa observável, sem placa/pisca/seta; reconhecível em tamanho nativo ao
observar, secundário durante troca de golpes. Não acrescenta colisão/recompensa.
Lanterna propõe luz local em BG; não alterar paleta compartilhada dos corpos
para fingir iluminação. Papéis têm peso/ponto de fixação e vento coerentes;
folhas não parecem projéteis, não cobrem rostos nem mascaram preparação.

**Simultaneidade a medir:** par de lutadores + HUD + objetos reais de combate
+ efeito autorizado + cenário animado + música/SFX; durante H1–H5, usar
composição narrativa própria. Sugerir alternância de detalhes ambientais,
sem assumir que todos animam continuamente. Se orçamento apertar, comparar
soluções BG/stream/residência antes de eliminar função; registrar resultado
visual, custo medido e decisão. Artista não recebe limite inventado de poses.

**Entrada/saída e extremos:** setup completo → apresentação contextual →
round → vitória/derrota → conversa/resultado. Repetir round não repete toda
cutscene por acidente. Testar ambos os lados, cantos, poses máximas, contraste
nos fundos claros/escuros, sobreposição dos efeitos, golpe durante fase mais
carregada da animação ambiente e saída para painel de Alis. Modo mudo mantém
ameaça compreensível; nenhum detalhe de cenário interfere com regra de combate.

**Aceite:** vídeo demonstra atmosfera viva, reconhecimento do easter egg sem
destaque artificial e leitura de luta preservada; revisão humana para anatomia,
composição e fidelidade; medições de recursos/scanline/VBlank/FPS no pior caso.
Screenshot estático não prova vento/luz/folha nem retorno de uma apresentação.

## Contratos de experiência das cenas — 2026-11-01

Vínculo: [GDD vigente](11-gdd.md#contrato-de-experiência--revisão-de-design-de-2026-11-01)
e [roteiro de interação](12-roteiro.md). Estas cláusulas são intenção e
critérios de teste; **não são budgets medidos**. Sistemas adicionais autorizados na direção de fã
acima seguem seus próprios contratos; este recorte anterior não os implementa.
Seleção = 01, duelo = 02, arcade = 03. D01 identifica somente a placa de
leitura do duelo cujo nome técnico histórico é `cena01_duel_read`.
As telas completas ainda não existem no consumidor; sem ROM, critérios ficam
pendentes. Nenhum valor de RAM, VRAM, áudio ou timing é deduzido destas tabelas.

### Cena 01 — seleção

**Finalidade/informação principal:** escolher uma identidade de luta e entender
quem está disponível. O roster registrado é nove heróis e quatro chefes;
disponibilidade/jogabilidade dos chefes aguarda decisão GD04. Não apresentar
uma célula de chefe como selecionável antes dessa decisão.

**Entrada, saída e transições:** entrada pelo começo do fluxo e retorno de
duelo/arcade conforme GD04. Inicialização mostra foco, identidade e estado
disponível/bloqueado coerentes. Confirmar uma escolha válida prepara a cena 02;
trocar foco não inicia carga de round nem muda seleção confirmada por engano.
Cancelar/reselecionar, comportamento nas bordas e repetição do direcional
precisam de comando e política selados em GD01. Não criar uma tela de título
ou opções não previstas só para resolver esse destino.

**Ações/feedback propostos:** navegar, inspecionar nome/identidade, confirmar e
corrigir escolha antes da luta. Foco visível e confirmação visual/sonora são
distintos; escolha indisponível informa o estado e mantém navegação possível.
O jogador não depende só de cor ou som para saber qual personagem escolheu.

**Hierarquia e simultaneidade:** primeiro foco/nome/disponibilidade, depois
imagem de identidade, depois contexto. Grid, marca de foco, nomes e imagem
selecionada disputam BG/P0/P1; não assumir treze lutadores animados simultâneos.
Não exige HUD de vida/timer/Super aqui. Música de seleção e SFX de navegação/
confirmação são funções propostas; composição e canais ainda não contratados.

| Situação | Resultado esperado e critério observável |
|---|---|
| Normal | Foco e nome correspondem ao mesmo ID; confirmação leva ao lutador escolhido no lado correto da cena 02. |
| Bordas/segurar/reentrada | Não há foco perdido, escolha dupla ou input de confirmação reaproveitado como ataque. Wrap/repeat aguardam GD01. |
| Célula indisponível | Estado visual inequívoco; não inicia luta vazia, sem depender de um som de erro. |
| Identidade/asset não disponível | Bloquear promoção da build; não exibir outro lutador, arte provisória ou seleção falsa como substituto. |
| Retorno de arcade/derrota | Foco, desbloqueios e seleção seguem a política aprovada; nenhuma persistência é inferida. |

**Qualidade/aceite:** testar seleção e correção sem instrução verbal,
legibilidade a 256×192 e correspondência seleção→round. Fonte de identidade
deve continuar reconhecível no retrato e no lutador. Não há budget nem prova
de seleção nesta revisão; responsável engenharia/UI + arte, decisão GD01/GD04.

### Cena 02 — duelo 1v1

O lote do espelho usa Alis em ambos os controles na arena da Cena 02.
O P1 inicia à esquerda. Cada traje segue o controle também após a
virada. A mesma paleta P1 atende toda a SAT. As duas lâminas podem
requerer composição P0 no mesmo tick. Orçar a sobreposição das duas
atrizes, inclusive queda, agarrão, HUD e PSG, com limite de oito
sprites por linha, 64 na SAT e 58 FPS funcionais em cada janela válida.
O recorte b32 de Hayato × Alis permanece como controle de comparação.

**Finalidade/informação principal:** administrar distância, ameaça e resposta,
entender a consequência e vencer melhor-de-três rounds. A leitura começa
antes do primeiro golpe e termina só depois de um resultado compreensível.

**Entrada e preparação:** receber IDs confirmados, carregar composição válida
com display desligado conforme TDD, estabelecer chão/posições/vida/estado de
round. Apresentações já contratadas não são gameplay. Distinguir visualmente
“preparando” de “controle liberado”; duração e skip dependem de decisão, sem
criar contagem falsa. Primeiro input de combate não pode vir de uma confirmação
mantida na seleção. Regras de reset de vida, posições e Super ficam explícitas
antes de implementar; barra entre rounds é GD02.

**Interação:** movimentos/guarda/especiais seguem somente os kits aprovados e
comandos futuros GD01. Para cada ação, observar input → preparação → ameaça →
hit/block/whiff → recuperação. Golpe do rival deve ter pista antes do contato;
IA não pode esconder a preparação para parecer mais difícil. Nível de reação,
frequência e padrões são hipóteses a testar, não vantagem por acesso ao input.

**Consequência/encerramento:** hit e guard produzem reação corporal/visual e
SFX distintos; whiff preserva o vazio do contato. Vida, timer e marcadores de
round devem representar estado real. Ao resolver o round, impedir dano/objeto
residual, mostrar vencedor/derrota e preparar próximo round ou cena 03.
Empate, double-KO, time-over, prioridade entre eventos simultâneos e retorno
após derrota ficam pendentes em GD04; não escolher vencedor pela ordem dos
atores no código.

**Hierarquia visual:** lutadores/arma ativa/ameaça primeiro; separação do chão
e apoio sustentam distância; nomes/vida/timer/round/Super informam estado real;
cenário apoia sem encobrir rosto, punho, ponta da arma ou leitura da guarda.
Não trocar identidade por silhuetas encolhidas nem congelar atuação para
acomodar HUD. Efeitos só comunicam eventos existentes e devem deixar contato
legível. Não usar brilho de cenário como falso hit ou ameaça.

**Simultaneidade contratável:** dois lutadores completos, BG/chão, nomes/vida/
timer/estado de round e Super quando implementado; objeto/efeito somente se
autorizado no movimento. Bumerangue de Social é uma instância ativa; a amostra
J.J. não autoriza projétil. Música, SFX de ataque/impacto/guarda e conclusão
competem nos canais PSG. Proposta de prioridade sem alocação de canais:
resultado/contato relevante acima de decoração; som interrompido deve restaurar
música sem nota presa. Nenhum asset ou canal novo foi produzido aqui.

| Situação | Teste de experiência e evidência necessária |
|---|---|
| Neutro e aproximação | Identificar quem controla, orientação, chão e distância; deslocamento corresponde ao input e à animação. |
| Hit / block / whiff | Mesmo golpe e distância controlada; ligar caixas, pose, vida/guard do rival, feedback e retorno; erro não acerta invisivelmente. |
| Face trocada/bordas/sobreposição | Preservar corpo, arma e identificação; colisão não depende da ordem de SAT nem sacrifica permanentemente um lutador. |
| Input mantido/solto/repetido | Sem ação automática não prevista, estado preso ou cancel involuntário; registrar primeiro quadro que aceita nova ação. |
| Duas ações/objeto/HUD/PSG simultâneos | Simular composição real e observar SAT/framebuffer/pior frame. Espaço livre na SAT total não garante linha livre. |
| Queda, guarda, Super e interrupção | Estado tem saída; golpe não captura baixo/projétil fora da regra; física aérea continua após hit. |
| KO/time-over/empate/último round | Resultado único e visível, nenhum ataque residual; destino correto e regras GD04 exercitadas. |
| Pose ainda não residente/asset inválido | Deadline perdido é defeito, não hitstop; não manter caixa ativa sobre pose velha nem aprovar ator omitido. Bloquear aceite e corrigir causa. |

**Qualidade/aceite:** ação compreensível e coerente com personagem, feedback
distinto, consequência correspondente ao contato, recuperação observável e
fim de round funcional. Exige a carga inteira e alvo60/piso58 por janela
válida (§133), pacing/worst-frame e áudio reais do mesmo SHA. Os pares
diagnósticos abaixo não pagam aproximação, contato, HUD dinâmico ou rounds.

### Cena 03 — progressão de arcade e retorno

**Finalidade/informação principal:** entender o resultado do duelo, o próximo
desafio e qualquer desbloqueio realmente conquistado. Hall→chefes/dificuldade
crescente pertence ao loop do GDD; ordem, critérios de liberação e persistência
ainda precisam GD04. Campanha, cutscenes e encerramento agora seguem a direção de fã acima;
não inventar suas escolhas ainda pendentes nem duplicar Arcade/História sem FC02.

**Entrada, saída e ações:** entrar com resultado único da cena 02; apresentar
resultado/próximo oponente e aguardar confirmação ou avanço conforme política
a decidir. Vitória não final prepara próximo duelo; conclusão retorna à
seleção conforme loop. Derrota/continue, cancel e recomeço aguardam decisão;
devem sempre conduzir a um estado conhecido, sem repetir concessão de prêmio.
Prévia de ameaça/identidade do oponente pode usar os retratos já previstos,
sem criar nova mecânica de scouting ou tela versus adicional.

**Feedback/hierarquia:** resultado primeiro, destino/próximo adversário depois,
recompensa só se efetivamente aplicada. Vitória/derrota não podem compartilhar
texto ou pose contraditórios. Personagens/retratos, nomes, indicador de etapa
e eventual marca de desbloqueio formam a composição; não exigir todos os
combatentes animados. HUD de luta deve ser encerrado, não congelado como se a
luta continuasse. Áudio de conclusão/transição dá respiro e prepara a próxima
entrada; duração, faixa e canais pendentes.

| Situação | Critério observável |
|---|---|
| Vitória intermediária | Resultado e próximo ID corretos; confirmação inicia o próximo duelo uma vez. |
| Último oponente | Encerramento legível e retorno à seleção; sem ID inexistente nem retorno infinito ao chefe. |
| Derrota/empate | Mensagem, pose e destino coerentes com GD04; não anunciar vitória por ausência de regra. |
| Input mantido/reentrada | Não saltar resultado sem política nem duplicar avanço/desbloqueio. |
| Recompensa já obtida | Estado permanece consistente; persistência e reinício definidos pelo dono, não presumir SRAM. |
| Dados incompletos | Não inventar adversário/prêmio para prosseguir; falha de contrato bloqueia promoção da build. |

**Qualidade/aceite:** o jogador consegue dizer o que ocorreu e como continuar;
dificuldade crescente é demonstrada por decisões/padrões legíveis, não apenas
HP aumentado. Testar um caminho completo seleção→duelo→resultado→reentrada
e os extremos antes de expandir conteúdo. Budget e implementação pendentes.

### D01 — amostra diagnóstica da leitura do duelo

**Propósito:** inspecionar o par Social/J.J., chão, nomes e medidores estáticos,
com entrada manual na animação aceita e retorno. É parte da preparação visual
da cena 02; não oferece a luta nem encerra um round.

Entrada: boot do perfil `MOF_CENA01=1, MOF_JJ_SAMPLE=2`; autoplay é ferramenta
diagnóstica. Botão 2 alterna autoplay, botão 1 solicita ação quando em guarda;
soltar/reapertar permite nova ação. Direcional não desloca os atores; não há
seleção, defesa, contato, perda de vida, timer ou transição arcade. Saída é
encerramento da sessão privada. Texto/medidores permanecem estáticos; não
apresentá-los ao jogador como HUD funcional.

Pior composição **conhecida**: par fixo em doze composições mediu pico 8 por
scanline; um objeto novo na mesma linha pode ultrapassar o limite. A placa P0
adiciona 12 padrões/384 B antes do loop; não acrescenta sprite. Não calcular
“folga para laser” de 64 menos 50 SAT: esse total não resolve scanline ou
transferência. Detalhes e fonte dos números estão na seção histórica da placa
abaixo. Aproximação/ataques simultâneos ainda não foram medidos.

QA desta revisão: ROM `90ea0f98febf4e047e6ca4637af1c454dd9ac7971e5b0bd00fec058c5ebf2405`,
sessão privada `d4d91c97840f45d1b46f85dab83e6db6`, encerrada. Duas ações
manuais e retorno/reentrada: 174/174 quadros conferidos; holds 7/4/2/3/6
preservados, guarda nos índices 102–131 e 154–173. Índices são zero-based
no vídeo stepped, não frames competitivos. Botão aplicado VDP198/250 e
preparação visível VDP201/253; intervalo ponte→imagem de três avanços, sem
medir o instante de aceite interno. Relatório/limites vinculados no memory
bank. FPS, VBlank, áudio, percepção contínua e combate permanecem pendentes.

### Passagem para arte e engenharia

Artista recebe intenção, fonte de identidade, ação inicial/final e critérios
de leitura; propõe atuação corporal e poses. Engenharia mede layout, pares
por pose/distância, P1/P0, tiles residentes/próximos, SAT/linha, RAM/ROM e
VBlank; devolve custo e causa concreta. Antes de mudar alcance, trajetória,
arma, escala relativa ou identidade para caber, registrar alternativa e
obter decisão do dono. Não reduzir silenciosamente desenhos ou função do golpe.

Primeiro negociar técnica de packing/residência e prioridade de informação,
preservando arte e comportamento aprovados. Toda alternativa tem controle,
delta, custo medido, efeito na experiência e estado de aceite. Os budgets
históricos são diagnósticos vinculados a seus SHAs; o budget integrado das
cenas 01–09 segue pendente. Conteúdo segue o GDD vigente; este documento
não fecha as decisões ainda abertas nem autoriza extensões além dele.

## J.J. — seleção aprovada pelo proprietário

A resposta “aprovado” fecha o conceptv5/fontev6, a proporção da Zillion,
os seis desenhos sem FX e o retorno apresentado com7/4/2/3/6. Preservar arte,
tempos e ROMs; decisão em `decisions/jj-zillion-character_owner_approval.json`.
Checkpointv7 registra o aceite sem inventar percepção contínua ou nova sessão.
As pendências de aceite nas seções anteriores são históricas. Objetos/FX,
combate completo, produção e homologação global continuam fora deste aceite.

## Histórico técnico anterior ao aceite

## Par J.J./Social vigente — fonte v6, dados v5 sem FX

Medição oficial das 12 composições (seis poses × duas faces): normal 8×8,
180 padrões/5.760 bytes residentes, máximo de 50 entradas SAT, pico 8/linha.
Canvas 104×88, pivô (48,80), origens X16/128 e Y64 mantêm chão visível Y143.
P1 única compartilhada de 15 códigos úteis, com os 902 pixels/índices/RGBA de
Social preservados. Sem efeito/projétil; não extrapolar esse pico para FX futuro.
Três builds32KiB, gates e QA260frames passaram. VBlank3.000frames por ROM:
base0derrame/mínimo213,stress1280derrame/mínimo224. FPS8s59,32/58,36 falhou;
confirmação20s59,79/59,84 passou, sem provar pacing porframe. Recibos em `out/diagnostics/jj_zillion_single_shot_v5/`.
A correção pontual da fonte6 tem zero delta SMS, com reuso explícito por hash.

## Histórico J.J. v1 — pulso incorporado supersedido pela direção sem FX

Amostra diagnóstica: guarda + cinco poses de disparo único, com pulso de laser finito em duas exposições, junto do Social preservado. Usar a mesma rota e escala comum do estudo anterior; paleta/material, registro de sola e grade nos dois sentidos entram no contrato desde o início. Tetos físicos 8/linha e 64 SAT; residência e pior VBlank do novo par ainda `pending`, incluindo degrau adicional. Contagens reais em `jj_zillion_single_shot_route_v1.json`; nada herdado do budget de Hayato.

## Seleção atual — fonte v4, somente tempos no perfil v7

Oito PNGs por lado e sete manifestos de cena por lado são byte-idênticos à v4.
O header inteiro difere somente na tabela8/1/2/7/2/5. Recursos e geometria são
reutilizados pela identidade dos arquivos; conversão oficial do perfil confirma
219padrões/7.008B,max53SAT,pico8. Não há distorção de lâmina, mudança de escala,
P1, posição ou equipamento. Aceite do dono: preview fonte com esses tempos.
QA nova passou260quadros nos dois sentidos, incluindo R02original e guarda.
Gravação nova480quadros exatos. FPS base59,71/59,46 em duas janelas8s;
VBlank3.000frames por ROM,0derrame,mínimo213 base/223 stress128, sessões fechadas.
SHAs v7 no memorybank; números v6 abaixo são históricos. O aceite humano da
fonte/tempos e a prova técnica desta amostra não aprovam combate completo.

## Histórico — fonte v6 rejeitada, tempo contextual e espada

Mesma cena diagnóstica, escala, P1, poses e posições da v4. Conversões
`converted_v6_left/right`: 220 padrões/7.040 bytes residentes, máximo 53
entradas SAT e pico de 8 sprites por linha nas 14 composições medidas pelo
adaptador normal 8×8. Sete PNGs por sentido são byte-idênticos à v4; somente
R02 tem delta de 110 pixels na região da lâmina. Social, corpo, sola e demais
poses preservados. Retângulo de amostragem [50,53,169,159] mantém a grade da
fonte sem mudar pixels. Componente solto da tentativa v5 foi reparado por patch
autorado da ponta, não pela remoção de pixels SMS. Todos os 16 PNGs passam
componentes min4/c8; materiais seguem revisão visual independente separada.
QA nova:260quadros exatos nos dois sentidos e480quadros de gravação real na
ROM direita. VBlank selado3.000frames por ROM:0derrame,mínimo213 base/223
stress128. FPS base59,74/59,42 em duas janelas8s. Esses números pertencem aos
SHAs v6 do memorybank; não aprovam qualidade temporal/percepção ou combate completo.

## Composição corrente — corte corporal, fonte v4

Mesmo par Hayato/Social sem cenário/HUD/áudio novos. P1 idêntica ao Socialv8,
15códigos úteis, uma única escala comum. Perfil8×8 explícito no adaptador
canônico:219padrões/7008B residentes em0..1FFF, PNT3800,SAT3F00, até53objetos
naSAT e8/scanline nas14composições. QA de ambas as orientações apresenta236quadros
exatos; vídeo nativo atual acrescenta480quadros exatos. VBlank selado3000frames:
zero derrame, mínimo213 base/223 stress128; FPS59,78/59,67 no perfil base.
Contagens estáticas, reprodução correta e throughput não aprovam expressividade.
Canvas88×88/pivô40,80, origens24/136,64 mantêm pixels na mesma tela/solo144.
Fases por pose e orientação estão nas receitas, sem omitir células visíveis.
Não aplicar budget histórico8×16 ou aprovação da guarda a esta sequência.

## Histórico: Hayato corte curto × guarda Social — diagnóstico 2026-10-29

Fonte4poses, mesma transformação x2/3,y6/7+extra2/3 e P1 da guarda anterior.
PGcanvas80×80,pivôSMS32,72;origens32,72 e144,72 invertidas noespelho.
Âncoras ópticas C01/C03/C04y126,guard/C02y127; todos osPNGs terminam72,
portanto últimaopaca143 no runtime.202patterns/6464B,33SAT máximo,pico8;
estas são contagens do emissor estático, não orçamento de VBlank observado.
Todos osframesresidentes, base atualiza sóSAT. Próximo degrau128B prefixo
residente correto, sem mudança visual. ROM e entrada/holds precisam de QA nova.
Não herdar FPS/VBlank do checkpoint estático. Fonte/previews e controles em
out/diagnostics/hayato_short_cut_v1/, próximo aceite no memorybank atual.

## Par diagnóstico Hayato + Dr. Social — 2026-10-29

GuardaHayato v2,source0b72e603…,materialmap2,registrobaseline3. Quatro pares:
guardas em ambos os lados e Socialjab contra guardaHayato nos dois sentidos.
Canvas porPNG80×80;pivôSMS(32,72);origens(32,72)/(144,72),trocadas noespelho;
solasvisíveisy143,boundary144. P1comum15códigos doSocialv8, P0fundo0x15.
Arma não entra na altura anatômica; source144×144 não é canvas obrigatório
para futuros movimentos. Mesma transformação de elenco; não normalizar altura
por bbox de equipamento. CorposSMS~58–60px no diagnóstico, sem claim de fechar
faixa absoluta68–72px da produção.

Guardas66patterns/2112B,32SAT,pico8; Social6poses contra guardaHayato
222patterns/7104B,35SAT máximo,pico8. Todasresidentes; baseSATsomenteVBlank.
Baseline3 inclui faseSocialJ04espelhado[5,9], medida após corrigir1px nos pés.
0derrame em3000frames,mínimo207; degrau+128B0derrame,mínimo218. FPSmédioNTSC
59,67/59,81 em8s. Não há prazo/streaming/dano/hitbox/açãoHayato aprovados.
Controle, revisão, SHAs, sessões privadas encerradas e índices no memorybank
atual e out/diagnostics/hayato_cps2_sample_v1/result.json. É checkpoint estático,
não cena de combate/entrega; ação própria depende da escolha já solicitada.

> Budget REAL por cena. **Autoridade #3.**
> Regra: **"estimado" é proibido neste arquivo.** Todo número aqui é medido,
> com o método da medição citado. Folga não medida é timidez (§18).

## Contrato de hardware (fixo, não negociável)
| Recurso | Limite físico |
|---------|---------------|
| Tela | 256×192 |
| VRAM | 16 KB |
| RAM | 8 KB |
| Sprites por scanline | 8 |
| Sprites na SAT | 64 |
| Paletas CRAM | 2 × 16: P0 para BG/HUD, P1 para todos os sprites; índice 0 transparente só para pixels de sprite; BG índice 0 sempre visível; P0 índice 0 é backdrop |
| Cores úteis simultâneas | 30 |
| Janela VBlank | ~4.5 ms (NTSC) — **não existe DMA** |
| ROM sem mapper | 48 KB |
| Padrão gráfico 4bpp | 8×8 px; 32 B; 512 padrões no total da VRAM |
| Janela de padrões para sprites | 256 padrões, selecionados pela base do reg. 6 |
| Objeto sprite | 8 px de largura; 8 ou 16 px de altura |
| CRAM | 32 entradas; até 15 cores comuns de sprite em P1; P0 usa 16 slots de BG/HUD, com índice 0 visível e reservado como backdrop no projeto |

Não existe limite físico universal de quadros por folha. O máximo por asset é
decisão de projeto, derivada de padrões residentes, compartilhamento, pools,
ROM/banking e upload por VBlank. O valor fica pendente no TDD até haver layout,
alocação e medição reais. Contagem de patterns da imagem não substitui
metasprite, SAT, sprites/scanline ou orçamento por cena.

### Prova de duas poses — Dr. Social (inventário, não orçamento de cena)
O padrão de escala está no GDD/TDD: *Fatal Fury Special* Game Gear, altura
proporcional ao viewport SMS e faixa-alvo do roster 66–72 px; canvas por pose
fica tile-alinhado e é dimensionado pelo conteúdo, não fixado em 96×96.

O candidato atual é
`data/source_art/asset_conversion_proofs/dr_social/dr_social_sms_keypose_proof_v4.json`.
Registra duas imagens 80×80 (10×10 tiles): idle com 42 padrões únicos; ação
com 47; união do par 89 (2.848 B brutos 4bpp). A v3 foi superada porque a
reamostragem achatava a terminação da bengala; a v4 usa o frame-fonte 06, em
que a ponta arredondada permanece legível. As duas são poses estáticas, não
quadros de animação, e mantêm pelo menos 1 px transparente em cada borda. A
contagem de padrões é inventário da arte, não alocação residente nem contagem
de objetos SAT. Metasprite, pico de scanline, pool VRAM/RAM, banking e carga
VBlank permanecem pendentes; não usar esses números para fechar o budget de
uma cena. O scan não encontrou ilhas opacas menores que 2 px; regiões por
material, anatomia, identidade visual do terminal da bengala e review artístico
seguem pendentes. A alocação de paleta runtime está em
`doc/palette_runtime_contract_v1.json`; não há 14 paletas de sprite separadas.

## Trecho diagnóstico CPS2 idle/jab — 2026-10-28

Owner e fonte: `dr_social_cps2_sample_v1.md`. ROM base SHA `f5d54b15…`,
32.768 B. Medição do pool e dos sete manifestos `scene_*.json` pelo pipeline
tall e `audit_sprite_line_sim.py`: 212 padrões/6.784 B residentes, 31 SAT e
pico8 por scanline em idle e J01–J06, zero overflow. Uma P1 comum de15 cores
úteis com o Ken autorizado. Sprites na janela0x0000..0x1FFF; tile0 vazio
compartilhado com fundo diagnóstico, PNT0x3800, SAT0x3F00. Não há cenário,
HUD, projéteis ou áudio neste inventário.

No setup, padrões/CRAM são carregados com display desligado. Em cada tick de
animação, somente SAT é copiada ao VDP; os desenhos ficam todos residentes.
Selo autônomo3.000frames no Emulicious: `vovf_delta=0`, `vline_min=207`.
Degrau medido de+128B de padrões corretos por VBlank: também zero derrames,
`vline_min=217`, em outra ROM/sessão identificada no relatório do lote.
Não há conversão desses valores em milissegundos CPU ou teto máximo.

SMRT em duas janelas8s:59,43/59,56fps; alvo NTSC passou no instrumento.
Janelas curtas anteriores falharam e permanecem registradas. Sem qualificação
PAL. Todos os números vêm de JSONs em `out/diagnostics/dr_social_cps2_sample_v1/`
e `out/evidence/sessions/`, com quatro sessões encerradas e QA visual nativa
independente1/1. Não se transporta o resultado para produção, gameplay ou
outros conteúdos. O orçamento integrado da Cena01 abaixo continua aberto.

## Trecho diagnóstico facial v5 — 2026-10-29

ROM `fc46d77b…`,32.768B: fonte v5 e receita SMS identificadas no handoff.
216 padrões/6.912B;31SAT em idle/J01/J02/J03/J05/J06 e32SAT em J04, pico8 em
todos os sete pares pelo conversor tall/simulador. Fonte larga v6 reprovou
J04/pico9 e não foi buildada. Layout/CRAM/transferências iguais à baseline,
com os novos patterns residentes. FPS8s59,62/59,79NTSC; selo3000frames,
zero derrames/mínimo207. Degrau128B medido em outra ROM SHA `a5c013a8…`,
zero derrames/mínimo217. Arte/contato/produção permanecem abertos; esses
números não pagam a Cena01 abaixo, cenário/HUD ou gameplay.

## Trecho diagnóstico contato v8 — 2026-10-29

Fonte/receita no handoff, ROM452cd565…/32.768B. Pelo conversor e sete manifestos
SAT:220padrões/7.040B,31SAT nas poses exceto J04=34, pico8 emtodos os pares.
GradeJ04(3,9)px compensada: controle idêntico nos oito PNGs mediu33SAT/pico9 e
foi reprovado sem build. O custo maior de SAT/patterns está incluído.
Performance: duas janelas8s59,62/59,74fpsNTSC; selo3000frames0derrame/mínimo207;
degrau128B,outra ROM7ce342bc…,0derrame/mínimo217. Quatro sessões encerradas;
120framebuffers independentes e21da linha temporal exatos. Esses números pagam
somente o diagnóstico residente; cenário/HUD/gameplay, PAL e produção da Cena01
continuam abertos. Não inferir orçamento pelo screenshot nem milissegundosCPU.

## Cena 01 — leitura do duelo

Finalidade no GDD: o jogador lê quem luta, a vida cheia e o chão antes da
ação. Esta placa usa o par já aprovado J.J. à direita e Dr. Social à esquerda
(`MOF_JJ_SAMPLE=2`), sem cenário ilustrado e sem timer falso.

Placa `cena01_plate_v1.png`, SHA-256
`be41497a29f8c9870a5d5f4b84e0d79a56423d0db94e968f2e69c19ac98bc44d`.
12 padrões de 32 B em tile 256 (`0x2000`), 384 B. PNT `0x3800`, 32×24, sem
bits 13–15. P0: backdrop `0x10`, chão `0x14`, aresta `0x2A`, contato/HUD
`0x00`, fio `0x0A`, texto `0x3F`, vida `0x08`. Sprites continuam no pool de
180 padrões / 5.760 B, máximo 50 SAT, pico 8/linha já medido no par. A placa
não adiciona sprite.

Contato: linha preta em Y143. No quadro 150 da ROM
`90ea0f98…`, as colunas de apoio dos dois lutadores têm pixel opaco nessa
linha ou na linha imediatamente acima, sem faixa de backdrop entre sola e
chão. A ROM `3a4a83ea…` fica preservada como a tentativa com a linha em Y144.

### Layout de VRAM declarado
| Região | Faixa | Tiles | Uso |
|--------|-------|-------|-----|
| patterns sprite | `0x0000` | 180 | par J.J./Social, inalterado |
| patterns BG | `0x2000` | 12 | HUD e chão |
| name table | `0x3800` | 32×24 | placa |
| SAT | `0x3F00` | até 50 | mesmo par |

### Orçamento worst-frame
A placa entra na VRAM antes do loop. O pior quadro do loop não foi medido
de novo nesta ROM. O número histórico do par sem placa não paga este SHA.

### Sprites por scanline
Pico 8 e máximo 50 na SAT, herdados das 12 composições do par v5. A placa
não soma objeto de sprite.

### fps observado
Não medido nesta ROM. O alvo continua 60, com piso 58.

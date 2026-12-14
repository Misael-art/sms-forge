# A Boca do Sol · ensaio de atuação

Estudo isolado de Shinobi. O [conceito anexado e escolhido pelo
proprietário](../../data/source_art/sprite_studies/joe_musashi_shadow_dancer_sms/joe_musashi_shadow_dancer_model_user_approved.png)
orienta proporção esguia, capuz, máscara branca, detalhes amarelos na
testa, gola em V e braçadeiras vermelhas. A [ficha de origem](../../data/source_art/sprite_studies/joe_musashi_shadow_dancer_sms/asset_lineage_record_concept_v1.json)
identifica o anexo. As mãos ficam livres. O espírito e a invocação são
hipóteses narrativas deste ensaio. A abertura oficial fica preservada.

## Roteiro e storyboard

Um ninja encara a plateia de frente. As duas mãos vazias entram no eixo
do olhar. Ele sela o espaço entre elas, cruza os dedos e levanta um
último sinal. «Sol negro, desperta!» O fogo tinge o tecido por baixo.
Quando ele rompe o selo, aparece uma máscara de cerâmica. Os olhos dela
respondem ao brilho do ninja. Abre-se uma segunda boca e a chama toma a
tela. O brilho cai. Ficam as brasas.

| Exposição | Marca de leitura em 256 × 192 | Ação e som | Condição de corte |
| --- | --- | --- | --- |
| A1–A2 | Rosto centrado em x128. Palmas nas metades opostas do quadro. | Abrir a luz dos olhos e estreitar a distância entre as mãos. | Ambas continuam legíveis antes do contato. |
| A3–A4 | Junta das mãos em x128, abaixo da faixa dos olhos. | Acento no contato, rotação para o entrelace. | O polegar e o recorte dos dedos mudam juntos. |
| A5 | Indicadores apontam de baixo para o olhar. | Voz digitalizada e calor crescente. | Preservar o último som da invocação. |
| A6 | Mãos saem do eixo em direções opostas. | Romper o selo com o rosto iluminado. | Abrir espaço à revelação. |
| B1–B2 | Testa, olhos e dentes maiores que a face humana, mesmo eixo. | Luz vem da fenda da boca. Ataque no primeiro campo do grito. | Mandíbula aberta antes da onda. |
| B3–B4 | Faixa cheia, dos pés do quadro ao alto. | A frente quente troca o desenho do centro, ilumina e apaga. | Restam brasas, depois escuro para o retorno. |

## Contrato de cor e camadas

O fundo visível é preto (P0, índice 0). Índices 1–4 vestem o capuz
e a máscara, do cinza de sombra ao branco. 5 e 6 são vinho e vermelho na
gola e nas braçadeiras. 9 a 11 modelam a pele em cobre e amarelo alaranjado.
A faixa da testa recebe 14, amarelo. As chamas laterais têm 7, 8, 12 e 15
reservados. Com o ator fora de quadro, 12 acende a cerâmica e 13 a 15
acendem os olhos do espírito. A expressão
de calor usa substituições de CRAM por função, com o contorno protegido.
O olhar permanece alinhado da primeira mão aberta ao sinal erguido.
A máscara tem simetria ritual em torno da junta central. O fogo tem
duas fontes de desenho distintas. As faíscas livres usam P1.

PNT alternada em 3000h e 3800h, padrão 0 reservado à faísca. A outra página
só pode usar posições livres durante a carga. Sem rolagem vertical.
Atores e grandes massas de fogo em BG, brasas 8 × 8 em SAT independente.
O ponto mais caro para revisão é a troca da máscara para a onda de
fogo com faíscas no ar, cor nova e som. Antes da tradução, o limite
de trabalho é seis faíscas simultâneas e nenhuma outra entrada de SAT.
A folha gerada e os hashes das pranchas fixam o que efetivamente entrou.
O planejamento precisa de revisão de quadro, movimento, áudio e pior
VBlank na ROM antes de qualquer promoção.

## Exposição R2 e autoria

O roteiro e a montagem do piloto são originais. As duas pranchas de
autoria vieram do ImageGen do coordenador. [A2](../../data/source_art/scenes/ritual_piloto/A2.png)
adapta a ficha acima em seis ações. [B](../../data/source_art/scenes/ritual_piloto/B.png)
fornece dois desenhos da máscara, duas chamas e a ponta da faísca.
O empacotador lê o SHA do anexo no registro de origem e confere o arquivo.
Grava os SHA das pranchas e do payload em `visual.json`.

| Intervalo NTSC [início, fim) | Mudança publicada |
| --- | --- |
| 0–32 | Faixa de ouro seguida do olhar. Palmas afastadas. |
| 32–60 | Antebraços convergem e o fogo começa na base das mangas. |
| 60–88 | Palmas juntas. Acento de contato. |
| 88–116 | Trava dos dedos. Chamas nas bordas. |
| 116–214 | Sinal erguido. A voz entra em 124 e a luz oscila pelas bordas. |
| 214–246 | Abertura das mãos e resposta do traje à luz. |
| 246–278 | Os olhos antecedem o rosto da máscara. |
| 278–310 | Grito e mudança na cor da cerâmica. |
| 310–342 | Chama larga. |
| 342–408 | Segunda onda com centro redesenhado. Dissipação em 374, preto em 402. |

A figura de 176 × 176 se apoia em (40, 16). O recorte comum até y79
trava o eixo do olhar. O entrelace conserva o desenho central assimétrico.
O restante usa a metade esquerda e flips horizontais para caber em VRAM.
A primeira versão perdia a cor amarela e deixava a manga terminar em
uma linha reta. Na R2 as sombras das bordas ficam atrás das chamas, o
branco tem índice estável e apenas a sombra recebe a luz quente. Ainda
há simetria no fogo e a pose dos indicadores é sustentada durante a voz.
A animação entre gestos ocorre por cortes. Não há interpolação dos dedos.

A página em preparação reúne os pares de padrões por igualdade exata.
Ocupação máxima planejada de 347 posições com a faísca, entre o sinal e a
abertura das mãos. A primeira carga acontece com display desligado. Cada
chamada de `ritual_frame` em VBlank emite até 256 bytes de padrões ou PNT
mais 16 de CRAM e 19 de SAT. Durante a voz, o limite para padrões ou PNT
é 64 bytes. Os cinco bancos visuais começam no banco 4 do slot 2. O dono
do loop chama `ritual_init` uma vez por entrada antes de ligar a tela.
No retorno à luta, o consumidor precisa restabelecer R2, R6, SAT, mapa,
paletas, áudio, scroll e handlers. A integração permanece fora deste ensaio.

## Conferência

Executar da raiz do SMSForge com o wrapper do projeto. Um destino novo
evita atualizar a evidência de uma ROM anterior.

```sh
project=SMS_projects/master_of_fighters
src=$project/tools/ritual_piloto
art=$project/data/source_art/scenes/ritual_piloto
out=$project/out/diagnostics/ritual_piloto_r2
tools/sms_wrapper/run_host.sh rtk proxy python -B "$src/pack_ritual.py" --art-a "$art/A2.png" --art-b "$art/B.png" --out "$out"
tools/sms_wrapper/run_host.sh rtk proxy python -B "$src/conferir_visual.py" "$out"
```

A verificação offline reconstrói padrões, flips, paleta e faíscas. O
comparador aceita `--rgb24 ARQUIVO --primeiro CAMPO` para o trecho
contínuo de 408 campos. `exposicoes.png` é uma folha de previsão.
`marcas.json` separa a voz do corte e testa os recortes dos olhos e
das mãos. Os testes do pacote não medem o VBlank. A sessão privada,
os testes de input e de som, o julgamento do movimento e a aprovação
da atuação são verificações separadas.

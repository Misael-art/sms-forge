# skill: sms-sprite-animation

Use para atuação em cutscenes, gestos, idle, walk, golpe, hit, KO e ciclos.
Metasprite e SAT: `sms-sprites-metasprite.md`. Esta skill é **semântica**.
Em jogos de luta, usar a [direção do lutador](sms-fighter-direction.md) para
derivar locomoção, assinatura corporal e contrajogo do sheet e do GDD.
O [fluxo do par em combate](../workflows/playable-fighter.md) acompanha a
mesma ação até a reação observada do adversário.

Na revisão de cor, alinhe os quadros vizinhos pelo pivô da ação e assista à
transição a 1×. Em Alis o realce da saia sumia entre dois quadros corretos.
Escolha pontos de luz e sombra na fonte revista e acompanhe-os nas poses em
que o tecido fica exposto. Registre a oclusão quando ela explica a mudança.
Para a folha indexada, `regions[].samples` no perfil de
`audit_sprite_cutout.py` fixa quadro (base zero, ordem de leitura), posição
na região e cor, por exemplo `{"frame":1,"at_px":[3,2],"rgb":"#FF55AA"}`.
Confira o lado, traje e pose realmente apresentados, sobretudo se a arte se
divide entre BG e SAT. O perfil verifica os pontos declarados. Máscara
completa e cadência pedem comparação do pacote e vídeo da ROM.

## Atuação antes do acabamento

Intenção do golpe → estudo curto de referências autorizadas → coreografia
corporal → poses gestuais → teste temporal preliminar → revisão do movimento
→ acabamento → conversão e ROM. Referência tem papel e SHA: não extrair
identidade, equipamento ou moveset de uma fonte autorizada apenas para ritmo.

No brief, definir função, personalidade, alvo e contrajogo; desenhar linha de
ação e silhueta de preparação, execução, acompanhamento e recuperação. Traçar
apoio/transferência de peso, quadril–tronco–ombros, cadeias dos membros,
empunhadura e arco da arma. Corpo apoiado pode girar, comprimir e inclinar;
preservar comprimentos e identidade não significa fixar cabeça, quadril, pés
e roupa no mesmo pixel. Arma rígida não exige corpo rígido. Cabelo, tecido e
acessórios respondem à ação com atraso coerente, sem movimento ornamental
obrigatório. Diagrama de juntas é estudo esquemático, nunca pixel final.

Antes de acabamento, reproduzir o gesto na duração proposta. Comparar
deslocamento entre poses (espaçamento) e tempo de exposição (timing)
separadamente: holds diferentes não demonstram aceleração. Acrescentar desenho
somente para fechar uma lacuna identificada de trajetória, leitura ou retorno.
Mais desenhos e sete princípios declarados não são pontuação de qualidade.
Registrar por princípio efeito planejado, efeito observado e pendência; a
contagem exigida pelo contrato continua uma verificação de cobertura.

Testar cedo a sobrevivência de rosto/mãos/arma na escala SMS e a composição do
par, antes de expandir atlas. A amostra é definida pela ação e pelo projeto;
seis poses de Hayato ou Social não são mínimo/preset universal. Converter não
autoriza redesenhar atuação ou reduzir individualmente a pose larga.

## Decisão temporal

Em [cutscenes](../workflows/cutscene-production.md), separe três trilhas.

1. **Trajetória.** Trace posição por exposição e confira os deltas depois
   de arredondar. Para uma entrada veloz, diminua o passo até o assentamento.
   Controle a distância da sombra em relação ao ator. Faça o nome acompanhar
   a direção de entrada sem cobrir a leitura. Confira ambos os lados.
2. **Gesto.** Na passagem, reveja a inversão de sobreposição e o contato.
   Para uma guarda viva, distribua o peso entre apoios e anime respiração
   com ritmos próprios para peito e pálpebras. Para uma reação, preserve
   a feição de partida tempo suficiente para que se perceba a mudança.
3. **Movimento secundário.** Inicie o vento ainda na entrada. Fixe raiz e
   costura, atrase as pontas de cabelo, manga ou faixa e deixe-as recuperar.
   Anime o recorte local por padrões ou sprites. Alinhe os cels ao pivô do
   ator e compare a área firme com a móvel sob a mesma iluminação.

Veja a sequência contínua a 1×. Confira se o trecho efetivamente visível
permite ler antecipação, mudança e repouso. Uma pose isolada pode passar
na comparação de identidade e ainda perder a ação na montagem.

### Quando as mãos parecem soltas

Cubra as mãos na reprodução. Se o gesto exige força, ainda se percebe a
preparação e a soltura nos ombros, nas mangas e nos cotovelos? Descubra
onde o movimento se interrompe. Compare a pose inteira e a animação local
na mesma duração. Se o braço muda de direção ou de sobreposição, redesenhe
o conjunto nessa passagem. Reserve a troca local para dedos, tecido e
detalhes que realmente se movem sobre um apoio firme.

Proteja só a região estável do rosto. Um recorte de mãos que muda pode
passar no teste de pixels com os braços desconectados. Para enfatizar o
olhar durante a pausa, derive o close do próprio desenho e confira os
quadros dos dois lados do corte. Retome o mesmo contato antes da ruptura.
Se o gesto depende da fala, alinhe a soltura à [sílaba de força](sms-psg-audio.md#fala-digitalizada-em-cena).

### Sustentar uma expressão

Separe o tempo de reconhecer a figura, o de perceber a mudança e o de
ver o resultado antes da oclusão. Numa boca que se abre, fixe a arcada
superior, mova a mandíbula e recorte a luz atrás dos dentes. Sustente a
abertura com variação interna. Deixe o efeito cruzar a silhueta depois
da leitura. Se o ápice parece curto, confira o último campo desobstruído
antes de alongar a dissipação.

Aplicar o checkpoint de `workflows/art-review.md`: imagens, análise quadro a
quadro, ordem/exposição, percepção contínua, apresentação ROM e aceite do dono
são eixos separados. Uma interface que só entrega stills deixa percepção em
`needs_evidence`. Preparar mídias exatas normal/lenta e intervalos a observar,
preservar controle e encerrar a repetição de revisões equivalentes. Não gerar
ou buildar para preencher uma limitação de percepção. Após observação real,
decidir manter, ajustar exposições ou corrigir a pose responsável.

Após decisão explícita do dono, conservar o aceite por arte **e timing**,
conforme `art-review.md`. Um timing alternativo pode resolver a percepção sem
novo desenho (Hayato); deformar arma pode sugerir outra trajetória e piorar
o golpe. Testar a causa observada antes de adicionar smear/poses. Percepção
não estabelecida do agente permanece declarada sem reabrir a decisão humana.

## Princípios (ênfase SMS)

Considere os 12: squash/stretch, anticipation, staging, straight ahead/pose to
pose, follow-through/overlap, slow in/slow out, arcs, secondary action, timing,
exaggeration, solid drawing e appeal. Marque quais serão aplicados com pista
planejada e IDs de quadro, e justifique os não aplicados. Cada animação precisa
aplicar pelo menos sete princípios de forma contextual; enumerar sete nomes sem
efeito visível planejado não satisfaz a regra. Pista de planejamento não prova
o resultado desenhado.

## Contrato obrigatório antes de gerar a folha

Para cada ação, registrar em manifest versionado:

- ID/nome, gatilho e finalidade; `loop` ou transição;
- pose/estado inicial e pose/estado final;
- IDs das poses-fonte, contagem de imagens distintas e duração provisória por
  pose, em ticks lógicos definidos;
- trilha frame a frame do personagem e de cada objeto/efeito animado, com estado
  inicial/final e contagem de poses da entidade;
- lifetime próprio de projétil/efeito: evento de lançamento, retorno/colisão ou
  remoção e timeline independente quando ultrapassar a sequência do ator;
- os 12 princípios, no mínimo sete aplicados e ligados a IDs de quadro; motivos
  contextuais para os demais;
- trajetória/velocidade/apoios, hitbox e fases startup/active/recovery quando
  houver locomoção ou golpe;
- contagens de hardware em campos próprios: objetos 8×8/8×16 por quadro,
  padrões únicos/compartilhados, RAM/ROM, residência, SAT/scanline e VBlank.

`source_pose_count` conta desenhos de pose. Não chamar cada pose de “um sprite
VDP”: um quadro pode exigir vários objetos físicos e várias poses podem
compartilhar tiles. Se os pixels ou medição ainda não existem, declarar
contagem hardware `pending`/`null`, sem estimativa tratada como fato.

Para SMS, declarar definição de tick em NTSC/PAL e manter movimento discreto em
inteiros/Q8.8; não usar `float`/`double` no runtime Z80. Cada golpe registra
resposta/contrajogo e hipótese de balanceamento. Maior alcance, dano e cobertura
precisam de custo coerente em startup, recovery, recurso ou vulnerabilidade.
Alcance da hitbox segue silhueta e arma desenhadas; trajetória de personagem,
arma e projétil é contínua e não atravessa mãos, corpo ou cenário.

Gate de contrato: `audit_animation_contract.py --manifest <json>` e
`audit_animation_contract.py --self-check`. Depois que os PNGs existirem,
executar também `audit_animation_semantics.py`; os dois gates medem coisas
diferentes.

Para montar a folha de exposição, acrescente `--exposure-sheet ID` ao gate
do contrato. Ela liga os ticks de cada pose às trilhas do corpo e dos objetos.
Na revisão, marque o apoio, o ponto condutor e a silhueta da ameaça no
rascunho. Compare o último tick de uma exposição e o primeiro da seguinte.
Na ROM, procure as mesmas fronteiras no frame apresentado e no estado lógico.

## Cobertura do moveset autorizado (fighting / action)

Cruze os estados do GDD com a lista de conferência: idle, walk/advance, retreat,
crouch, jump, landing, guard, hit, knockdown, get-up, ataques de cada função,
special, throw, victory e defeat. Para o conjunto autorizado, cubra entrada,
permanência, interrupção e saída para o próximo estado. Funções ausentes do
design ficam identificadas como fora de escopo. Em dois botões, use o mapa
autorizado pelo designer para distinguir toque, combinação ou carga.

Não colapse estados que têm gatilhos/leituras diferentes (ex.: derrota por
tempo e empate; queda e recuperação; retratos versus neutro/vitória/derrota).
Para o primeiro exercício Dr. Social, preservar a lista completa de
`required_sequence_ids` em `doc/dr_social_animation_contract_v1.json`; ela é o
caso de validação desta skill, não aprovação de moveset ou de pixel art.

## Reprovação permanente

- frames apenas reordenados
- ações semanticamente iguais com nomes diferentes
- fragmentos da célula vizinha
- fundo incorporado / contato transparente
- pivot inconsistente
- preview diferente do strip
- vista frontal usada como corrida lateral
- silhueta preenchida chamada de lineart
- derivação mecânica chamada de autoria nativa
- smear que parece sujeira ou ilha

## Medição

Estados devem preservar a ação e o timing contratados, sem clone/rename.
Elementos AIR distintos podem usar a mesma imagem; não exigir mudança RGB
em cada elemento nem fundir holds para satisfazer um gate. Idle periódico pode
terminar no mesmo RGB inicial. Medir a timeline completa e rever a ação do
ator: variação de HUD não prova animação (§97).
Hitstop/recovery são frames, não adjetivos. Scanline: `audit_sprite_line_sim.py`
antes de animar um elenco inteiro na mesma linha.
Gate: `audit_animation_semantics.py` (permutação, clone, ciclo idêntico, pivot, roster).

Importação AIR usa `air_identity_timing`/`--require-air-identity` (§100): IDs
fonte/ROM por N+1 fronteiras, incluindo terminal. O produtor fonte
`mugen2sms/analysis/air_source_identity.py` registra IDs `ação:elemento`, SHA
do pacote/AIR, offsets, flips e CLSN; é source-only, não trace da ROM. Rejeita
LoopStart explícito e duração infinita/ambígua no perfil de passagem finita.
Não converter automaticamente guard hold `-1`, GUARDEND ou fases de salto
em loop local e chamar isso de fidelidade. Declare a política no manifest,
os papéis consumidos e as limitações; veja `sms-mugen-source-semantics.md`.

Review independente: `quality_review_router.py` domínio `animation`.
Não simule aprovação humana da incumbente.

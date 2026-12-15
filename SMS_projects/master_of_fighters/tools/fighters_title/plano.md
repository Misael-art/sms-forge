# Fighters of Masters · beta 003

| Trecho NTSC | Janela de 256 × 192 | Som e controle |
|---|---|---|
| Até 1346 de Mundos em Choque, exclusivo | Preservar os cinco caminhos de luta | Manter o arranjo anterior |
| Ataque e chegada | Marca em duas linhas entre y8 e y104, faixa central com OF, faíscas em primeiro plano | Resolver a música de abertura e introduzir a resposta do título |
| Espera livre | Convite em y112–127, créditos em y136–187 | Repetir apenas o tema. Exigir nova pressão de 1 ou 2 |
| Menu | Marca compacta até y56. Linhas de 16 px a partir de y64. Indicações embaixo | Conservar a fase da música. Realçar só a opção corrente |

Orçar até 448 padrões por tela com PNT em 3800h. As letras são desenho
tipográfico original com ombros chanfrados e inclinação à direita. Usar
a fonte pequena de alis_lettering nos créditos. Cores chapadas P0 no título,
P1 para cursor, luz e escolha. Testar seis sprites de 8 × 8 na mesma linha
como limite conservador antes da montagem. Conferir extremos do menu,
cancelamento, botão mantido, troca de música e nova volta do tema na ROM.

## Reprodução a partir da v002 local

A base de produção inclui o manifesto e a ROM em `changelog/roms/build_v002`,
o registro do sorteio e os fontes, painéis e streams de áudio que a produziram.
O Git isolado não contém esse pacote. A ponte do menu em `src/alis_chapter.c`
usa rotinas do prólogo que existem nessa base local. O delta
[bridge-v002.patch](bridge-v002.patch) preserva apenas a mudança da cena 05.
O checkout de produção já tem a ponte aplicada. Para recuperar outra cópia
da v002, conferir o SHA-256 do fonte antes de aplicar a diferença na raiz.

| Estado de alis_chapter.c | SHA-256 |
|---|---|
| v002 | `e10200e9ff63f95f5270d36458516f67831d3376786b57a47471d10c4fdf249f` |
| Com ponte | `6e94d69027fdaf31afb7e5bc7ffb4b584e07a89520f00ab13772d8105ca9ceb1` |

1. Com o Python gerenciado e `tools/sms_wrapper` em PYTHONPATH, executar
   `pack.py`. O arquivo `out/diagnostics/fighters_title/receipt.json`
   registra tintas, contagens, origens e o início do loop.
2. Compilar pelo wrapper `build_inner.py` com o projeto, o manifesto
   `out/diagnostics/fighters_title/build.json` e um diretório candidato novo.
   Conferir os bancos 109–146 contra `opening-ui.bin` e o PSG dentro do
   banco 26. Uma nona entrada de dados em makesms já produziu uma ROM
   sem as telas, embora o utilitário tenha saído com sucesso.
3. Executar `replay.py NOME_DA_CANDIDATA ID_NOVO full` e depois
   `replay.py NOME_DA_CANDIDATA OUTRO_ID movie`. Conferir o endereço e
   o layout da sonda a cada mudança do mapa. Cada sessão privada escreve
   evidências em `out/qa/fighters_title/ID`. Usar `apresentar.py PASTA_DO_FILME`
   enquanto a captura RGB ainda estiver disponível. O WAV inclui a passagem
   de abertura e os sons de navegação. Os FPS de aceite vêm da sonda da ROM.

## Abertura integrada e seleção piloto

| Campos de Mundos em Choque | Fonte e destino |
|---|---|
| 0–557 | Viaduto, mundos e alerta da v002 |
| 558–782 | Um dos cinco encontros da v002, com o mesmo sorteio |
| 783–1304 | 522 quadros do J.J. e do duelo na R17, incluindo o clarão |
| A partir de 1305 | A marca plural da interface toma o lugar do letreiro provisório. O último azul permanece durante a carga de quatro campos adicionais. O PSG da R17 resolve antes de Pulso de Dois Mundos |
| Após o menu, só na candidata de seleção | Retrato e miniatura à esquerda, grade de nove ao centro e painel reservado ao 2P à direita. Direção muda o foco entre os dois lutadores disponíveis, 1 confirma e 2 retorna |

A montagem usa o cartucho de referência do piloto R17 e a candidata de
título de hash 3ce2c855 como fontes locais. O empacotador reendereça
os dados do piloto para a janela de 1 KiB do mapper no slot 0 e confere
cada carga que chega à VRAM. Usar os fontes locais e os hashes do recibo
de cada ROM. O [delta adicional](front-v003.patch) registra a diferença
sobre os dois fontes históricos locais que ainda estão fora do Git.
Na base oficial, usar somente o primeiro trecho, de mundos_native.inc.
O segundo liga a confirmação de Alis diretamente ao prólogo no piloto
de seleção. Ambos já estão aplicados no checkout local.

1. Depois do pack de título, executar `final.py fighters_final` para a
   abertura ou `escolha.py` para a candidata. Compilar com build_inner.py
   e o build.json da pasta correspondente em out/diagnostics.
2. Executar `final.py PASTA ROM` para conferir as transferências e os
   bancos. Executar `replay.py CANDIDATA ID climax full` e em outra
   sessão `replay.py CANDIDATA ID_FILME climax movie`. Acrescentar `grid`
   aos dois para a seleção. A opção `nominal` abre o arquivo de out/rom
   e exige que seja idêntico ao candidato solicitado.
3. Usar `conferir_final.py PASTA_DO_FILME` e o alinhamento musical do
   piloto antes de `apresentar.py`. A primeira versão desligava o vídeo
   um campo cedo. Uma câmera aparentemente correta e 521 coincidências
   não detectariam o preto que interrompia a passagem no último campo.

## Do seletor R2 ao primeiro comando

O perfil MOF_ALIS_MATCHUP=2 substitui a página 60 do antigo VS e preserva
a música da 61. Executar jornada.py após escolha.py. O recibo identifica
a v2 da grade usada para extrair os padrões do porto e as fontes de áudio.
Os dados de apresentação entram a partir do banco 162. O perfil 1 continua
com o encontro anterior. As páginas do sorteio de abertura ficam intocadas.

| Campos locais, fim exclusivo | Encenação e foco | Som e saída |
|---|---|---|
| 0–60 e 60–120 | P1 à direita do próprio rastro, P2 entra do sentido oposto. Sombra, cor, assentamento e piscada | Trecho do encontro da abertura |
| 120–258 | Corte diagonal. VS na descarga, faíscas, nomes e olhares convergentes. Mundo do P2 sob a faixa direita | O último pulso antecede o corte uniforme |
| 258–450 | A janela central abre, segura e abre de novo. A sombra do nome entra antes da face dourada. O porto percorre 48 px à esquerda | Pulso de Dois Mundos |
| Arena, 0–144 | Lutadores reais. Fala do P1 e resposta de Alis ou de seu Eco, acima de cada lado | Somente no primeiro round |
| Chamada, 0–156 | Round por 48 campos, 3, 2 e 1 por 24 cada, LUTA! por 36 | Acentos PSG. Ao retirar a chamada, liberar o controle e o relógio e iniciar o tema da luta |

O motor atual fixa Alis no segundo controle. Contra Alis, o oponente é
o Eco de Palma. O cartão continua associado a Phantasy Star nas duas rotas.
O prólogo de Alis em História conserva seu retorno à grade.
Para registrar a transição use replay.py CANDIDATA ID journey movie.
Acrescente hayato para trocar o P1, versus ou training para mudar o modo,
e full para medir o jogo após o último comando. Use apresentar.py com a
pasta da gravação para reproduzir a saída do VDP com o áudio da sessão.

A receita usa a ROM select_02 com SHA fixo e os módulos locais encontro,
mundos_cels e pack_mundos_cels. Após gerar a candidata com o manifesto
`out/diagnostics/fighters_journey/build.json`, executar `jornada.py ROM` para
comparar o conteúdo das oito páginas novas, a abertura e a música de luta.
Executar `conferir_jornada.py --self-check` e depois `conferir_jornada.py PASTA`
na pasta de cada replay. O relatório cadencia.json inclui as transferências
no intervalo completo da apresentação. As duas janelas de 120 campos de
combate contam separadamente para o piso de 58 FPS. Em journey_04 o teste
reprova nesse trecho. Para comparação com select_02, usar baseline tanto
na gravação quanto na conferência.

## Seleção R3 · retrato do P1

O direcional desloca o marcador na primeira atualização. A grade e a reserva
do P2 ficam na segunda paleta. O índice 15 dessa paleta pertence às
letras do nome. Três pulsos de sete campos trocam o amarelo pelo branco
e voltam ao amarelo. A moldura e o marcador ficam vermelhos. Alterar o
índice vermelho compartilhado com o título fazia SELECT e 2P piscarem.

| Campos locais | Imagem e controle |
|---|---|
| 0–5 | Atualizar a moldura, recolher miniatura e nome. Carregar o contorno nos slots liberados. Uma nova direção reinicia a entrada sem desligar o vídeo. |
| 6–27 | Deslocar a sombra até a marca, acender o contorno e carregar o retrato sob o mapa da sombra. |
| 28–37 | Deslocar o retrato colorido da esquerda para a direita, com a rampa de luz da abertura. |
| 38–44 | Restaurar a placa de nome e a miniatura em guarda. Em espera a miniatura alterna a cada 16 campos. |
| 48 campos após a confirmação | Aplicar duas rajadas com a cadência do Mundo Vermelho, segurando o rosto e atrasando a resposta do tecido. Uma confirmação antecipada fica registrada até a chegada. |

Para reproduzir a partir do lote local journey_04, executar `entrada.py`
com os diretórios do wrapper, do projeto tools e de fighters_title no
PYTHONPATH. Usar o manifesto de fighters_select_r3 no wrapper e conferir
com `entrada.py ROM`, `jornada.py ROM` e `final.py fighters_select_r2 ROM`.
A página 170 contém a grade fixa. As três seguintes levam pacotes para
o VBlank. A partir de 174, cortes.py monta um fluxo alternativo do J.J.
Os dados originais de 109 a 169 continuam disponíveis para comparação.

Usar `replay.py CANDIDATA ID motion movie hayato` e repetir com outro ID e
`alis` no lugar de `hayato`. Com a sessão encerrada, executar
`apresentar.py PASTA` e `conferir_entrada.py PASTA PERSONAGEM` após o
autoteste. A prova compara o framebuffer durante a navegação, a inversão
rápida e a confirmação. Para medir a espera e testar o cancelamento durante
a entrada, usar `replay.py CANDIDATA ID motion full`.

### Abertura e atalhos da mesma candidata

Na base local de journey_04, o [delta de abertura](boot-select.patch)
altera os dois primeiros leitores de controle e o despachante de vídeo
da abertura. Já aplicado no checkout de produção. O botão mantido na
troca é absorvido pela próxima cena. Em `replay.py CANDIDATA ID shortcuts`
o replay segura 1 por 136 campos, 2 por 95 e 1 por 84. Verificar pelos
estados e pelos quadros a chegada a projeto, abertura e título.

O comando `replay.py CANDIDATA ID climax bridges movie` grava o fim da
abertura. Usar `conferir_cortes.py --self-check`, `conferir_cortes.py PASTA`
e `apresentar.py PASTA`. O comparador antigo continua exigindo cópia
exata dos 522 campos da R17 para a v003. O novo fixa a mesma origem no
tempo e compara todos os campos ilustrados. Os 86 campos pretos de carga
são os únicos autorizados a mudar. Conferir os acentos e o clarão final.

Na luta, oito trocas de pose distribuem as escritas da próxima pose
pelo mapa oculto e pelos padrões livres, com imagem ligada. Em nove
mudanças de plano que reocupam a VRAM, as transferências longas ainda
usam o vídeo desligado. O registrador de borda produz linhas azuis em
movimento enquanto os blocos chegam. A carga inicial termina seis
campos antes, dando ao primeiro retrato esse tempo de tela adicional.

## v005 · produção sobre a v004 local

Usar a árvore de produção com a versão de `tools/pack_alis_matchup.py`
que expõe `recording_frames` e o acervo PSG e FM local. O Git isolado não
contém a arte nem as músicas. A [ponte](ponte-v005.patch) registra somente
as três mudanças em `src/alis_chapter.c` sobre o arquivo de produção v004
(`a48247ac836d069e11f9b8a56a69995e246251b1282307ab2055d56dc5fc9ff5`).
O arquivo integrado já tem a ponte aplicada e seu SHA-256 é
`e32fc132116ad9d5fbc9eb34cb17badffaa6011eaafecae611cedeee21c96736`.

1. Gerar os insumos com [oficial_v005.py](oficial_v005.py). A cena aprovada
   fica em `out/diagnostics/algol_sms04`. O mapa usa oito intervalos de dados.
   O empacotador local retorna sucesso mesmo quando ignora uma nona mescla.
2. Usar o wrapper de build com [o manifesto v005](../../.mddev/alis_v005_build.json)
   e uma pasta de candidata inédita. Executar [conferir_v005.py](conferir_v005.py)
   passando essa pasta. Comparar os dados no próprio cartucho antes do replay.
3. Executar [prova_v005.py](prova_v005.py) com a pasta de candidata, um destino
   novo de QA e `full`. Repetir o verificador com o diretório de QA como
   segundo argumento. Na luta Versus em uma rodada, o P2 deixa o P1 tonto,
   faz o gesto final e ganha. Conferir a queda e o K.O. em Palma.
4. Para o arquivo nominal de mesmo SHA usar `official full av` e então
   [midia_v005.py](midia_v005.py) sobre o diretório de QA. Medir em sessão
   separada com `official fm fps`. A captura audiovisual não mede FPS.

### V005 · trilhas e atalho

O ajuste de volume do estudo `mix-v005-estudo.patch` já faz parte das fontes.
Na árvore privada da V005 anterior, o [delta do atalho](atalho-v005.patch)
registra as duas alterações em fontes locais. Verificar com
`git apply --reverse --check` se já foram aplicadas. Gerar primeiro com
[oficial_v005.py](oficial_v005.py). Os cabeçalhos e blocos integrados ficam em
`out/diagnostics/official_v005_audio`. Conservar o arquivo da V005 anterior
para [comparação de bancos](conferir_v005.py).

O tema do título começa no byte 156 ao interromper qualquer vinheta.
Sem corte, a partitura começa no byte zero. A seleção assume o PSG ao
abrir a grade. A confirmação reserva tom 2 e ruído e preserva as outras
duas vozes. O versus e o porto enviam eventos diretos pelo mesmo pacote
das imagens. As falas usam uma segunda frase calma. Antes de ROUND,
o reprodutor para e os quatro canais são silenciados. Cada letreiro
dispara um efeito sem loop. A partida assume o áudio depois de LUTA!

Executar [prova_trilhas_v005.py](prova_trilhas_v005.py) com a pasta da
candidata e uma pasta inédita para cada sessão privada. Sem opções, usar
botão 1 no estúdio. Com `heart hayato fm fps`, testar botão 2 na dedicatória,
Hayato, FM e janelas em título, grade e arena. Usar `loops` em outra sessão
para medir as três músicas completas no monitor isolado. Para o vídeo,
`official movie` corta a montagem pelo botão 2 e percorre até Palma com
entrada por campo. [Conferir os endereços PSG](conferir_trilhas_v005.py)
com os mesmos dois diretórios e só então gerar a mídia da sessão com
[midia_v005.py](midia_v005.py). Os WAV originais são a base de medição.

[Medir as trilhas](medir_trilhas_v005.py) com as pastas de `official movie`
e `official loops` da mesma ROM. O recorte usa os índices VDP de entrada
de cada cena e o PCM anterior ao ganho de escuta do vídeo. Medir o combate
Versus separadamente com `prova_v005.py` e `official fps music-only`.
A guarda de dois controles não representa o custo da IA no Arcade.

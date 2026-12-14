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

# Produção de cutscenes e atuação no Master System

Use no [fluxo de cena](new-scene.md) para vinheta, diálogo, apresentação,
especial ou transição narrativa. Comece pela experiência desejada em 2D.
Escolha depois como o VDP e o PSG vão sustentá-la. Em revisão, preserve
a versão aprovada e isole a falha no mesmo trecho, escala, luz e áudio.

## 1. Decupar antes de produzir

Leia GDD, roteiro, spec e estado anterior e seguinte. Antes de desenhar,
abra o Concept Model Sheet aprovado e identifique edição e SHA. Separe
cores e marcas permanentes das variações de luz. Compare a pose neutra
e a de maior esforço com a ficha já na escala nativa.
Escreva uma linha por plano na tabela de exposição do projeto.

| Plano e intervalo | O que muda para o jogador | Onde olhar e como entra/sai | Ação, luz e som | Condição de corte |
| --- | --- | --- | --- | --- |
| Alerta, exemplo ilustrativo [0,24) | Dois aliados percebem perigo | Mãos baixas à esquerda, olhar oposto à direita | Guarda sobe em 4, fecha em 12 com acento curto. Olhos reagem em 16 | Guarda e reação legíveis juntas |
| Resposta [24,48) | A reação desencadeia energia | Do olhar para a fonte da luz, mantendo o eixo | Pulso em 24, reflexo no traje, resposta musical e dissipação | Silhuetas recuperadas antes da saída |

Os tempos do exemplo são escolhas de direção. Para **apresentar**, mostre
cedo o sinal distintivo e corte enquanto a frase avança. Para **suspense**,
sustente uma incerteza visível até a revelação. Para **diálogo**, associe
entrada, fala, pausa, gesto e tempo de leitura à pessoa que conduz o plano.
Para **impacto**, faça a preparação causar uma mudança que sobreviva ao pico.

Desenhe o storyboard na janela real (256 × 192 no perfil de 192 linhas).
Marque eixo dos olhares, tamanho aparente dos rostos, base comum, margens
da ação e áreas de leitura. Inclua os extremos do movimento e a oclusão
pelos nomes. Para lados opostos, confira assimetrias, mão, insígnias e
texto após espelhar. Compare a silhueta de cada pose com a ficha. Uma
guarda já fechada na entrada perde o verbo “fechar”.

Monte o animatic com a frase anterior e a saída. Veja sem som a 1× e
descreva a causa, a reação e o resultado. Ouça sem imagem e marque onde
espera a virada. Junte as duas leituras e corrija a decupagem antes de
multiplicar arte. Leve para a ROM as marcas e as camadas do plano.

## 2. Provar o plano mais exigente

Escolha um trecho com gesto, efeito e transição simultâneos. Registre
por camada a âncora, os quadros de exposição, a tinta, a prioridade e
o custo no pico. Mostre fundo, ator, efeito e composição na escala nativa.

| Sintoma no piloto | Decisão e prova |
| --- | --- |
| Pele granulada, traço apagado ou tom que pulsa | [Fixar tintas por material](../skills/sms-pixel-translate.md). Alinhar o mesmo recorte à anatomia durante o movimento e conferir a versão empacotada. |
| Retrato desliza como placa ou vento deforma a face | [Separar deslocamento e atuação](../skills/sms-sprite-animation.md#decisão-temporal). Confrontar apoio firme, segmento móvel, intervalo e chegada. |
| Dedos fluidos, gesto sem peso ou ápice curto | [Rever o corpo e a exposição](../skills/sms-sprite-animation.md#quando-as-mãos-parecem-soltas). Ocultar as mãos e localizar a preparação. Medir quanto do ápice se vê antes de o efeito cobri-lo. |
| A voz chia ou o gesto erra a ênfase | [Dirigir e conferir a fala](../skills/sms-psg-audio.md#fala-digitalizada-em-cena). Ouvir sem texto, localizar a tônica e testar a interrupção em cada tomada. |
| O impacto se confunde com o grito ou invade a música seguinte | [Separar as fontes](../skills/sms-psg-composition.md#efeito-sustentado-sobre-a-música). Marcar o primeiro e o último campo de cada efeito e ouvir até a próxima frase. |
| Câmera parece zoom ou cortina | [Planejar a janela e a residência](../skills/sms-vram-vblank-budget.md#câmera-e-publicação). Marcar dois pontos fixos do desenho e verificar a mesma distância entre eles ao longo do percurso. |
| Entrada some no carregamento | Anotar pedido, publicação, primeira leitura completa e último campo visível. Descontar obstruções do tempo de leitura. Preparar antes o trecho que chega tarde. |
| A trilha recomeça ou o efeito engole o tema | [Compor a passagem](../skills/sms-psg-composition.md#continuidade-entre-planos). Comparar o trecho comum e escutar a emenda no PCM da sessão. |

### Efeitos com causa e consequência

1. **Antes.** Faça o ambiente respirar. Troque pequenos grupos de padrões
   nos reflexos e bordas de nuvens. Varie fase e amplitude por profundidade.
   Para distorção por linha, delimite a faixa vertical e restaure o scroll
   na saída dela. Se só uma região lateral deve vibrar, use padrões locais.
2. **Acúmulo.** Faça a origem crescer por etapas de contorno e brilho.
   Reserve índices de luz por superfície receptora. Teste a CRAM com todos
   os objetos que compartilham cada índice. Faça o reflexo alcançar o ator
   e o ambiente na direção da fonte. Preserve o olhar e a silhueta.
3. **Pico.** Use BG/PNT para a massa grande, sprites para faíscas livres
   e contraste para o contato. Escalone tamanho, velocidade e nascimento
   das partículas. Simule a linha mais cheia com os atores presentes.
   Faça o acento cair no primeiro campo que mostra o contato.
4. **Depois.** Deixe dissipar luz residual, fragmentos e cauda sonora.
   Revele a consequência ou assente o título com tempo de leitura. Revise
   a sequência inteira quanto a flashes repetidos, ruído e perda de foco.

## 3. Medir o que foi declarado

Separe quadro do roteiro, chamada de áudio e campo exibido. Documente a
origem de cada relógio, atrasos de publicação e conversão entre eles.
No manifesto `sms_cutscene_timing_v1`, use `total_frames` e as listas abaixo.
Caminhos relativos à raiz informada, arquivos como `{path, sha256}`.

- `events` contém `{id, frame}` desde zero. `relations` contém
  `{from, to, gap: [min,max]}` em quadros, limites inclusivos. Use [0,0]
  para simultaneidade. Intervalos planejados exigem cotejo com a captura.
- `regions` contém `{id, reference, comparisons, box, expect}`. Registre
  os cels no mesmo espaço local, sob a mesma luz ou com máscaras.
  `equal` protege o recorte, `changes` exige que cada comparação difira
  da referência. Retângulos [x0,y0,x1,y1] excluem o fim. Relações e
  recortes podem ficar vazios quando inaplicáveis.
- Para translação exata, especifique `continuity.camera` com a composição
  opaca `source`, captura nativa `rgb24` sem cabeçalho, `viewport` [w,h],
  `first_field` desde zero, `offsets` [x,y] de origem na arte por campo,
  `max_step_px` por eixo e `boxes` na tela. Derive a curva do plano antes
  da comparação. Declare exclusões e prove sobreposições à parte.
- Para prefixo musical protegido, `continuity.psg` recebe `reference`,
  `candidate`, `channels` e `ticks`. Compara escritas decodificadas em
  [0,ticks) na primeira passagem. Use streams expandidos. Alterações
  intencionais de arranjo exigem escuta contextual. Para identidade binária
  compare também o SHA. Cada verificação de continuidade é opcional.
- Para um efeito contínuo em canal exclusivo, use
  [`continuity.psg_effect`](../../../../doc/curation/evidence/2026-12-13_cutscene_method/efeito-shinobi-local.json).
  Indique o stream expandido `candidate`, `channel` (0–3) e as marcas
  `from` e `to`. Em `window` [início,fim), reserve margem nos dois lados.
  O teste espera atenuação abaixo de 15 em [from,to) e 15 no restante
  da janela. Conta uma chamada por campo desde zero, exceto nos intervalos
  [início,fim) de `fields_without_tick`, ordenados e fora da janela.
  Declare só chamadas suprimidas. O primeiro campo de uma fala pode
  ainda executar o player. Use um stream da duração da cena, com volume
  explícito após a pausa até o início da janela e sem escritas externas
  nela. A verificação lê o último volume por tick. Confira o vínculo
  com a ROM, o framebuffer e o som gravado separadamente.

Execute na raiz da fábrica. O teste interno cria suas próprias amostras. O [exemplo do Alerta](../../../../doc/curation/evidence/2026-12-13_cutscene_method/mundos-em-choque-marcas.json)
usa cels locais de composição. O [exemplo de câmera e PSG](../../../../doc/curation/evidence/2026-12-13_cutscene_method/continuidade-jj-local.json)
requer os arquivos locais identificados no manifesto.

```sh
tools/sms_wrapper/run_host.sh rtk proxy python tools/sms_wrapper/audit_cutscene_timing.py --self-check
tools/sms_wrapper/run_host.sh rtk proxy python tools/sms_wrapper/audit_cutscene_timing.py \
  --manifest doc/curation/evidence/2026-12-13_cutscene_method/mundos-em-choque-marcas.json \
  --project-root .
```

## 4. Rever a ROM e só então ampliar

- Na [sessão privada](emulator-isolated-session.md), grave o intervalo
  completo do framebuffer com entrada e saída. Capture o PCM isolado,
  alinhe por deixas observáveis no início e fim e confira a deriva.
  Preserve originais, SHA da ROM e identificação da sessão. Use ampliação
  inteira sem filtro e câmera lenta só para diagnóstico. Reveja a 1×.
- Aplique a [revisão cel](art-review.md#curadoria-de-cutscene-em-cel-shading)
  quando couber e o [checkpoint de produto](product-quality-checkpoint.md).
  Registre pior VBlank, SAT, folga de memória, bancos e janelas NTSC
  funcionais (alvo 60, piso 58 em cada janela). Separe resultado técnico,
  compreensão visual, escuta e aprovação humana.
- Fixe a montagem de referência. Exercite cada variante de modo determinístico
  antes do sorteio. Confira o retorno à frase e ao fluxo comuns. Na
  [troca de estado](../skills/sms-state-transitions.md), teste conclusão,
  pulo durante carga, botão mantido, primeira ação intencional e reentrada.
  Confira restauração de ISR, scroll, paletas e som. Recapture a ROM integrada.
- Registre no projeto o plano, desvio observado, causa verificada, mudança,
  trecho comparável, limite da prova e decisão. Quando reproduzível, conserve
  o caso negativo. [Histórico da aplicação](../../../../doc/curation/2026-12-13_cutscenes_e_atuacao_sms.json).

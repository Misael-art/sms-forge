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

## Camadas e atuação

O [torso fixo](../../data/source_art/scenes/ritual_piloto/torso.png) sucede à
prancha de estudo A2. As pranchas de [selos](../../data/source_art/scenes/ritual_piloto/selos.png)
e [ruptura](../../data/source_art/scenes/ritual_piloto/ruptura.png) fornecem
oito desenhos de aproximação e quatro de abertura. A [prancha B](../../data/source_art/scenes/ritual_piloto/B.png)
fornece a máscara, as ondas e a faísca. O vínculo com a ficha, as instruções
de autoria e os hashes das camadas estão em [autoria.json](autoria.json).

O torso de 176 × 176 ocupa (40,16). A paleta de fundo usa 1–4 para capuz
e máscara, 5–6 para a gola, 9–11 para pele e 14 para a faixa. A luz varia
nas sombras e nas chamas laterais (7, 8, 12, 15). P1 reserva 0 para
transparência e 13 para o contorno preto das mãos. A cobertura de cada
tinta é reduzida antes da indexação. Verde da chave fica fora da pele.

| Campos NTSC, fim exclusivo | Marcas |
| --- | --- |
| 0–56 | As mãos sobem, freiam e se aproximam em arcos, tocando as pontas antes do contato das palmas. |
| 56–114 | Palmas, cruzamento, flexão, trava e extensão dos indicadores nos campos 56, 67, 77, 86, 96 e 105. |
| 114–214 | Indicadores juntos, mãos oscilam quatro pixels com o fôlego. Fala em 124. |
| 214–246 | Destravar, soltar, abrir e projetar as palmas em 214, 222, 230 e 238. |
| 246–310 | Olhos e rosto do espírito, mandíbula aberta em 278. |
| 310–408 | Ondas de fogo em 310 e 342. Dissipação em 374 e preto em 402. |

A postura independe das coordenadas de tela. A SAT tem seis fileiras de
oito peças de 8 × 16 para as mãos e seis faíscas acima delas. Os pares de
padrões 0–1 e 2–3 guardam a faísca e o vazio. Os dois blocos de 92 padrões
alternam entre exibição e carga. O torso começa em 188. A máscara aproveita
o primeiro bloco quando o último gesto ocupa o segundo. As PNTs alternam
entre 3800h e 3000h. O retorno à luta exigirá restaurar mapa, SAT, modo de
sprite, paletas, áudio, scroll e interrupções. Esta candidata é isolada.

## Reprodução

Gerar nesta ordem pelo ambiente do wrapper. O modelo local fica em
`.runtime/ritual-tts` com os dois arquivos `faber.onnx` e `faber.onnx.json`
de [Piper pt_BR-faber-medium](https://huggingface.co/rhasspy/piper-voices/tree/main/pt/pt_BR/faber/medium).
A receita confere os hashes desse modelo e da tomada “Sol negro, desperta!”.

```sh
project=SMS_projects/master_of_fighters
src=$project/tools/ritual_piloto
art=$project/data/source_art/scenes/ritual_piloto
out=$project/out/diagnostics/ritual_piloto_r6
export PYTHONPATH="$PWD/.runtime/ritual-tts/lib:$PWD/tools/sms_wrapper"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/locucao.py" .runtime/ritual-tts
tools/sms_wrapper/run_host.sh rtk proxy python "$src/pack_ritual.py" --art-a "$art/A2.png" --art-b "$art/B.png" --out "$out"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/conferir_visual.py" "$out"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/trilha.py"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/manifest.py"
```

Com margem medida, executar `build_inner.py` com esse manifesto num
destino novo, depois `qa.py REV SESSAO` e `apresentar.py PASTA_QA`.
Cotejar os 408 campos com `conferir_visual.py OUT --rgb24 ARQUIVO`.
Verificar as mãos na aproximação e na ruptura a 1×. Escutar a tomada
gravada no emulador, inclusive a pausa e o ataque após a última sílaba.

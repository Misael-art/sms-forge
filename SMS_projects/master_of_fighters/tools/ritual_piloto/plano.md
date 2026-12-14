# A Boca do Sol · ensaio de atuação

Estudo isolado de Shinobi. O [conceito anexado e escolhido pelo
proprietário](../../data/source_art/sprite_studies/joe_musashi_shadow_dancer_sms/joe_musashi_shadow_dancer_model_user_approved.png)
orienta proporção esguia, capuz, máscara branca, detalhes amarelos na
testa, gola em V e braçadeiras vermelhas. A [ficha de origem](../../data/source_art/sprite_studies/joe_musashi_shadow_dancer_sms/asset_lineage_record_concept_v1.json)
identifica o anexo. As mãos ficam livres. O espírito e a invocação são
hipóteses narrativas deste ensaio. A abertura oficial fica preservada.

## Roteiro e storyboard

Um ninja encara a plateia de frente. As duas mãos vazias entram no eixo
do olhar. Ele sela o espaço entre elas, cruza os dedos e concentra o olhar.
«Sol negro!» Pausa. Ergue os indicadores. «Desperta!» A luz sobe pelo tecido.
Quando ele rompe o selo, aparece uma máscara de cerâmica. Os olhos dela
respondem ao brilho do ninja. A mandíbula cai e um estrondo se transforma em rajadas.
Quando o fogo apaga o rosto, a música continua sozinha.

| Exposição | Marca de leitura em 256 × 192 | Ação e som | Condição de corte |
| --- | --- | --- | --- |
| A1–A2 | Rosto centrado em x128. Palmas nas metades opostas do quadro. | Abrir a luz dos olhos e estreitar a distância entre as mãos. | Ambas continuam legíveis antes do contato. |
| A3–A4 | Junta das mãos em x128, abaixo da faixa dos olhos. | Acento no contato, rotação para o entrelace. | O polegar e o recorte dos dedos mudam juntos. |
| Close | Olhos em faixa sobre o entrelace em sombra. | Chamada grave e suspensão da melodia. | Voltar ao mesmo entrelace antes do grito. |
| A5 | Indicadores apontam de baixo para o olhar. | Voz digitalizada e calor crescente. | Romper na sílaba tônica. |
| A6 | Mãos saem do eixo em direções opostas. | Romper o selo com o rosto iluminado. | Abrir espaço à revelação. |
| B1–B2 | Testa, olhos e dentes maiores que a face humana, mesmo eixo. | Luz vem da fenda da boca. Ataque na abertura da mandíbula. | Mandíbula aberta antes da onda. |
| B3–B4 | Faixa cheia, dos pés do quadro ao alto. | A frente quente troca o desenho do centro, ilumina e apaga. | Restam brasas, depois escuro para o retorno. |

## Camadas e atuação

A [prancha A2](../../data/source_art/scenes/ritual_piloto/A2.png) fornece
os seis desenhos da candidata 03. Cada um inclui ombros, braços, punhos e
mãos. A 06 animava só as mãos sobre o tronco fixo e perdeu a ligação dos
gestos com o corpo. Para esta atuação o teste de continuidade começa nos
ombros e segue a força até a ponta dos dedos. O rosto permanece no mesmo
eixo. A [prancha B](../../data/source_art/scenes/ritual_piloto/B.png)
fornece a máscara, as ondas e a faísca. Os hashes em [autoria.json](autoria.json)
identificam as fontes. Os registros em `layers` preservam o histórico da 06.

| Campos NTSC, fim exclusivo | Atuação e som |
| --- | --- |
| 0–66 | Abertura, aproximação em 24 e contato em 44. |
| 66–88 | Entrelace. Sustentar as mãos enquanto o fogo sobe. |
| 88–150 | Faixa de 256 × 80 do próprio olhar, com reflexos dourados. “Sol negro!” em 94. |
| 150–184 | Volta ao entrelace. Os indicadores sobem em 162. A música recua. |
| 184–236 | “Desperta!” com ataque na sílaba tônica. Abertura das palmas e luz em 202. |
| 236–302 | A música volta. Olhos em 254, cerâmica iluminada, tensão antes do ataque. |
| 302–326 | Impacto na primeira abertura. A mandíbula desce em 302, 308 e 314. |
| 326–374 | Seis exposições do fogo entre as presas. O vento responde em rajadas. |
| 374–446 | Nove posições da chama sobre o rosto. O timbre escurece e perde força. |
| 446–544 | Máscara ausente e canal de ruído mudo. A música segue até a cadência. Segunda onda em 478, dissipação em 510 e preto em 538. |

A figura ocupa 176 × 176 em (40,16). P0 separa capuz e máscara (1–4),
gola e punhos (5–6), pele (9–11), faixa (14) e chamas (7, 8, 12, 15).
Durante o close, P1 escurece a pose acima e abaixo da faixa. A SAT carrega
até seis brasas de 8 × 8. As duas PNTs mantêm a pose de entrelace durante o
close e permitem publicar a ruptura dentro da fala com uma escrita de R2.
No grito, manter a arcada superior no lugar. A peça inferior ocupa
posições inteiras no mapa. O interior da boca recorta a chama sem cobrir
as presas. A chama frontal sobe sobre a cerâmica enquanto suas sombras
escurecem. O mesmo campo de corte encerra imagem e som da máscara.

O retorno à luta exigirá restaurar mapa, SAT, modo de sprite, paletas,
áudio, scroll e interrupções. Esta candidata é isolada.

A fala ocupa dois bancos de 16 KiB. Cada leitura tem desenho de altura,
intensidade e duração próprios. Depois da chamada há 38 campos sem voz.
O processamento de entonação usa praat-parselmouth 0.4.7 sobre as tomadas
geradas com ONNX Runtime 1.32.0. Usar o ambiente local de áudio abaixo.

## Reprodução

Gerar nesta ordem pelo ambiente do wrapper. O modelo local fica em
`.runtime/ritual-tts` com os dois arquivos `faber.onnx` e `faber.onnx.json`
de [Piper pt_BR-faber-medium](https://huggingface.co/rhasspy/piper-voices/tree/main/pt/pt_BR/faber/medium).
A receita confere os hashes desse modelo e registra os das duas tomadas.

```sh
project=SMS_projects/master_of_fighters
src=$project/tools/ritual_piloto
art=$project/data/source_art/scenes/ritual_piloto
out=$project/out/diagnostics/ritual_piloto_r9
export PYTHONPATH="$PWD/.runtime/ritual-tts/lib:$PWD/tools/sms_wrapper"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/locucao.py" .runtime/ritual-tts
tools/sms_wrapper/run_host.sh rtk proxy python "$src/pack_ritual.py" --art-a "$art/A2.png" --art-b "$art/B.png" --out "$out"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/conferir_visual.py" "$out"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/trilha.py"
tools/sms_wrapper/run_host.sh rtk proxy python "$src/manifest.py"
```

Com margem medida, executar `build_inner.py` com esse manifesto num
destino novo, depois `qa.py REV SESSAO` e `apresentar.py PASTA_QA`.
Cotejar os 544 campos com `conferir_visual.py OUT --rgb24 ARQUIVO`.
Verificar as mãos na aproximação e na ruptura a 1×. Escutar a tomada
gravada no emulador, inclusive a pausa e o ataque após a última sílaba.
Executar `verificar_mascara.py ROM OUT PASTA_QA` com o mesmo ambiente.
Esse teste lê a atenuação no banco da ROM. O vídeo e a escuta confirmam
a correspondência com o que o emulador apresentou.

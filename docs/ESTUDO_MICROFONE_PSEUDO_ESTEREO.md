# Estudo Técnico: Pseudo-Estéreo e Efeitos Dual-Channel para Microfones Mono

> **Objetivo deste documento:** Registrar a investigação feita sobre a possibilidade de forçar uma sensação **estéreo em tempo real** (gravação e saída virtual) mesmo quando o microfone físico possui apenas **1 canal (mono)**, como em headsets gamers, além de migrar os efeitos naturalmente estéreos do motor de áudio para processamento em **2 canais (*dual channel*)**.

---

## 1. Resumo da Viabilidade

* **É viável?** **Sim.** Boa parte da infraestrutura de 2 canais já existe no projeto.
* **Limite físico:** Um headset gamer possui apenas **1 cápsula de microfone**. Não é possível capturar informação acústica estéreo real do ambiente a partir de um único transdutor, nem alterar por software Python o descritor do driver físico do headset no Windows para que ele apareça como "2 canais" no Painel de Som.
* **O que dá para fazer na Mini Mesa de Som:**
  1. **Gravação e cabo virtual em 2 canais:** A Mini Mesa já entrega e grava blocos estéreo `(frames, 2)`.
  2. **Efeitos em *dual channel*:** Mover efeitos que hoje rodam em 1 canal (`Reverb`, `Ambience`, `Chorus`, `Phaser`, `Delay` e a mistura do soundboard) para processar em 2 canais, aproveitando a imagem estéreo que o `pedalboard` já produz.
  3. **Pseudo-Estéreo opcional na voz:** Adicionar um processamento leve de largura/decorrelação estéreo para que uma voz mono tenha percepção de espaço/estéreo em tempo real mesmo sem o áudio 3D HRTF ligado.

---

## 2. Mapeamento do Estado Atual no Código

Levantamento dos pontos relevantes na versão atual (`1.4.0`):

* **Captura do microfone (`mini_mesa/audio_engine.py`):**
  * Em `PedalboardBackend.create_stream` (linhas ~1242–1243), o stream de entrada abre com `input_channels = min(2, int(input_info["max_input_channels"]))` (1 canal para headsets mono).
  * Em `_process_audio` (linha ~1450), mesmo microfones com 2 canais são imediatamente reduzidos para mono:
    ```python
    mono_input = self._np.mean(indata, axis=1, dtype=self._np.float32)
    ```
* **Cadeia de efeitos presa em 1 canal (`mini_mesa/audio_engine.py`):**
  * A limpeza e transformação inicial rodam em mono (`RNNoiseReducer`, `_StreamingPitchShifter`, `_RealtimeTransform.process_mono`).
  * O áudio do soundboard (`soundboard_audio`), que pode ser estéreo, é reduzido para mono antes de entrar nos efeitos (linhas ~1510–1516):
    ```python
    soundboard_mono = self._np.mean(soundboard_audio, axis=1, dtype=self._np.float32)
    combined_input = mono_input + (soundboard_mono * soundboard_duck)
    ```
  * A cadeia `_EffectChain` (`self._effects.process(...)`, linhas ~1517–1523) recebe `combined_input[self._np.newaxis, :]` — ou seja, **shape `(1, frames)`** — e descarta qualquer segundo canal ao extrair `reverberated[0]`.
  * Com isso, efeitos do `pedalboard` que possuem saída estéreo nativa estão hoje trabalhando em mono:
    * `self._reverb` com `width=1.0` (linha ~1228)
    * Reverbs de `ambience` (`small_room`, `auditorium`, `cathedral`, `cave`, `bathroom`) com `width=1.0` (linhas ~1920–1928)
    * `Chorus` e `Phaser` nos presets criativos e modulações (linhas ~1786, ~1813, ~1820, ~1828, ~1879, ~1889, ~1899)
    * `Delay` (linhas ~1814, ~1821, ~1931, ~1998)
* **Conversão para estéreo e pós-processamento (`mini_mesa/audio_engine.py`):**
  * Linhas ~1524–1530: se `self._spatializer` (`HRTFSpatializer` em `mini_mesa/spatial_audio.py`) estiver disponível/ativo, gera `(frames, 2)` binaural; caso contrário, duplica via `np.column_stack((mono, mono))` (*dual mono*).
  * Em seguida, `_RealtimeTransform.process_stereo(stereo)` (linhas ~874–923) já implementa processamento estéreo real para `stereo_widener`, `haas`, `leslie` e `ping_pong`.
  * O `self._limiter` e o soft-clipping final (linhas ~1531–1550) já processam em 2 canais (`stereo.T`).
* **Gravação e Cabo Virtual (`mini_mesa/recorder.py` e `mini_mesa/audio_engine.py`):**
  * `AudioRecorder` (`mini_mesa/recorder.py`, linha ~135) já inicia com `channels: int = 2` e recebe blocos `(frames, 2)` em `_MultiOutputSoundDeviceStream._on_input` (linhas ~2761–2774 e ~3362–3380).
  * `_refresh_devices` (linhas ~1163–1175) já prioriza candidatos de saída com `max_output_channels >= 2` ao abrir o cabo virtual.

---

## 3. Arquitetura Recomendada para Implementação

### 3.1. Divisão da cadeia: Etapa Mono (limpeza) → Etapa Dual-Channel (espaço e estéreo)

Para não dobrar o custo de CPU em efeitos que não se beneficiam de 2 canais — mantendo margem dentro do prazo do callback em tempo real (512 frames ≈ 10,6 ms a 48 kHz, conforme `_stream_block_sizes` em `audio_engine.py`) — a separação recomendada é:

1. **Etapa Mono (mantida em 1 canal):**
   * Ganho do microfone (`_microphone_volume`)
   * `RNNoiseReducer` (redução neural de ruído)
   * `_StreamingPitchShifter` (modificador de voz / pitch)
   * `_RealtimeTransform.process_mono` (efeitos temporais/rádio mono)
   * Dinâmica e timbre de voz: `NoiseGate`, `Expander`, `De-esser`, `Filtro de plosivas`, `Compressor`, `Equalizador` e presets de filtro/distorção da voz.

2. **Transição para 2 Canais (`(frames, 2)` / `(2, frames)`):**
   * **Caso A — Áudio Espacial 3D (`HRTFSpatializer`) ligado:**
     * O `HRTFSpatializer.process(mono)` já converte o sinal mono em 2 canais binaurais posicionados em X/Y/Z.
     * Nesse modo, **não aplicar pseudo-estéreo por cima** do sinal seco, para não destruir as pistas binaurais de tempo/fase do HRTF.
   * **Caso B — Áudio Espacial 3D desligado:**
     * Abre o sinal mono para 2 canais e, se a opção de **Pseudo-Estéreo** estiver ligada, aplica o algoritmo de largura estéreo na voz.

3. **Etapa Dual-Channel (processamento em 2 canais):**
   * Executar em `(2, frames)` os efeitos de ambiência e modulação estéreo: `Chorus`, `Phaser`, `Delay`, `ambience` e `self._reverb` (`width=1.0`).
   * *Nota de design sobre o Soundboard:* hoje o `README.md` descreve que os sons do soundboard entram antes do reverb/áudio 3D ou compartilham a cadeia. Ao migrar para 2 canais, decidir conscientemente se `soundboard_audio` (que já nasce estéreo para arquivos estéreo) será:
     * misturado já em **2 canais** antes do `Reverb` estéreo (preservando o estéreo dos efeitos do painel sem achatar para mono com `np.mean`), **ou**
     * misturado em **2 canais** depois da voz processada e antes do `Limiter` (mantendo a imagem estéreo pura de cada som do painel).

---

### 3.2. Opções de DSP para o Pseudo-Estéreo na Voz

Como referência, `audio_engine.py` já possui dois exemplos de base em `_RealtimeTransform.process_stereo` (linhas ~875–896):
* `haas` (atraso de ~18 ms aplicado ao canal direito com blend ajustável)
* `stereo_widener` (mesmo princípio com mix de até 45%)

Para um recurso dedicado de **Pseudo-Estéreo para Voz** (gravável em tempo real sem soar artificial como um efeito especial):

1. **Micro-Haas sutil + Filtro Complementar / All-Pass (Recomendado):**
   * Um atraso curto no canal R (ex.: **6 ms a 12 ms**) com mistura controlada (ou filtragem complementar suave / *all-pass* em fase diferente entre L e R) cria sensação imediata de abertura estéreo sem virar "eco" audível.
   * Alternativa clássica para voz limpa: **Velvet / Comb / EQ complementar (Lauridsen)** ou **Mid-Side com decorrelação por *all-pass*** — mantém a voz centralizada ("ancorada") ao mesmo tempo em que abre os médios/agudos para os lados, reduzindo risco de som oco em mono.
2. **Controle simples e opcional:**
   * Expor um toggle (ex.: *"Forçar estéreo na voz (pseudo-estéreo)"*) e, se fizer sentido na UI acessível, um nível de largura/intensidade (ex.: 0% a 100%).
   * **Desligado ou sutil por padrão**, pois cada usuário e microfone reage de um jeito.

---

## 4. Cuidados Técnicos e Limitações Externas

1. **Risco de *Comb Filtering* ao somar para Mono:**
   * Todo pseudo-estéreo baseado em atraso (Haas) sofre cancelamento de certas frequências quando os canais L e R são somados de volta para mono (`0.5 * (L + R)`), por exemplo em alto-falante de celular ou chamada telefônica.
   * **Mitigação:** Manter atrasos curtos com mix moderado ou usar decorrelação por filtro *all-pass* / EQ complementar, e validar o som em soma mono durante os testes.
2. **Orçamento de tempo real do callback:**
   * Rodar `Reverb`/`Chorus` em 2 canais consome mais CPU do que em 1 canal. Após implementar, testar com a mesa ativa observando `blocos_acima_do_prazo` e `maior_bloco_ms` no relatório de diagnóstico (`_MultiOutputSoundDeviceStream.statistics()`).
3. **Configuração do Windows e apps externos (via VB-CABLE):**
   * A gravação interna da Mini Mesa (`F8`) já salva em 2 canais diretamente.
   * Quando o áudio sair pelo cabo virtual para outro programa (Audacity, Reaper, OBS, TeamTalk):
     * Conferir nas propriedades de som do Windows (`mmsys.cpl` → *Gravação* → `CABLE Output` → *Avançado*) se o formato está em **2 canais** (e não em 1 canal).
     * Aplicativos como Discord (voz padrão) e WhatsApp costumam forçar captura/envio em mono no próprio cliente — isso é limitação do aplicativo receptor, não da Mini Mesa.

---

## 5. Checklist Sugerido para Implementação Futura

- [ ] Definir campos de configuração em `mini_mesa/settings.py` e persistência em `mini_mesa/preferences.py` (com fallback seguro para JSON antigo).
- [ ] Adicionar controles acessíveis (com nomes/descrições para NVDA) em `mini_mesa/ui.py` e atualizar `PedalboardBackend`.
- [ ] Refatorar `_EffectChain` / `_process_audio` em `mini_mesa/audio_engine.py` para manter pré-processamento em mono e rodar `Chorus`/`Phaser`/`Delay`/`Ambience`/`Reverb` em `(2, frames)`.
- [ ] Preservar o estéreo de `soundboard_audio` na mistura (evitar `np.mean(..., axis=1)` quando a cadeia já estiver em 2 canais).
- [ ] Implementar o modo de pseudo-estéreo para voz (respeitando bypass quando `HRTFSpatializer` estiver ativo, ou definindo claramente a precedência).
- [ ] Adicionar testes unitários em `tests/` cobrindo:
  - Entrada mono `(frames, 1)` gerando canais L e R distintos quando pseudo-estéreo ou reverb/chorus dual-channel estiverem ativos.
  - Entrada mono sem efeitos nem pseudo-estéreo mantendo L == R (*dual mono*) sem regressão.
  - Compatibilidade com `AudioRecorder` (`tests/test_recorder.py`) e `HRTFSpatializer` (`tests/test_spatial_audio.py`).
  - Checagem de soma mono (sem silenciamento/inversão total de fase) e ausência de cliques/estalos em blocos contínuos.

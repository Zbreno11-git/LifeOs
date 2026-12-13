// A voz do estúdio (Sessão H1 do LifeOs, D70): segure o botão, fale, solte.
//
// XIAO ESP32-S3 (a comum, sem a Sense) + o microfone INMP441 (I2S), como o viking-hardware-teste:
//   INMP441: VDD->3V3, GND->GND, L/R->GND, SCK->D8 (GPIO7), WS->D9 (GPIO8), SD->D10 (GPIO9)
//   Botão:   um push-button entre D1 (GPIO2) e GND (pull-up interno; apertado = LOW).
//            O D1 não é strapping pin (no S3 eles são GPIO0, 3, 45 e 46: datasheet e wiki da XIAO).
//   LED:     o da placa (GPIO21, ativo em LOW) e, se ligado, o externo do teste em D6 (GPIO43).
//
// O aparelho não guarda chave de nada: fala só com a ponte de casa (`viking casa`, no laptop), por
// HTTPS com o certificado dela fixado (não aceita outro) e o token do aparelho. Os segredos ficam em
// src/segredos.h (fora do git); sem ele, o firmware roda só o diagnóstico (botão, LED, microfone).
//
// O botão:
//   segurar (>= 400 ms) = gravar enquanto estiver apertado (até 30 s) e mandar a fala à ponte;
//   dois toques curtos  = aprovar o que o Viking pediu (um envio de e-mail, uma limpeza).
// A palavra (V3, D89): "Hey Viking" acorda a placa, que já grava (com ~0,3 s de antes do disparo) até
// o silêncio depois da fala, até ninguém falar ou até 15 s, e manda pelo mesmo /falar (?origem=palavra).
// A ponte toca um bipe de "ouvi" (o POST /acordou sai numa tarefa à parte, sem parar a gravação) e
// confere o interruptor do HA; sem o "ouvindo" dela, nada vai. A palavra nunca aprova: os dois toques
// são só do botão.
// O registro das quase-ativações (H2r, D93): cada vez que a média do modelo passa do `T_registro`
// (0,5), um clipe de 3 s (2 s antes, 1 s depois) vai à ponte (`POST /quase`), ativando ou não, por uma
// tarefa à parte que nunca manda nada com uma palavra ou o botão em curso; e, a cada 60 s, o tempo
// ouvido desde o boot (`POST /ouvindo`). A ponte guarda só com o "Viking voz" ligado.
// O LED: aceso = gravando; piscando bem rápido com o botão apertado = a gravação está acabando (ou
// acabou: o resto não entra); piscando rápido = esperando a resposta; piscando devagar = esperando
// os dois toques; 1 piscada = ok; 2 longas = a voz está desligada no HA; 3 rápidas = erro.

#include <Arduino.h>
#include <algorithm>
#include <ESP_I2S.h>
#include <HTTPClient.h>
#include <NetworkClientSecure.h>
#include <Preferences.h>
#include <WiFi.h>
#include <esp_task_wdt.h>
#include <time.h>

#include "escuta.h"

#if __has_include("segredos.h")
#include "segredos.h"
#define TEM_SEGREDOS 1
#endif
#ifndef TEM_SEGREDOS
#define TEM_SEGREDOS 0
#endif

constexpr int PIN_BCLK = 7;      // D8
constexpr int PIN_WS = 8;        // D9
constexpr int PIN_DIN = 9;       // D10
constexpr int PIN_BOTAO = 2;     // D1
constexpr int PIN_LED_EXT = 43;  // D6
constexpr uint32_t TAXA = 16000;
constexpr int BLOCO = 512;  // amostras por leitura (~32 ms)
// O teto de uma fala. Era 15 s: no E2E de 2026-11-22 o dono ditou um endereço de e-mail segurando
// 22,5 s, a placa gravou 15 e cortou a soletração sem aviso (o e-mail foi a outro endereço). 30 s
// dão um WAV de 960.044 bytes, abaixo do teto de 1 MiB da ponte e do motor (`MAX_WAV`).
constexpr uint32_t MAX_GRAVACAO_S = 30;
constexpr uint32_t AVISO_S = 3;  // o LED avisa quando faltam estes segundos
constexpr uint32_t MAX_AMOSTRAS = TAXA * MAX_GRAVACAO_S;
constexpr uint32_t SEGURAR_MS = 400;       // menos que isto é um toque
constexpr uint32_t ENTRE_TOQUES_MS = 600;  // o segundo toque tem de vir antes disto
constexpr uint32_t DEBOUNCE_MS = 30;
// O ganho de 24 bits -> 16 bits, **congelado em 2 pelo dono em 2026-11-22** (a abertura da H2).
// A conta é `(int)(y/256) * GANHO`: trunca antes de multiplicar, então o ganho só desloca o volume
// (a mesma informação, o passo de quantização = GANHO). Com 8 a fala a ~50 cm saturava (921
// amostras); com 4, uma fala alta de perto ainda saturou 189 no E2E; com 2 há 6 dB a mais de folga.
// **Não mudar sem avisar o agente que treina a wake word** (o domínio do treino é este áudio: mudar
// o ganho depois da coleta é retreino). O filtro de silêncio do motor é relativo e não depende dele.
constexpr int GANHO = 2;
// O `HTTPClient::setTimeout` é `uint16_t` em ms (330000 virava 2320: o aviso -Woverflow da
// compilação de 2026-11-21). Por isso a ponte aceita na hora (202, "pensando") e o aparelho
// pergunta `GET /estado` a cada segundo até o resultado, com um teto total.
constexpr uint16_t PRAZO_HTTP_MS = 15000;
constexpr uint32_t ESPERA_TOTAL_MS = 330000;  // o turno do motor (até 220 s) e a fala inteira
constexpr uint32_t PERGUNTAR_A_CADA_MS = 1000;
constexpr uint32_t WDT_S = 360;

// A fala aberta pela palavra (V3, D89). O teto com música (o silêncio não chega) é do dono: 15 s.
constexpr uint32_t MAX_PALAVRA_S = 15;
constexpr uint32_t MAX_PALAVRA_AMOSTRAS = TAXA * MAX_PALAVRA_S;
constexpr uint32_t BLOCO_MS = BLOCO * 1000 / TAXA;  // 32
constexpr int PRE_BLOCOS = 10;   // ~0,32 s antes do disparo: o começo do pedido logo depois da palavra
// O registro (H2r, D93): o anel de 3 s guarda o que a escuta ouviu (o `/falar` segue com só os
// `PRE_BLOCOS` do fim dele); um cruzamento do `T_registro` vira um clipe do anel inteiro, ~2 s antes
// e ~1 s depois.
constexpr int ANEL_BLOCOS = 94;    // 3,008 s: o clipe inteiro
constexpr int DEPOIS_BLOCOS = 31;  // ~1 s depois do cruzamento (ou do disparo)
constexpr int ANTES_BLOCOS = ANEL_BLOCOS - DEPOIS_BLOCOS;  // 63: ~2 s antes
constexpr int FILA_CLIPES = 8;                  // na PSRAM; cheia, o clipe novo vira `perdidos`
constexpr uint32_t OUVINDO_A_CADA_MS = 60000;   // o `/ouvindo`: num reinício perde-se até 1 min
constexpr uint32_t REGISTRO_ESPERA_MS = 10000;  // depois de uma entrega que não chegou
constexpr int REGISTRO_TENTATIVAS = 3;          // a ponte respondeu erro: o clipe sai da fila
constexpr int PISO_BLOCOS = 48;  // ~1,5 s de RMS: o ruído de antes da palavra (o p20 deles)
// O fim da fala: os padrões medidos nas gravações das coletas de 2026-11-23 (`scripts/medir_silencio.py`):
// no estúdio quieto o RMS de um bloco tem mediana 120 e p20 78; com música, mediana 420 e p90 816; a
// fala chega a 1150-5500 no pico; as lacunas entre sons do estúdio têm p90 ~0,8 s. O dono ajusta pelo
// ouvido com `VKC1 FIM <silencio_ms> <ninguem_ms> <fala_ms> <fator_x10>` (gravado no NVS).
constexpr uint16_t FIM_SILENCIO_MS = 800;  // o silêncio depois da fala que encerra
constexpr uint16_t FIM_NINGUEM_MS = 5000;  // ninguém falou depois da palavra: nada vai
constexpr uint16_t FIM_FALA_MS = 300;      // o mínimo de som para contar como fala (o bipe tem 150)
constexpr uint16_t FIM_FATOR_X10 = 30;     // o limiar é 3x o ruído de antes da palavra...
constexpr uint16_t FIM_PISO_MIN = 150;     // ...e nunca abaixo disto (o estúdio quieto)
constexpr uint32_t DEPOIS_DA_RESPOSTA_MS = 1000;  // + o aquecimento de 1 s da escuta: 2 s surdos
constexpr uint32_t PRAZO_DO_AVISO_MS = 5000;      // a resposta do /acordou depois do fim da gravação

I2SClass i2s;
int32_t bloco[BLOCO];
int16_t *gravacao = nullptr;  // na PSRAM

#if TEM_ESCUTA
// Acordou: o LED aceso 1 s quando a escuta ouve a palavra (H2m2; o dono escolheu em 2026-11-27).
enum class Led : uint8_t { Ocioso, Gravando, Esperando, Aguardando, Ok, Desligado, Erro, Acordou };
#else
enum class Led : uint8_t { Ocioso, Gravando, Esperando, Aguardando, Ok, Desligado, Erro };
#endif
volatile Led led = Led::Ocioso;
volatile uint32_t aguardandoAte = 0;
volatile uint32_t gravandoDesde = 0;  // o aperto em curso (0 = nenhum): o LED acende passado o toque
volatile bool avisoDeLimite = false;  // a gravação está no fim (ou passou dele) e o botão segue apertado

void ledFisico(bool aceso) {
  digitalWrite(LED_BUILTIN, aceso ? LOW : HIGH);
  digitalWrite(PIN_LED_EXT, aceso ? HIGH : LOW);
}

// Depois de uma animação, o LED volta ao ocioso só se o laço não pôs outro estado no meio dela (um
// "esperando" novo não é apagado por um "ok" velho). A troca é atômica: as duas tarefas a disputam.
void voltarAoOcioso(Led animado) {
  static portMUX_TYPE trava = portMUX_INITIALIZER_UNLOCKED;
  portENTER_CRITICAL(&trava);
  if (led == animado) led = Led::Ocioso;
  portEXIT_CRITICAL(&trava);
}

// O LED numa tarefa própria: o laço principal fica bloqueado no HTTPS por até minutos.
void tarefaDoLed(void *) {
  for (;;) {
    switch (led) {
      case Led::Ocioso:
        if (avisoDeLimite) {  // está acabando (ou acabou): pisca bem rápido até soltar
          ledFisico(true);
          delay(60);
          ledFisico(false);
          delay(60);
          break;
        }
        // Um aperto em curso que passou do toque já é fala: o LED acende enquanto grava.
        ledFisico(gravandoDesde && millis() - gravandoDesde >= SEGURAR_MS);
        delay(20);
        break;
      case Led::Gravando:
        ledFisico(true);
        delay(50);
        break;
      case Led::Esperando:
        ledFisico(true);
        delay(120);
        ledFisico(false);
        delay(120);
        break;
      case Led::Aguardando:
        if (millis() > aguardandoAte) {
          led = Led::Ocioso;
          break;
        }
        ledFisico(true);
        delay(500);
        ledFisico(false);
        delay(500);
        break;
      case Led::Ok:
        ledFisico(true);
        delay(150);
        ledFisico(false);
        voltarAoOcioso(Led::Ok);
        break;
      case Led::Desligado:
        for (int i = 0; i < 2; i++) {
          ledFisico(true);
          delay(600);
          ledFisico(false);
          delay(300);
        }
        voltarAoOcioso(Led::Desligado);
        break;
      case Led::Erro:
        for (int i = 0; i < 3; i++) {
          ledFisico(true);
          delay(100);
          ledFisico(false);
          delay(100);
        }
        voltarAoOcioso(Led::Erro);
        break;
#if TEM_ESCUTA
      case Led::Acordou:
        ledFisico(true);
        delay(1000);
        ledFisico(false);
        voltarAoOcioso(Led::Acordou);
        break;
#endif
    }
  }
}

bool apertado() { return digitalRead(PIN_BOTAO) == LOW; }

// Espera o botão ficar em `alvo` por DEBOUNCE_MS seguidos; false se passar `prazoMs`.
bool esperarBotao(bool alvo, uint32_t prazoMs) {
  uint32_t inicio = millis(), estavelDesde = 0;
  while (millis() - inicio < prazoMs) {
    if (apertado() == alvo) {
      if (!estavelDesde) estavelDesde = millis();
      if (millis() - estavelDesde >= DEBOUNCE_MS) return true;
    } else {
      estavelDesde = 0;
    }
    delay(2);
  }
  return false;
}

// --- o microfone -------------------------------------------------------------------------------

// Grava desde o aperto enquanto o botão estiver apertado (ou até MAX_GRAVACAO_S). O começo da fala
// não se perde: a gravação nasce no aperto, e só depois se decide se foi fala ou toque (a revisão
// da H1 mediu que esperar os 400 ms antes cortava "Qual" de "Qual é a minha agenda"). Soltar
// precisa de 2 blocos seguidos (~64 ms) para valer (o debounce). Devolve o número de amostras; 0
// se o I2S parar de entregar.
// A medição para o filtro de silêncio (C4, camada 3, 2026-11-22): o RMS de cada quadro de 100 ms e
// o pico sem as pontas, onde caem os cliques do botão (a gravação nasce no aperto e morre no
// soltar). Só imprime; não muda o que vai à ponte.
constexpr uint32_t QUADRO = TAXA / 10;      // 100 ms
constexpr uint32_t PONTA = TAXA * 15 / 100;  // 150 ms de cada lado
void medir(uint32_t n) {
  int32_t picoMeio = 0;
  for (uint32_t i = PONTA; n > 2 * PONTA && i < n - PONTA; i++) {
    int32_t a = gravacao[i] < 0 ? -gravacao[i] : gravacao[i];
    if (a > picoMeio) picoMeio = a;
  }
  Serial.printf("medida: pico sem as pontas=%ld; rms por 100 ms:", (long)picoMeio);
  for (uint32_t q = 0; q + QUADRO <= n; q += QUADRO) {
    double s2 = 0;
    for (uint32_t i = q; i < q + QUADRO; i++) s2 += (double)gravacao[i] * gravacao[i];
    Serial.printf(" %.0f", sqrt(s2 / QUADRO));
  }
  Serial.println();
}

// O caminho do áudio, um só para o uso e para a coleta (o que o modelo da wake word aprende é
// exatamente isto): o I2S entrega frames de 32 bits com os 24 de dado alinhados à esquerda; `>>8`,
// o passa-alta de 1ª ordem (tira o DC; o estado é contínuo entre chamadas), e o 24 -> 16 bits
// truncado em direção ao zero **antes** do ganho, cortado no int16. Devolve as saturadas somadas.
float prevX = 0, prevY = 0;
void converter(const int32_t *entrada, int n, int16_t *saida, uint32_t &saturadas) {
  for (int i = 0; i < n; i++) {
    float x = entrada[i] >> 8;
    float y = x - prevX + 0.995f * prevY;
    prevX = x;
    prevY = y;
    int32_t s = (int32_t)(y / 256.0f) * GANHO;
    if (s > 32767) {
      s = 32767;
      saturadas++;
    }
    if (s < -32768) {
      s = -32768;
      saturadas++;
    }
    saida[i] = (int16_t)s;
  }
}

constexpr int BLOCOS_PARA_SOLTAR = 2;
constexpr int LEITURAS_CURTAS_MAX = 50;  // ~50 leituras sem um bloco inteiro: o I2S parou
uint32_t gravar() {
  uint32_t n = 0;
  int32_t pico = 0;
  double soma2 = 0;
  uint32_t saturadas = 0;
  int soltos = 0, curtas = 0;
  while (n + BLOCO <= MAX_AMOSTRAS) {
    size_t lidos = i2s.readBytes((char *)bloco, sizeof(bloco));
    if (lidos < sizeof(bloco)) {
      esp_task_wdt_reset();
      if (++curtas > LEITURAS_CURTAS_MAX) {
        Serial.println("ERRO: o I2S parou de entregar áudio");
        return 0;
      }
      if (!apertado() && ++soltos >= BLOCOS_PARA_SOLTAR) break;
      continue;
    }
    curtas = 0;
    converter(bloco, BLOCO, gravacao + n, saturadas);
    for (int i = 0; i < BLOCO; i++) {
      int32_t s = gravacao[n + i];
      int32_t a = s < 0 ? -s : s;
      if (a > pico) pico = a;
      soma2 += (double)s * s;
    }
    n += BLOCO;
    esp_task_wdt_reset();
    soltos = apertado() ? 0 : soltos + 1;
    if (soltos >= BLOCOS_PARA_SOLTAR) break;
    if (!avisoDeLimite && n >= MAX_AMOSTRAS - AVISO_S * TAXA) {
      avisoDeLimite = true;
      Serial.printf("gravacao: faltam %lu s\n", (unsigned long)AVISO_S);
    }
  }
  if (n + BLOCO > MAX_AMOSTRAS && apertado()) {
    Serial.printf("gravacao: chegou ao limite de %lu s; o que vier depois nao entra\n",
                  (unsigned long)MAX_GRAVACAO_S);
  }
  Serial.printf("gravado: %.2f s, pico=%ld, rms=%.0f, saturadas=%lu (ganho %d)\n", n / (float)TAXA,
                (long)pico, n ? sqrt(soma2 / n) : 0.0, (unsigned long)saturadas, GANHO);
  medir(n);
  return n;
}

// A gravação de um aperto: 0 se foi um toque (soltou antes de SEGURAR_MS; o áudio se descarta),
// senão as amostras da fala.
uint32_t gravarDecidindo(uint32_t apertouEm) {
  gravandoDesde = apertouEm;
  uint32_t amostras = gravar();
  gravandoDesde = 0;
  if (millis() - apertouEm < SEGURAR_MS) return 0;  // um toque
  Serial.println("botao: fala");
  return amostras;
}

// O cabeçalho de 44 bytes do WAV (PCM 16 kHz, mono, 16 bits) de `amostras` amostras.
void escreverCabecalho(uint8_t *wav, uint32_t amostras) {
  uint32_t dados = amostras * 2;
  auto u32 = [&](int off, uint32_t v) { memcpy(wav + off, &v, 4); };
  auto u16 = [&](int off, uint16_t v) { memcpy(wav + off, &v, 2); };
  memcpy(wav, "RIFF", 4);
  u32(4, 36 + dados);
  memcpy(wav + 8, "WAVEfmt ", 8);
  u32(16, 16);
  u16(20, 1);
  u16(22, 1);
  u32(24, TAXA);
  u32(28, TAXA * 2);
  u16(32, 2);
  u16(34, 16);
  memcpy(wav + 36, "data", 4);
  u32(40, dados);
}

// O WAV da gravação: o cabeçalho e as amostras, num buffer novo da PSRAM.
uint8_t *montarWav(uint32_t amostras, size_t &tamanho) {
  tamanho = 44 + amostras * 2;
  uint8_t *wav = (uint8_t *)ps_malloc(tamanho);
  if (!wav) return nullptr;
  escreverCabecalho(wav, amostras);
  memcpy(wav + 44, gravacao, amostras * 2);
  return wav;
}

// Uma palavra ou o botão em curso (o aviso, a gravação, o /falar, o /estado): a tarefa do registro
// não começa nenhuma entrega, e o cliente principal espera a que estiver no meio acabar. Nunca três
// TLS ao mesmo tempo, e a conversa não disputa a Wi-Fi com um clipe.
volatile bool atendendo = false;
volatile bool registroEnviando = false;
struct Atendendo {
  Atendendo() { atendendo = true; }
  ~Atendendo() { atendendo = false; }
};

// --- a rede e a ponte ----------------------------------------------------------------------------

#if TEM_SEGREDOS
NetworkClientSecure cliente;
NetworkClientSecure clienteDoAviso;
NetworkClientSecure clienteDoRegistro;  // a tarefa do registro (H2r): um cliente TLS por tarefa

bool garantirWifi() {
  if (WiFi.status() == WL_CONNECTED) return true;
  Serial.println("wifi: conectando...");
  WiFi.begin(WIFI_SSID, WIFI_SENHA);
  for (int i = 0; i < 60 && WiFi.status() != WL_CONNECTED; i++) {
    delay(250);
    esp_task_wdt_reset();
  }
  if (WiFi.status() != WL_CONNECTED) {
    Serial.printf("wifi: falhou (status %d)\n", WiFi.status());
    return false;
  }
  Serial.printf("wifi: ok, sinal %d dBm\n", WiFi.RSSI());  // nem o nome da rede nem o IP no log
  return true;
}

// O estado que a ponte devolveu ("ok", "aguardando", "desligado", "vazio", "nada", "ocupado",
// "erro"), ou "sem-rede"/"http-N" quando nem chegou lá. A resposta é pequena: sem biblioteca JSON.
// `tipo` é o Content-Type do corpo; o aviso da palavra usa outro cliente (`clienteDoAviso`): ele corre
// numa tarefa à parte enquanto o laço grava, e um cliente TLS não se divide entre duas tarefas.
// `reusar` = falso fecha a conexão no fim: o registro não segura um 3º TLS aberto entre entregas.
String pedirPonte(NetworkClientSecure &conexao, const char *rota, const uint8_t *corpo,
                  size_t tamanho, const char *tipo = "audio/wav", bool reusar = true) {
  if (!garantirWifi()) return "sem-rede";
  HTTPClient http;
  http.setReuse(reusar);
  http.setTimeout(PRAZO_HTTP_MS);
  http.setConnectTimeout(10000);
  if (!http.begin(conexao, PONTE_HOST, PONTE_PORTA, rota, true)) return "sem-rede";
  http.addHeader("Authorization", String("Bearer ") + APARELHO_TOKEN);
  int codigo;
  if (corpo) {
    http.addHeader("Content-Type", tipo);
    codigo = http.POST((uint8_t *)corpo, tamanho);
  } else if (strcmp(rota, "/saude") == 0 || strcmp(rota, "/estado") == 0) {
    codigo = http.GET();
  } else {
    codigo = http.POST(String());
  }
  String texto = codigo > 0 ? http.getString() : "";
  http.end();
  if (codigo <= 0) {
    Serial.printf("ponte %s: falhou (%s)\n", rota, HTTPClient::errorToString(codigo).c_str());
    return "sem-rede";
  }
  int i = texto.indexOf("\"estado\":\"");
  String estado = i >= 0 ? texto.substring(i + 10, texto.indexOf('"', i + 10)) : "";
  if (texto.indexOf("\"ok\":true") >= 0) estado = "ok";  // o /saude
  if (estado.isEmpty()) estado = String("http-") + codigo;
  if (strcmp(rota, "/estado") != 0 || estado != "pensando") {  // sem uma linha por segundo
    Serial.printf("ponte %s: HTTP %d, estado %s\n", rota, codigo, estado.c_str());
  }
  return estado;
}

// O cliente principal (a fala, o toque, o estado): antes, a entrega do registro que estiver no meio
// acaba (com `atendendo` ligado, nenhuma outra começa).
String pedirPonte(const char *rota, const uint8_t *corpo, size_t tamanho) {
  uint32_t inicio = millis();
  while (registroEnviando && millis() - inicio < PRAZO_HTTP_MS + 2000) {
    delay(10);
    esp_task_wdt_reset();
  }
  return pedirPonte(cliente, rota, corpo, tamanho);
}

// Depois do 202: pergunta até sair do "pensando" (o LED pisca rápido enquanto isso).
String esperarResultado(String estado) {
  uint32_t inicio = millis();
  while (estado == "pensando") {
    if (millis() - inicio > ESPERA_TOTAL_MS) return "erro";
    delay(PERGUNTAR_A_CADA_MS);
    esp_task_wdt_reset();
    estado = pedirPonte("/estado", nullptr, 0);
    if (estado == "sem-rede") estado = "pensando";  // um soluço da Wi-Fi não perde a resposta
  }
  return estado;
}

void mostrar(const String &estado) {
  if (estado == "ok") {
    led = Led::Ok;
  } else if (estado == "aguardando") {
    aguardandoAte = millis() + 60000;
    led = Led::Aguardando;
  } else if (estado == "desligado") {
    led = Led::Desligado;
  } else if (estado == "vazio" || estado == "nada") {
    led = Led::Ocioso;
  } else {
    led = Led::Erro;
  }
}
#endif

// --- a coleta da wake word (H2) ----------------------------------------------------------------------

// Um firmware só (D71): a placa liga sempre no uso. Com o laço parado, a linha PEDIDO_COLETA vinda
// pela USB (o `coleta.py` do Mac) põe a placa na coleta: o áudio vai sem parar pela USB, pelo mesmo
// `converter` do uso, e nada vai à ponte. Na coleta, a mesma linha repetida é o sinal de que o Mac
// segue lá; PEDIDO_USO, ou SINAL_MS sem sinal (o Mac travou ou dormiu), reinicia a placa, e ela volta
// no uso: a voz do estúdio nunca fica desligada à espera de alguém. Só quem tem o cabo USB pede.
constexpr char PEDIDO_COLETA[] = "VKC1 COLETA";
constexpr char PEDIDO_USO[] = "VKC1 USO";
constexpr uint32_t SINAL_MS = 30000;
constexpr int BLOCOS_VELHOS = 16;  // o áudio velho que o DMA guardou com o laço parado (~0,5 s)
bool emColeta = false;
uint32_t ultimoSinal = 0;

#if TEM_ESCUTA
// O limiar da escuta pela USB: `VKC1 LIMIAR 0.95` (gravado no NVS, ligado a este modelo). Não é um
// Pedido: o laço o trata depois (`limiarPendente`), e a coleta o ignora.
constexpr char PEDIDO_LIMIAR[] = "VKC1 LIMIAR ";
float limiarPedido = -1;  // < 0: o número não se leu
bool limiarPendente = false;
// Os tempos do fim da fala pela USB: `VKC1 FIM 800 5000 300 30` (V3). Como o limiar: o laço trata.
constexpr char PEDIDO_FIM[] = "VKC1 FIM ";
char fimPedido[24] = "";
bool fimPendente = false;
// O `T_registro` pela USB: `VKC1 REGISTRO 0.50` (H2r, D93). Como o limiar: o laço trata.
constexpr char PEDIDO_REGISTRO[] = "VKC1 REGISTRO ";
float registroPedido = -1;
bool registroPendente = false;
#endif
enum class Pedido : uint8_t { Nenhum, Coleta, Uso };
Pedido lerPedido() {
  static char linha[40];
  static size_t n = 0;
  Pedido visto = Pedido::Nenhum;
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n') {
      linha[n < sizeof(linha) ? n : sizeof(linha) - 1] = 0;
      bool coube = n < sizeof(linha);  // uma linha comprida demais nunca é pedido
      n = 0;
      if (coube && strcmp(linha, PEDIDO_USO) == 0) return Pedido::Uso;
      if (coube && strcmp(linha, PEDIDO_COLETA) == 0) visto = Pedido::Coleta;
#if TEM_ESCUTA
      if (coube && strncmp(linha, PEDIDO_LIMIAR, sizeof(PEDIDO_LIMIAR) - 1) == 0) {
        const char *numero = linha + sizeof(PEDIDO_LIMIAR) - 1;
        char *fim = nullptr;
        float v = strtof(numero, &fim);
        limiarPedido = (fim != numero && *fim == 0) ? v : -1;
        limiarPendente = true;
      }
      if (coube && strncmp(linha, PEDIDO_REGISTRO, sizeof(PEDIDO_REGISTRO) - 1) == 0) {
        const char *numero = linha + sizeof(PEDIDO_REGISTRO) - 1;
        char *fim = nullptr;
        float v = strtof(numero, &fim);
        registroPedido = (fim != numero && *fim == 0) ? v : -1;
        registroPendente = true;
      }
      if (coube && strncmp(linha, PEDIDO_FIM, sizeof(PEDIDO_FIM) - 1) == 0) {
        strncpy(fimPedido, linha + sizeof(PEDIDO_FIM) - 1, sizeof(fimPedido) - 1);
        fimPedido[sizeof(fimPedido) - 1] = 0;
        fimPendente = true;
      }
#endif
    } else if (c != '\r') {
      if (n < sizeof(linha) - 1) linha[n] = c;
      if (n < sizeof(linha)) n++;
    }
  }
  return visto;
}

// Um quadro por bloco do I2S (32 ms), little-endian: "VKC1" | seq u32 | t_us u32 (micros() logo
// depois da leitura) | n u16 | flags u16 (bit 0 = botão apertado) | n × int16 | FNV-1a 32 de tudo
// entre o mágico e ele. O `coleta.py` do Mac confere o seq (buraco = quadro perdido), o checksum e o
// tempo (um transbordo do DMA do I2S não pula o seq, mas aparece no t_us).
constexpr char MAGICO[4] = {'V', 'K', 'C', '1'};
constexpr int QUADRO_BYTES = 4 + 4 + 4 + 2 + 2 + BLOCO * 2 + 4;
constexpr uint32_t STATUS_A_CADA_MS = 10000;
uint8_t quadro[QUADRO_BYTES];
int16_t blocoColetado[BLOCO];

uint32_t fnv1a(const uint8_t *dados, size_t n) {
  uint32_t h = 2166136261u;
  for (size_t i = 0; i < n; i++) {
    h ^= dados[i];
    h *= 16777619u;
  }
  return h;
}

void coletar() {
  static uint32_t seq = 0, descartados = 0, curtas = 0, saturadas = 0, maiorVoltaUs = 0;
  static uint32_t ultimoStatus = 0;
  size_t lidos = i2s.readBytes((char *)bloco, sizeof(bloco));
  esp_task_wdt_reset();
  if (lidos < sizeof(bloco)) {
    curtas++;  // o bloco incompleto se perde: o Mac vê pelo t_us
    return;
  }
  uint32_t t = micros();
  converter(bloco, BLOCO, blocoColetado, saturadas);
  uint16_t n = BLOCO, flags = apertado() ? 1 : 0;
  memcpy(quadro, MAGICO, 4);
  memcpy(quadro + 4, &seq, 4);
  memcpy(quadro + 8, &t, 4);
  memcpy(quadro + 12, &n, 2);
  memcpy(quadro + 14, &flags, 2);
  memcpy(quadro + 16, blocoColetado, BLOCO * 2);
  uint32_t soma = fnv1a(quadro + 4, QUADRO_BYTES - 8);
  memcpy(quadro + QUADRO_BYTES - 4, &soma, 4);
  // O quadro vai inteiro ou não vai: meio quadro viraria lixo no Mac, e esperar a USB atrasaria o
  // I2S. Sem espaço, descarta, e o seq pula (o Mac conta a lacuna).
  if (Serial.availableForWrite() >= QUADRO_BYTES) {
    Serial.write(quadro, QUADRO_BYTES);
  } else {
    descartados++;
  }
  seq++;
  uint32_t volta = micros() - t;
  if (volta > maiorVoltaUs) maiorVoltaUs = volta;
  if (millis() - ultimoStatus >= STATUS_A_CADA_MS) {
    ultimoStatus = millis();
    Serial.printf("\ncoleta: status ganho=%d seq=%lu descartados=%lu curtas=%lu saturadas=%lu "
                  "maior_volta_us=%lu\n",
                  GANHO, (unsigned long)seq, (unsigned long)descartados, (unsigned long)curtas,
                  (unsigned long)saturadas, (unsigned long)maiorVoltaUs);
    maiorVoltaUs = 0;
  }
}

void entrarNaColeta() {
  emColeta = true;
  ultimoSinal = millis();
  led = Led::Ocioso;
  Serial.printf("\ncoleta: ganho=%d taxa=%lu bloco=%d quadro=%d\n", GANHO, (unsigned long)TAXA, BLOCO,
                QUADRO_BYTES);
  for (int i = 0; i < BLOCOS_VELHOS; i++) {
    i2s.readBytes((char *)bloco, sizeof(bloco));
    esp_task_wdt_reset();
  }
}

void voltarAoUso(const char *motivo) {
  Serial.printf("\ncoleta: volta ao uso (%s)\n", motivo);
  Serial.flush();
  delay(200);
  ESP.restart();  // pelo boot: o uso começa do mesmo estado de sempre
}

void lacoDaColeta() {
  Pedido pedido = lerPedido();
  if (pedido == Pedido::Uso) voltarAoUso("pedido do Mac");
  if (pedido == Pedido::Coleta) ultimoSinal = millis();
  if (millis() - ultimoSinal > SINAL_MS) voltarAoUso("sem sinal do Mac");
  coletar();
}

#if TEM_ESCUTA
// --- a escuta contínua (H2m2) ----------------------------------------------------------------------

// Com a placa parada, um bloco do I2S por volta do laço, pelo mesmo `converter()`. O I2S guarda 6 x
// 240 amostras (90 ms; o padrão do ESP_I2S): uma volta do laço mais longa que isso perde áudio, e a
// linha de status diz a maior.
constexpr uint32_t DMA_US = 6 * 240 * 1000000ull / TAXA;
constexpr uint32_t STATUS_ESCUTA_MS = 60000;
bool escutaLigada = false;
bool escutaRecomeca = false;  // depois de um aperto ou de um turno: o áudio velho não conta
int16_t blocoEscuta[BLOCO];
// O que a fala da palavra e o registro usam: o anel dos últimos 3 s (na PSRAM; a fala leva só os
// `PRE_BLOCOS` do fim), o RMS dos últimos ~1,5 s (o ruído de antes da palavra) e os blocos ouvidos
// desde o boot (as horas ouvindo).
int16_t *anel = nullptr;
int anelProximo = 0, anelCheios = 0;
float rmsRecentes[PISO_BLOCOS];
int rmsProximo = 0, rmsCheios = 0;
uint32_t blocosOuvidos = 0;
bool acordouAgora = false;
uint8_t mediaDoDisparo = 0;

// Os últimos `blocos` do anel (no máximo os que ele tem), do mais velho ao mais novo, em `destino`.
// Devolve as amostras copiadas.
uint32_t copiarDoAnel(int16_t *destino, int blocos) {
  if (!anel) return 0;
  if (blocos > anelCheios) blocos = anelCheios;
  for (int i = 0; i < blocos; i++) {
    int indice = (anelProximo - blocos + i + ANEL_BLOCOS) % ANEL_BLOCOS;
    memcpy(destino + i * BLOCO, anel + indice * BLOCO, BLOCO * sizeof(int16_t));
  }
  return (uint32_t)blocos * BLOCO;
}

// --- o registro das quase-ativações (H2r, D93) ---
// A fila na PSRAM: cada lugar já é um WAV inteiro (o cabeçalho e até 3 s), mandado sem cópia. O laço
// escreve no fim; a tarefa do registro manda o da frente e só depois o tira. Cheia: o clipe novo se
// perde, e a conta (`perdidos`) vai na próxima entrega.
constexpr size_t CLIPE_BYTES = 44 + (size_t)ANEL_BLOCOS * BLOCO * sizeof(int16_t);
struct Clipe {
  uint8_t *wav;
  size_t tamanho;
  uint32_t quandoMs;  // o cruzamento (ou o disparo): a ponte tira a idade da hora dela
  uint16_t pico;      // em milésimos, como o limiar
  bool ativou;
  const char *desfecho;
};
Clipe fila[FILA_CLIPES];
volatile int filaInicio = 0, filaN = 0;
volatile uint32_t perdidos = 0;
portMUX_TYPE travaDaFila = portMUX_INITIALIZER_UNLOCKED;
bool filaPronta = false;
uint32_t bootId = 0;  // o `esp_random()` do boot: a ponte soma as horas por boot
int episodioBlocos = 0;  // 0 = fora de um episódio; senão, os blocos desde o cruzamento (ele é o 1º)
uint8_t episodioPico = 0;
uint32_t episodioMs = 0;
bool esperarCair = false;  // o último episódio acabou com a média ainda acima: rearma quando cair

bool prepararFila() {
  for (int i = 0; i < FILA_CLIPES; i++) {
    fila[i].wav = (uint8_t *)ps_malloc(CLIPE_BYTES);
    if (!fila[i].wav) return false;
  }
  return true;
}

// O lugar no fim da fila, ou nullptr (cheia: um perdido). Só o laço escreve: o lugar é dele até o
// `fecharNaFila`, e a tarefa só lê os `filaN` da frente.
Clipe *lugarNaFila() {
  if (!filaPronta) return nullptr;
  Clipe *c = nullptr;
  portENTER_CRITICAL(&travaDaFila);
  if (filaN < FILA_CLIPES) {
    c = &fila[(filaInicio + filaN) % FILA_CLIPES];
  } else {
    perdidos = perdidos + 1;
  }
  portEXIT_CRITICAL(&travaDaFila);
  return c;
}

void fecharNaFila(Clipe *c, uint32_t amostras, uint8_t media, bool ativou, const char *desfecho,
                  uint32_t quandoMs) {
  escreverCabecalho(c->wav, amostras);
  c->tamanho = 44 + amostras * sizeof(int16_t);
  c->quandoMs = quandoMs;
  c->pico = (uint16_t)(media * 1000u / 255u);
  c->ativou = ativou;
  c->desfecho = desfecho;
  int n;
  portENTER_CRITICAL(&travaDaFila);
  n = filaN + 1;
  filaN = n;
  portEXIT_CRITICAL(&travaDaFila);
  Serial.printf("registro: quase p=%.3f ativou=%d %s (%.2f s) -> fila %d\n", c->pico / 1000.0f,
                ativou ? 1 : 0, desfecho, amostras / (float)TAXA, n);
}

// O episódio: cruzou o `T_registro`, ouve mais `DEPOIS_BLOCOS` guardando o pico e enfileira o anel
// inteiro. Um episódio por cruzamento: só rearma quando a média volta para baixo do `T_registro`.
void registrarBloco(uint8_t maior) {
  bool acima = escutaAcimaDoRegistro(maior);
  if (episodioBlocos > 0) {
    if (maior > episodioPico) episodioPico = maior;
    if (++episodioBlocos > DEPOIS_BLOCOS) {
      episodioBlocos = 0;
      esperarCair = true;
      if (Clipe *c = lugarNaFila()) {
        uint32_t n = copiarDoAnel((int16_t *)(c->wav + 44), ANEL_BLOCOS);
        fecharNaFila(c, n, episodioPico, false, "nenhum", episodioMs);
      }
    }
  } else if (acima && !esperarCair) {
    episodioBlocos = 1;
    episodioPico = maior;
    episodioMs = millis();
  }
  if (!acima && episodioBlocos == 0) esperarCair = false;
}

float rmsDe(const int16_t *amostras, int n) {
  double s2 = 0;
  for (int i = 0; i < n; i++) s2 += (double)amostras[i] * amostras[i];
  return sqrt(s2 / n);
}

// O ruído de antes da palavra: o p20 do RMS dos últimos blocos (a palavra em si fica acima dele).
float pisoDoRuido() {
  if (rmsCheios == 0) return 0;
  float ordenados[PISO_BLOCOS];
  memcpy(ordenados, rmsRecentes, rmsCheios * sizeof(float));
  std::sort(ordenados, ordenados + rmsCheios);
  return ordenados[rmsCheios / 5];
}

void ouvirUmBloco() {
  static uint32_t fimDaLeitura = 0, maiorVolta = 0, voltasLongas = 0, curtas = 0, saturadas = 0;
  static uint32_t ultimoStatus = millis();
  if (escutaRecomeca) {
    escutaRecomeca = false;
    escutaRecomecar();
    anelCheios = anelProximo = rmsCheios = rmsProximo = 0;
    episodioBlocos = 0;  // um episódio no meio de um aperto ou de um turno se perde
    esperarCair = false;
    for (int i = 0; i < BLOCOS_VELHOS; i++) {
      i2s.readBytes((char *)bloco, sizeof(bloco));
      esp_task_wdt_reset();
    }
    fimDaLeitura = 0;
  }
  uint32_t comeco = micros();
  if (fimDaLeitura) {
    uint32_t volta = comeco - fimDaLeitura;  // o tempo em que ninguém leu o I2S
    if (volta > maiorVolta) maiorVolta = volta;
    if (volta > DMA_US - 32000) voltasLongas++;  // perto de transbordar
  }
  size_t lidos = i2s.readBytes((char *)bloco, sizeof(bloco));
  fimDaLeitura = micros();
  if (lidos < sizeof(bloco)) {
    curtas++;
    return;
  }
  converter(bloco, BLOCO, blocoEscuta, saturadas);
  blocosOuvidos++;
  if (anel) {
    memcpy(anel + anelProximo * BLOCO, blocoEscuta, sizeof(blocoEscuta));
    anelProximo = (anelProximo + 1) % ANEL_BLOCOS;
    if (anelCheios < ANEL_BLOCOS) anelCheios++;
  }
  rmsRecentes[rmsProximo] = rmsDe(blocoEscuta, BLOCO);
  rmsProximo = (rmsProximo + 1) % PISO_BLOCOS;
  if (rmsCheios < PISO_BLOCOS) rmsCheios++;
  uint8_t media = 0, maior = 0;
  if (escutaOuvir(blocoEscuta, BLOCO, media, maior)) {
    led = Led::Acordou;
    Serial.printf("escuta: acordou (media %u/255 = %.3f; limiar %.3f %s)\n", media, media / 255.0f,
                  escutaLimiar() / 1000.0f, escutaOrigemDoLimiar());
    acordouAgora = true;
    mediaDoDisparo = media;
    episodioBlocos = 0;  // o clipe da ativação (`registrarAtivacao`) cobre este cruzamento
    esperarCair = true;
  } else {
    registrarBloco(maior);
  }
  if (millis() - ultimoStatus >= STATUS_ESCUTA_MS) {
    ultimoStatus = millis();
    EstadoDaEscuta e = escutaEstado();
    Serial.printf("escuta: status invocacoes=%lu media_us=%lu maior_us=%lu maior_volta_us=%lu "
                  "voltas_longas=%lu curtas=%lu acordou=%lu maior_media=%u heap=%u fila=%d "
                  "perdidos=%lu\n",
                  (unsigned long)e.invocacoes,
                  (unsigned long)(e.invocacoes ? e.somaUs / e.invocacoes : 0),
                  (unsigned long)e.maiorUs, (unsigned long)maiorVolta, (unsigned long)voltasLongas,
                  (unsigned long)curtas, (unsigned long)e.acordou, e.maiorMedia,
                  (unsigned)ESP.getFreeHeap(), (int)filaN, (unsigned long)perdidos);
    maiorVolta = voltasLongas = curtas = 0;
  }
}

// Os tempos do fim da fala: os padrões, ou o que o dono gravou pela USB (`VKC1 FIM`).
struct FimDaFala {
  uint16_t silencioMs = FIM_SILENCIO_MS, ninguemMs = FIM_NINGUEM_MS, falaMs = FIM_FALA_MS,
           fatorX10 = FIM_FATOR_X10;
};
FimDaFala fimDaFala;

bool fimValido(const FimDaFala &f) {
  return f.silencioMs >= 300 && f.silencioMs <= 3000 && f.ninguemMs >= 1000 &&
         f.ninguemMs <= 15000 && f.falaMs >= 100 && f.falaMs <= 2000 && f.fatorX10 >= 15 &&
         f.fatorX10 <= 100;
}

void lerFimDaFala() {
  Preferences nvs;
  if (!nvs.begin("fim", true)) return;  // nunca gravado: os padrões
  FimDaFala f;
  f.silencioMs = nvs.getUShort("silencio", f.silencioMs);
  f.ninguemMs = nvs.getUShort("ninguem", f.ninguemMs);
  f.falaMs = nvs.getUShort("fala", f.falaMs);
  f.fatorX10 = nvs.getUShort("fator", f.fatorX10);
  nvs.end();
  if (fimValido(f)) fimDaFala = f;
}

void mostrarFimDaFala(const char *prefixo) {
  Serial.printf("%s silencio=%u ms, ninguem=%u ms, fala=%u ms, fator=%.1f (piso min %u)\n", prefixo,
                fimDaFala.silencioMs, fimDaFala.ninguemMs, fimDaFala.falaMs,
                fimDaFala.fatorX10 / 10.0f, FIM_PISO_MIN);
}

void tratarFim() {
  unsigned a = 0, b = 0, c = 0, d = 0;
  char sobra = 0;
  FimDaFala f;
  bool leu = sscanf(fimPedido, "%u %u %u %u %c", &a, &b, &c, &d, &sobra) == 4 && a <= 65535 &&
             b <= 65535 && c <= 65535 && d <= 65535;
  if (leu) {
    f.silencioMs = a;
    f.ninguemMs = b;
    f.falaMs = c;
    f.fatorX10 = d;
  }
  Preferences nvs;
  if (leu && fimValido(f) && nvs.begin("fim", false)) {
    bool ok = nvs.putUShort("silencio", f.silencioMs) && nvs.putUShort("ninguem", f.ninguemMs) &&
              nvs.putUShort("fala", f.falaMs) && nvs.putUShort("fator", f.fatorX10);
    nvs.end();
    if (ok) {
      fimDaFala = f;
      mostrarFimDaFala("fim da fala: gravado:");
      return;
    }
  }
  Serial.println("fim da fala: recusado (silencio 300-3000, ninguem 1000-15000, fala 100-2000, "
                 "fator 15-100)");
  mostrarFimDaFala("fim da fala: segue");
}

#if TEM_SEGREDOS
// O aviso à ponte (`POST /acordou`), numa tarefa à parte: o aperto do TLS leva centenas de ms, e o
// DMA do I2S guarda só ~90 ms; o laço grava enquanto isso. A resposta vem depois do bipe tocado.
enum Aviso : int { AvisoEsperando = 0, AvisoOuvindo, AvisoDesligado, AvisoOcupado, AvisoErro };
volatile int avisoEstado = AvisoEsperando;
volatile bool avisoRodando = false;
volatile uint32_t avisoMs = 0;
char avisoCorpo[64];

void tarefaDoAviso(void *) {
  uint32_t inicio = millis();
  String e = pedirPonte(clienteDoAviso, "/acordou", (const uint8_t *)avisoCorpo, strlen(avisoCorpo),
                        "application/json");
  avisoMs = millis() - inicio;
  avisoEstado = e == "ouvindo"     ? AvisoOuvindo
                : e == "desligado" ? AvisoDesligado
                : e == "ocupado"   ? AvisoOcupado
                                   : AvisoErro;
  avisoRodando = false;
  vTaskDelete(nullptr);
}

enum class Fim : uint8_t { Silencio, Ninguem, Teto, Aviso, I2s };
uint32_t antesNaGravacao = 0;  // as amostras do anel no começo da gravação (o disparo vem depois)
const char *nomeDoFim(Fim f) {
  switch (f) {
    case Fim::Silencio: return "silencio";
    case Fim::Ninguem: return "ninguem falou";
    case Fim::Teto: return "teto";
    case Fim::Aviso: return "a ponte recusou";
    default: return "o I2S parou";
  }
}

// Grava a fala que a palavra abriu: a pré-gravação, depois bloco a bloco até o silêncio depois da
// fala, ninguém falar, o teto, ou a ponte responder que não (desligado, ocupado, erro). A fala só
// "começa" com `falaMs` de som acima do limiar **depois do bipe**; a pré-gravação (a própria palavra)
// e o som até o bipe vão no áudio, mas não contam, e o silêncio e o "ninguém falou" também só contam
// depois dele. Devolve as amostras.
uint32_t gravarPalavra(float limiar, Fim &fim) {
  uint32_t n = copiarDoAnel(gravacao, PRE_BLOCOS);  // só o fim do anel: o Whisper não ouve 3 s a mais
  antesNaGravacao = n;
  uint32_t somMs = 0, silencioMs = 0, desdeMs = 0, saturadas = 0;
  int curtas = 0;
  bool falando = false;
  // O dono espera o bipe para falar: o silêncio que encerra e o "ninguém falou" só contam depois
  // que o aviso voltou `ouvindo` (a ponte responde depois de tocar o bipe). Medido no C3
  // (2026-12-12): o 1º aviso levou 3,5 s, e um som de 0,5 s logo depois da palavra mais 800 ms de
  // silêncio fecharam a gravação antes do bipe; o pedido, dito depois dele, se perdeu.
  bool bipeTocou = false;
  fim = Fim::Teto;
  while (n + BLOCO <= MAX_PALAVRA_AMOSTRAS) {
    size_t lidos = i2s.readBytes((char *)bloco, sizeof(bloco));
    esp_task_wdt_reset();
    if (lidos < sizeof(bloco)) {
      if (++curtas > LEITURAS_CURTAS_MAX) {
        fim = Fim::I2s;
        return 0;
      }
      continue;
    }
    curtas = 0;
    converter(bloco, BLOCO, gravacao + n, saturadas);
    float rms = rmsDe(gravacao + n, BLOCO);
    n += BLOCO;
    int aviso = avisoEstado;
    if (!bipeTocou && aviso == AvisoOuvindo) {
      bipeTocou = true;
      desdeMs = 0;  // o "ninguém falou" conta do bipe
      silencioMs = 0;
    }
    desdeMs += BLOCO_MS;
    if (rms > limiar) {
      silencioMs = 0;
      // Só o som depois do bipe começa a fala. Medido no C5 (2026-12-12): a cauda da palavra e o
      // bipe pelos monitores somaram 256 a 512 ms antes dele, e um "Hey Viking" sem nada depois foi
      // ao Viking, que respondeu; uma frase curta dita direto, por cima do bipe, deu 640 a 736 ms, e
      // uma delas foi entendida errado. O dono escolheu: fala-se depois do bipe.
      if (bipeTocou) {
        somMs += BLOCO_MS;
        if (somMs >= fimDaFala.falaMs) falando = true;
      }
    } else if (falando) {
      silencioMs += BLOCO_MS;
    }
    if (falando && silencioMs >= fimDaFala.silencioMs) {
      fim = Fim::Silencio;
      break;
    }
    if (!falando && desdeMs >= fimDaFala.ninguemMs) {
      fim = Fim::Ninguem;
      break;
    }
    if (aviso != AvisoEsperando && aviso != AvisoOuvindo) {
      fim = Fim::Aviso;
      break;
    }
  }
  Serial.printf("palavra: gravado %.2f s (fim: %s; som depois do bipe %lu ms; saturadas %lu)\n",
                n / (float)TAXA, nomeDoFim(fim), (unsigned long)somMs, (unsigned long)saturadas);
  return n;
}

// O que a palavra virou, para o clipe da ativação (a lista fechada da ponte, `registro.DESFECHOS`).
const char *desfechoDaPalavra(int aviso, Fim fim, uint32_t amostras) {
  if (aviso == AvisoDesligado) return "desligado";
  if (aviso == AvisoOcupado) return "ocupado";
  if (aviso != AvisoOuvindo) return "erro";
  if (fim == Fim::I2s || amostras == 0) return "i2s";
  if (fim == Fim::Ninguem) return "ninguem";
  if (fim == Fim::Silencio) return "silencio";
  return "teto";
}

// O clipe da ativação: os ~2 s do anel até o disparo e o ~1 s da gravação logo depois dele (desde a
// D92, quase só o bipe). É assim que um disparo falso vira um negativo rotulado.
void registrarAtivacao(uint8_t media, uint32_t quandoMs, uint32_t amostras, const char *desfecho) {
  if (!anel) return;  // sem o anel não há o antes: nenhum clipe
  Clipe *c = lugarNaFila();
  if (!c) return;
  int16_t *destino = (int16_t *)(c->wav + 44);
  uint32_t n = copiarDoAnel(destino, ANTES_BLOCOS);
  if (amostras > antesNaGravacao) {
    uint32_t depois = amostras - antesNaGravacao;
    if (depois > (uint32_t)DEPOIS_BLOCOS * BLOCO) depois = (uint32_t)DEPOIS_BLOCOS * BLOCO;
    memcpy(destino + n, gravacao + antesNaGravacao, depois * sizeof(int16_t));
    n += depois;
  }
  fecharNaFila(c, n, media, true, desfecho, quandoMs);
}

// A tarefa do registro (núcleo 0, o próprio cliente TLS): o `/ouvindo` a cada minuto e os clipes da
// fila, um por vez, nunca com `atendendo` ligado. Um clipe que não chegou espera e tenta de novo; um
// que a ponte recusou sai da fila depois de `REGISTRO_TENTATIVAS`.
void tarefaDoRegistro(void *) {
  uint32_t ultimoOuvindo = millis(), esperarAte = millis();
  int tentativas = 0;
  char rota[160], corpo[48];
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(200));
    if (atendendo) continue;
    bool ouvindoVenceu = millis() - ultimoOuvindo >= OUVINDO_A_CADA_MS;
    bool clipePronto = filaN > 0 && (int32_t)(millis() - esperarAte) >= 0;
    if (!ouvindoVenceu && !clipePronto) continue;
    registroEnviando = true;
    if (atendendo) {  // a palavra chegou entre as duas linhas: ela vai primeiro
      registroEnviando = false;
      continue;
    }
    if (ouvindoVenceu) {
      ultimoOuvindo = millis();
      snprintf(corpo, sizeof(corpo), "{\"boot\":%lu,\"s\":%lu}", (unsigned long)bootId,
               (unsigned long)((uint64_t)blocosOuvidos * BLOCO_MS / 1000));
      pedirPonte(clienteDoRegistro, "/ouvindo", (const uint8_t *)corpo, strlen(corpo),
                 "application/json", false);
    } else {
      Clipe &c = fila[filaInicio];
      uint32_t p = perdidos;
      snprintf(rota, sizeof(rota),
               "/quase?pico=%u&ativou=%d&desfecho=%s&idade_ms=%lu&boot=%lu&perdidos=%lu",
               (unsigned)c.pico, c.ativou ? 1 : 0, c.desfecho,
               (unsigned long)(millis() - c.quandoMs), (unsigned long)bootId, (unsigned long)p);
      String e = pedirPonte(clienteDoRegistro, rota, c.wav, c.tamanho, "audio/wav", false);
      bool chegou = e == "guardado" || e == "sem_clipe" || e == "desligado";
      if (chegou || (e != "sem-rede" && ++tentativas >= REGISTRO_TENTATIVAS)) {
        Serial.printf("registro: quase p=%.3f ativou=%d -> %s\n", c.pico / 1000.0f,
                      c.ativou ? 1 : 0, e.c_str());
        portENTER_CRITICAL(&travaDaFila);
        if (chegou) perdidos -= p;
        filaInicio = (filaInicio + 1) % FILA_CLIPES;
        filaN = filaN - 1;
        portEXIT_CRITICAL(&travaDaFila);
        tentativas = 0;
      } else {
        esperarAte = millis() + REGISTRO_ESPERA_MS;
      }
    }
    registroEnviando = false;
  }
}

// A palavra acordou a placa: avisa a ponte (o bipe), grava até o fim da fala e manda.
void atenderPalavra(uint8_t media) {
  uint32_t disparoMs = millis();
  if (!anel || avisoRodando) {  // um aviso velho ainda preso na rede: esta não vale
    Serial.println("palavra: ignorada (o aviso anterior ainda não voltou)");
    antesNaGravacao = 0;
    registrarAtivacao(media, disparoMs, 0, "ignorada");
    led = Led::Erro;
    return;
  }
  float piso = pisoDoRuido();
  float limiar = max(piso * fimDaFala.fatorX10 / 10.0f, (float)FIM_PISO_MIN);
  snprintf(avisoCorpo, sizeof(avisoCorpo), "{\"prob\":%u,\"ouvindo_s\":%lu}",
           (unsigned)(media * 1000u / 255u), (unsigned long)((uint64_t)blocosOuvidos * BLOCO_MS / 1000));
  avisoEstado = AvisoEsperando;
  avisoRodando = true;
  if (xTaskCreatePinnedToCore(tarefaDoAviso, "aviso", 10240, nullptr, 1, nullptr, 0) != pdPASS) {
    avisoRodando = false;
    avisoEstado = AvisoErro;
  }
  led = Led::Gravando;
  Fim fim;
  uint32_t amostras = gravarPalavra(limiar, fim);
  uint32_t espera = millis();
  while (avisoEstado == AvisoEsperando && millis() - espera < PRAZO_DO_AVISO_MS) {
    delay(10);
    esp_task_wdt_reset();
  }
  int aviso = avisoEstado;
  Serial.printf("palavra: piso %.0f, limiar %.0f; aviso %d em %lu ms; heap %u\n", piso, limiar,
                aviso, (unsigned long)avisoMs, (unsigned)ESP.getFreeHeap());
  registrarAtivacao(media, disparoMs, amostras, desfechoDaPalavra(aviso, fim, amostras));
  if (aviso == AvisoDesligado) {
    led = Led::Desligado;
    return;
  }
  if (aviso != AvisoOuvindo || fim == Fim::I2s || amostras == 0) {
    led = Led::Erro;
    return;
  }
  if (fim == Fim::Ninguem) {  // acordou à toa (ou o dono desistiu): nada vai ao Viking
    led = Led::Ocioso;
    return;
  }
  size_t tamanho = 0;
  uint8_t *wav = montarWav(amostras, tamanho);
  if (!wav) {
    Serial.println("ERRO: sem PSRAM para o WAV");
    led = Led::Erro;
    return;
  }
  led = Led::Esperando;
  String estado = pedirPonte("/falar?origem=palavra", wav, tamanho);
  free(wav);
  mostrar(esperarResultado(estado));
}
#endif

void tratarRegistro() {
  float v = registroPedido;
  uint16_t m = v > 0 ? (uint16_t)(v * 1000.0f + 0.5f) : 0;
  if (v > 0 && escutaMudarRegistro(m)) {
    Serial.printf("registro: T %.3f (gravado)\n", m / 1000.0f);
  } else {
    Serial.printf("registro: recusado (entre %.3f e abaixo do limiar %.3f; segue %.3f)\n",
                  ESCUTA_REGISTRO_MIN / 1000.0f, escutaLimiar() / 1000.0f,
                  escutaRegistro() / 1000.0f);
  }
}

void tratarLimiar() {
  float v = limiarPedido;
  uint16_t m = v > 0 ? (uint16_t)(v * 1000.0f + 0.5f) : 0;
  if (v > 0 && escutaMudarLimiar(m)) {
    Serial.printf("escuta: limiar %.3f (gravado)\n", m / 1000.0f);
  } else {
    Serial.printf("escuta: limiar recusado (entre %.3f e %.3f; segue %.3f)\n",
                  ESCUTA_LIMIAR_MIN / 1000.0f, ESCUTA_LIMIAR_MAX / 1000.0f,
                  escutaLimiar() / 1000.0f);
  }
}
#endif

// --- o laço ----------------------------------------------------------------------------------------

void setup() {
  Serial.setTxBufferSize(16384);  // a coleta: ~15 quadros de folga para a USB
  Serial.setTxTimeoutMs(5);
  Serial.begin(115200);
  delay(500);
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(PIN_LED_EXT, OUTPUT);
  pinMode(PIN_BOTAO, INPUT_PULLUP);
  ledFisico(false);
  Serial.println("\n== Viking voz (H1) ==");
  Serial.printf("chip %s rev %d; psram livre: %u bytes\n", ESP.getChipModel(),
                ESP.getChipRevision(), (unsigned)ESP.getFreePsram());

  esp_task_wdt_config_t wdt = {
      .timeout_ms = WDT_S * 1000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&wdt);
  esp_task_wdt_add(NULL);

  gravacao = (int16_t *)ps_malloc(MAX_AMOSTRAS * sizeof(int16_t));
  if (!gravacao) {
    Serial.println("ERRO: sem PSRAM para a gravação");
    while (true) {
      ledFisico(true);
      delay(100);
      ledFisico(false);
      delay(100);
      esp_task_wdt_reset();
    }
  }
  i2s.setPins(PIN_BCLK, PIN_WS, -1, PIN_DIN);
  if (!i2s.begin(I2S_MODE_STD, TAXA, I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO,
                 I2S_STD_SLOT_LEFT)) {
    Serial.println("ERRO: i2s.begin falhou");
    while (true) {
      delay(1000);
      esp_task_wdt_reset();
    }
  }
  xTaskCreatePinnedToCore(tarefaDoLed, "led", 2048, nullptr, 1, nullptr, 0);
  Serial.printf("botao: D1 (GPIO%d), %s\n", PIN_BOTAO, apertado() ? "APERTADO no boot?" : "solto");

#if TEM_SEGREDOS
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  cliente.setCACert(PONTE_CERTIFICADO);
  clienteDoAviso.setCACert(PONTE_CERTIFICADO);
  clienteDoRegistro.setCACert(PONTE_CERTIFICADO);
  if (garantirWifi()) {
    configTime(0, 0, "pool.ntp.org", "time.google.com");  // a validade do certificado
    struct tm agora;
    Serial.println(getLocalTime(&agora, 10000) ? "hora: ok" : "hora: sem NTP (segue)");
    Serial.printf("ponte: saude -> %s\n", pedirPonte("/saude", nullptr, 0).c_str());
  }
#else
  Serial.println("sem src/segredos.h: só o diagnóstico (botão, LED e microfone), nada vai à rede");
#endif
#if TEM_ESCUTA
  escutaLigada = escutaComecar();
  anel = (int16_t *)ps_malloc((size_t)ANEL_BLOCOS * BLOCO * sizeof(int16_t));
  lerFimDaFala();
  mostrarFimDaFala("fim da fala:");
  if (escutaLigada) {
    EstadoDaEscuta e = escutaEstado();
    Serial.printf("escuta: ligada, limiar %.3f (%s), arena %u bytes, modelo %s\n",
                  escutaLimiar() / 1000.0f, escutaOrigemDoLimiar(), (unsigned)e.arena,
                  escutaMarcaDoModelo());
  }
#if TEM_SEGREDOS
  bootId = esp_random();  // depois do Wi-Fi ligado: o gerador é de verdade
  filaPronta = anel && prepararFila();
  if (escutaLigada && filaPronta &&
      xTaskCreatePinnedToCore(tarefaDoRegistro, "registro", 10240, nullptr, 1, nullptr, 0) ==
          pdPASS) {
    Serial.printf("registro: T %.3f (%s), fila de %d clipes, boot %08lx\n",
                  escutaRegistro() / 1000.0f, escutaOrigemDoRegistro(), FILA_CLIPES,
                  (unsigned long)bootId);
  } else {
    filaPronta = false;
    Serial.println("registro: desligado (sem PSRAM para a fila ou sem a tarefa)");
  }
#endif
  escutaRecomeca = true;
#endif
  Serial.println(">>> PRONTO: segure o botão para falar; dois toques para aprovar <<<");
}

void loop() {
  if (emColeta) {
    lacoDaColeta();
    return;
  }
  if (lerPedido() == Pedido::Coleta) {
    entrarNaColeta();
    return;
  }
  esp_task_wdt_reset();
#if TEM_ESCUTA
  if (limiarPendente) {
    limiarPendente = false;
    tratarLimiar();
  }
  if (fimPendente) {
    fimPendente = false;
    tratarFim();
  }
  if (registroPendente) {
    registroPendente = false;
    tratarRegistro();
  }
  if (escutaLigada && !apertado()) {
    ouvirUmBloco();
    if (acordouAgora) {
      acordouAgora = false;
#if TEM_SEGREDOS
      Atendendo emCurso;
      atenderPalavra(mediaDoDisparo);
      // A resposta não acorda a placa: o /estado já esperou a fala inteira; mais 1 s surdo, e a
      // escuta recomeça com o aquecimento de 1 s dela.
      for (uint32_t i = 0; i < DEPOIS_DA_RESPOSTA_MS / 10; i++) {
        delay(10);
        esp_task_wdt_reset();
      }
      escutaRecomeca = true;
#endif
    }
    return;
  }
  if (!esperarBotao(true, escutaLigada ? 100 : 1000)) return;  // nada apertado (ou um soluço)
  escutaRecomeca = true;  // o aperto e o turno: a escuta recomeça do zero depois
#else
  if (!esperarBotao(true, 1000)) return;  // nada apertado
#endif
  Atendendo emCurso;  // o botão: o registro espera até a resposta
  uint32_t apertouEm = millis();
  // Grava já; depois decide: segurou (>= SEGURAR_MS) é fala, soltou antes é toque (talvez o
  // primeiro de dois). O LED só acende de "gravando" se passou do toque.
  uint32_t amostras = gravarDecidindo(apertouEm);
  if (amostras) {
    // Passou do teto (MAX_GRAVACAO_S) ainda apertado: espera soltar, para não começar outra.
    while (apertado()) {
      delay(10);
      esp_task_wdt_reset();
    }
    avisoDeLimite = false;
    Serial.printf("botao: soltou (%lu ms)\n", (unsigned long)(millis() - apertouEm));
    led = Led::Ocioso;
#if TEM_SEGREDOS
    size_t tamanho = 0;
    uint8_t *wav = montarWav(amostras, tamanho);
    if (!wav) {
      Serial.println("ERRO: sem PSRAM para o WAV");
      led = Led::Erro;
      return;
    }
    led = Led::Esperando;
    String estado = pedirPonte("/falar", wav, tamanho);
    free(wav);
    mostrar(esperarResultado(estado));
#else
    (void)amostras;
    led = Led::Ok;
#endif
    return;
  }
  // Um toque curto: o segundo tem de vir logo.
  if (esperarBotao(true, ENTRE_TOQUES_MS) && esperarBotao(false, SEGURAR_MS)) {
    Serial.println("botao: dois toques");
#if TEM_SEGREDOS
    led = Led::Esperando;
    mostrar(esperarResultado(pedirPonte("/toque", nullptr, 0)));
#else
    led = Led::Ok;
#endif
  } else {
    Serial.println("botao: um toque (nada)");
    esperarBotao(false, 2000);
  }
}

// Pont « volant MPG AliExpress → FluidNC » pour ESP32 (rév. 0, non testé, 9 déc. 2026)
// Lit un volant 100 PPR + sélecteur d'axe + sélecteur de pas, envoie des commandes de jog
// $J=... à la PiBot V5.88 par UART (port RJ12, section uart_channel1 du config.yaml).
// Carte : ESP32 DevKit (WROOM-32) quelconque. IDE Arduino ou PlatformIO, aucune bibliothèque.
//
// Câblage (couleurs du volant à relever sur l'étiquette ou la notice reçue) :
//   volant A / B  -> GPIO 34 / 35 : pull-up 4,7 k vers 3,3 V + diode BAT85 (cathode côté volant)
//                    (marche avec sorties NPN ou push-pull 5 V ; 34/35 n ont pas de pull-up interne)
//   axe X/Y/Z/4   -> GPIO 25 / 26 / 27 / 14, contact vers COM (= GND) ; aucune position = OFF
//   pas x1/x10/x100 -> GPIO 32 / 33 / 13, contact vers COM (= GND)
//   UART vers PiBot : TX = GPIO 17 -> RX PiBot, RX = GPIO 16 <- TX PiBot, GND commun
//   +5 V du volant et de l'ESP32 : module buck 24 -> 5 V (ou 5 V de la PiBot si elle en a assez)

#include <Arduino.h>

const int PIN_A = 34, PIN_B = 35;
const int PIN_AXE[4] = {25, 26, 27, 14};       // X, Y, Z, A(4e axe)
const char NOM_AXE[4] = {'X', 'Y', 'Z', 'A'};
const int PIN_PAS[3] = {32, 33, 13};            // x1, x10, x100
const float PAS_MM[3] = {0.01f, 0.1f, 1.0f};    // mm par cran en x1 / x10 / x100 (à ajuster)
const float AVANCE_MAX = 3000.0f;               // mm/min, ne pas dépasser le max_rate de la machine
const uint32_t PERIODE_MS = 50;                 // une commande de jog au plus toutes les 50 ms
const int MAX_EN_ATTENTE = 2;                   // commandes envoyées sans « ok » reçu

HardwareSerial Fnc(2);
volatile int32_t compteur = 0;
int enAttente = 0;
uint32_t dernierEnvoi = 0, dernierMouvement = 0;
bool enMouvement = false;
String ligne;

void IRAM_ATTR surA() {                          // 1 impulsion par front montant de A
  if (digitalRead(PIN_B)) compteur--; else compteur++;
}

int lireSelecteur(const int *pins, int n) {
  for (int i = 0; i < n; i++) if (digitalRead(pins[i]) == LOW) return i;
  return -1;
}

void lireReponses() {
  while (Fnc.available()) {
    char c = Fnc.read();
    if (c == '\n') {
      ligne.trim();
      if (ligne == "ok" || ligne.startsWith("error")) { if (enAttente > 0) enAttente--; }
      if (ligne.startsWith("error")) Serial.println("FluidNC : " + ligne);
      ligne = "";
    } else if (c != '\r') ligne += c;
  }
}

void setup() {
  Serial.begin(115200);
  Fnc.begin(115200, SERIAL_8N1, 16, 17);         // RX=16, TX=17
  pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT);
  for (int p : PIN_AXE) pinMode(p, INPUT_PULLUP);
  for (int p : PIN_PAS) pinMode(p, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_A), surA, RISING);
  Serial.println("Pont MPG -> FluidNC pret");
}

void loop() {
  lireReponses();
  uint32_t t = millis();
  if (t - dernierEnvoi < PERIODE_MS) return;

  noInterrupts(); int32_t n = compteur; compteur = 0; interrupts();
  int axe = lireSelecteur(PIN_AXE, 4), pas = lireSelecteur(PIN_PAS, 3);

  if (n != 0 && axe >= 0 && pas >= 0 && enAttente < MAX_EN_ATTENTE) {
    float d = n * PAS_MM[pas];
    float avance = fabsf(d) / (PERIODE_MS / 60000.0f) * 1.1f;  // finir le pas en ~1 période
    if (avance > AVANCE_MAX) avance = AVANCE_MAX;
    if (avance < 10) avance = 10;
    char cmd[64];
    snprintf(cmd, sizeof cmd, "$J=G91 G21 %c%.3f F%.0f\n", NOM_AXE[axe], d, avance);
    Fnc.print(cmd);
    enAttente++;
    enMouvement = true; dernierMouvement = t; dernierEnvoi = t;
  } else if (n != 0 && enAttente >= MAX_EN_ATTENTE) {
    noInterrupts(); compteur += n; interrupts();  // garder les crans pour plus tard
  }

  // volant lâché (ou axe sur OFF) : annuler le jog en cours pour arrêter net
  if (enMouvement && (axe < 0 || t - dernierMouvement > 250)) {
    Fnc.write(0x85);                             // Jog Cancel (commande temps réel)
    enMouvement = false; enAttente = 0;
  }
}

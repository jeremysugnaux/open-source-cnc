// Pendant FluidNC sans écran : volant MPG 60 mm + 2 boutons (axe, pas) + 6 LED (rév. 0, non testé, 9 déc. 2026)
// ESP32 DevKit (WROOM-32) dans le boîtier ; liaison UART vers le port RJ12 de la PiBot V5.88
// (section uart1 + uart_channel1 du config.yaml, 115 200 bauds). IDE Arduino, aucune bibliothèque.
//
// Câblage :
//   volant A / B   -> GPIO 34 / 35 : pull-up 4,7 k vers 3,3 V + diode BAT85 (cathode côté volant)
//                     volant alimenté en 5 V (sortie du module buck)
//   bouton AXE     -> GPIO 25 vers GND        bouton PAS -> GPIO 26 vers GND
//   LED X / Y / Z  -> GPIO 18 / 19 / 21 (+ 330 Ω vers GND)
//   LED 0,01 / 0,1 / 1 mm -> GPIO 22 / 23 / 27 (+ 330 Ω vers GND)
//   UART : TX GPIO 17 -> RX PiBot ; RX GPIO 16 <- TX PiBot ; GND commun
//
// Utilisation : AXE fait X -> Y -> Z -> (aucun, volant inactif) -> X ...
//               PAS fait 0,01 -> 0,1 -> 1 mm par cran.
//               Appui long (> 1 s) sur AXE : met l'axe choisi à zéro (G10 L20 P0).
//               Appui long sur PAS : pause / reprise (! puis ~).

#include <Arduino.h>

const int PIN_A = 34, PIN_B = 35, PIN_BTN_AXE = 25, PIN_BTN_PAS = 26;
const int LED_AXE[3] = {18, 19, 21}, LED_PAS[3] = {22, 23, 27};
const char NOM_AXE[3] = {'X', 'Y', 'Z'};
const float PAS_MM[3] = {0.01f, 0.1f, 1.0f};
const float AVANCE_MAX = 3000.0f;   // mm/min, rester sous le max_rate de la machine
const uint32_t PERIODE_MS = 50;
const int MAX_EN_ATTENTE = 2;

HardwareSerial Fnc(2);
volatile int32_t compteur = 0;
int axe = 0, pas = 0, enAttente = 0;   // axe = 3 : volant inactif
bool enPause = false, enMouvement = false;
uint32_t dernierEnvoi = 0, dernierMouvement = 0;
String ligne;

void IRAM_ATTR surA() { if (digitalRead(PIN_B)) compteur--; else compteur++; }

struct Bouton {
  int pin; bool etat = HIGH; uint32_t t0 = 0; bool longFait = false;
  // renvoie 1 = appui court (au relâchement), 2 = appui long (après 1 s), 0 = rien
  int lire() {
    bool e = digitalRead(pin);
    uint32_t t = millis();
    if (e != etat && t - t0 > 30) {
      etat = e; t0 = t;
      if (e == LOW) { longFait = false; return 0; }
      if (!longFait) return 1;
    }
    if (etat == LOW && !longFait && t - t0 > 1000) { longFait = true; return 2; }
    return 0;
  }
};
Bouton bAxe{PIN_BTN_AXE}, bPas{PIN_BTN_PAS};

void afficher() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_AXE[i], i == axe);
    digitalWrite(LED_PAS[i], i == pas);
  }
}

void lireReponses() {
  while (Fnc.available()) {
    char c = Fnc.read();
    if (c == '\n') {
      ligne.trim();
      if ((ligne == "ok" || ligne.startsWith("error")) && enAttente > 0) enAttente--;
      if (ligne.startsWith("error") || ligne.startsWith("ALARM")) Serial.println("FluidNC : " + ligne);
      ligne = "";
    } else if (c != '\r') ligne += c;
  }
}

void setup() {
  Serial.begin(115200);
  Fnc.begin(115200, SERIAL_8N1, 16, 17);
  pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT);
  pinMode(PIN_BTN_AXE, INPUT_PULLUP); pinMode(PIN_BTN_PAS, INPUT_PULLUP);
  for (int i = 0; i < 3; i++) { pinMode(LED_AXE[i], OUTPUT); pinMode(LED_PAS[i], OUTPUT); }
  attachInterrupt(digitalPinToInterrupt(PIN_A), surA, RISING);
  afficher();
}

void loop() {
  lireReponses();

  int a = bAxe.lire(), p = bPas.lire();
  if (a == 1) { axe = (axe + 1) % 4; afficher(); }
  if (a == 2 && axe < 3) { Fnc.printf("G10 L20 P0 %c0\n", NOM_AXE[axe]); enAttente++; }
  if (p == 1) { pas = (pas + 1) % 3; afficher(); }
  if (p == 2) { Fnc.write(enPause ? '~' : '!'); enPause = !enPause; }

  uint32_t t = millis();
  if (t - dernierEnvoi < PERIODE_MS) return;
  noInterrupts(); int32_t n = compteur; compteur = 0; interrupts();

  if (n != 0 && axe < 3 && enAttente < MAX_EN_ATTENTE) {
    float d = n * PAS_MM[pas];
    float f = fabsf(d) / (PERIODE_MS / 60000.0f) * 1.1f;
    f = constrain(f, 10.0f, AVANCE_MAX);
    Fnc.printf("$J=G91 G21 %c%.3f F%.0f\n", NOM_AXE[axe], d, f);
    enAttente++;
    enMouvement = true; dernierMouvement = t; dernierEnvoi = t;
  } else if (n != 0 && axe < 3) {
    noInterrupts(); compteur += n; interrupts();   // garder les crans, FluidNC est occupé
  }
  if (enMouvement && (axe == 3 || t - dernierMouvement > 250)) {
    Fnc.write(0x85);                               // Jog Cancel : arrêt net quand on lâche le volant
    enMouvement = false; enAttente = 0;
  }
}

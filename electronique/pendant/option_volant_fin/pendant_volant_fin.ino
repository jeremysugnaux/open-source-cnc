// Pendant FluidNC « volant fin » (rév. A, 26 déc. 2026, NON TESTÉ) :
// volant MPG 60 mm + 4 boutons (AXE, PAS, ZÉRO, PAUSE) + 7 LED (X Y Z A, 0,01 0,1 1).
// Carte : pcb/ (ESP32-S3-WROOM-1, assemblée par JLCPCB). Liaison UART vers le port RJ12 de la PiBot V5.88
// (prise RJ12 = UART2 de la PiBot : sections uart2 + uart_channel2 du config.yaml, 1 000 000 bauds,
//  voir ../firmware/config_fluidnc_pendant.yaml, mis à jour le 26 déc. d'après le wiki PiBot).
//
// IDE Arduino 2 + paquet « esp32 » d'Espressif (3.x). Carte : « ESP32S3 Dev Module ».
//   Outils > USB CDC On Boot : Enabled   (les messages de test sortent sur l'USB-C)
//   Outils > Flash Size : 8MB
// Brancher l'USB-C, choisir le port, Téléverser. Si le port n'apparaît pas : maintenir BOOT, appuyer RESET, lâcher BOOT.
//
// Broches (fixées par le PCB) :
//   volant A / B   -> GPIO4 / GPIO5 (diode B5819W + pull-up 4k7 vers 3,3 V : le volant est alimenté en 5 V)
//   UART           -> TX GPIO17 (vers RX PiBot), RX GPIO18 (depuis TX PiBot)
//   boutons        -> AXE GPIO6, PAS GPIO11, ZÉRO GPIO15, PAUSE GPIO16 (vers 0 V, pull-up interne)
//   LED (1 = allumée) -> X GPIO8, Y GPIO9, Z GPIO10, A GPIO7, 0,01 GPIO12, 0,1 GPIO13, 1 GPIO14
//
// Utilisation :
//   AXE (court)  : ARRÊT -> X -> Y -> Z -> (A) -> ARRÊT ...   AXE (long, 1 s) : ARRÊT tout de suite
//                  ARRÊT = aucune LED d'axe : le volant ne fait rien (sécurité quand on pose le pendant)
//   PAS (court)  : 0,01 -> 0,1 -> 1 mm par cran
//   ZÉRO (long, 1 s) : met l'axe choisi à zéro (G10 L20 P0 X0)
//   PAUSE (court) : pause / reprise (! puis ~)
// Signalisation :
//   les 3 LED de pas clignotent ensemble : FluidNC ne répond pas (câble, config uart2, vitesse, TX/RX inversés, alimentation)
//   les 4 LED d'axe clignotent vite      : ALARME (faire $X ou un homing depuis l'interface)
//   la LED de l'axe choisi clignote lent : machine en pause (Hold)

#include <Arduino.h>

const int PIN_A = 4, PIN_B = 5, PIN_TX = 17, PIN_RX = 18;
const uint32_t FNC_BAUD = 1000000;   // = baud de uart2 dans le config.yaml de la PiBot (prise RJ12)
const int PIN_AXE = 6, PIN_PAS = 11, PIN_ZERO = 15, PIN_PAUSE = 16;
const int LED_AXE[4] = {8, 9, 10, 7};
const int LED_PAS[3] = {12, 13, 14};
const char NOM_AXE[4] = {'X', 'Y', 'Z', 'A'};
const int NB_AXES = 3;              // mettre 4 si la machine a un axe A
const float PAS_MM[3] = {0.01f, 0.1f, 1.0f};
const float AVANCE_MAX = 3000.0f;   // mm/min, rester sous le max_rate de la machine
const uint32_t PERIODE_MS = 50;
const int MAX_EN_ATTENTE = 2;

HardwareSerial Fnc(1);
volatile int32_t compteur = 0;
int axe = -1, pas = 0, enAttente = 0;   // axe = -1 : ARRÊT
bool enMouvement = false;
uint32_t dernierEnvoi = 0, dernierMouvement = 0, derniereReponse = 0, dernierEtat = 0;
char etat = '?';                        // 'I' Idle/Jog/Run, 'H' Hold, 'A' Alarm, '?' inconnu
String ligne;

void IRAM_ATTR surA() { if (digitalRead(PIN_B)) compteur--; else compteur++; }

struct Bouton {
  int pin; uint32_t tLong; bool etat = HIGH; uint32_t t0 = 0; bool longFait = false;
  Bouton(int p, uint32_t tl) : pin(p), tLong(tl) {}
  // 1 = appui court (au relâchement), 2 = appui long (après tLong ms), 0 = rien
  int lire() {
    bool e = digitalRead(pin); uint32_t t = millis();
    if (e != etat && t - t0 > 30) {
      etat = e; t0 = t;
      if (e == LOW) { longFait = false; return 0; }
      if (!longFait) return 1;
    }
    if (etat == LOW && !longFait && t - t0 > tLong) { longFait = true; return 2; }
    return 0;
  }
};
Bouton bAxe(PIN_AXE, 1000), bPas(PIN_PAS, 1000), bZero(PIN_ZERO, 1000), bPause(PIN_PAUSE, 1000);

void lireReponses() {
  while (Fnc.available()) {
    char c = Fnc.read();
    if (c == '\n') {
      ligne.trim();
      if (ligne.length()) derniereReponse = millis();
      if ((ligne == "ok" || ligne.startsWith("error")) && enAttente > 0) enAttente--;
      if (ligne.startsWith("<")) {                 // rapport d'état : <Idle|MPos:...>
        if (ligne.startsWith("<Alarm")) etat = 'A';
        else if (ligne.startsWith("<Hold") || ligne.startsWith("<Door")) etat = 'H';
        else etat = 'I';
      }
      if (ligne.startsWith("ALARM")) etat = 'A';
      if (ligne.startsWith("error") || ligne.startsWith("ALARM")) Serial.println("FluidNC : " + ligne);
      ligne = "";
    } else if (c != '\r') ligne += c;
  }
}

void leds() {
  uint32_t t = millis();
  bool lent = (t / 500) % 2, vite = (t / 120) % 2;
  bool muet = (t - derniereReponse > 2000);
  for (int i = 0; i < 4; i++) {
    bool on = (i == axe);
    if (etat == 'A' && !muet) on = vite && i < NB_AXES;
    else if (etat == 'H' && !muet && (i == axe || (axe < 0 && i < NB_AXES))) on = lent;
    digitalWrite(LED_AXE[i], on);
  }
  for (int i = 0; i < 3; i++) digitalWrite(LED_PAS[i], muet ? lent : (i == pas));
}

void stopJog() {
  if (enMouvement) { Fnc.write(0x85); enMouvement = false; enAttente = 0; }   // Jog Cancel
  noInterrupts(); compteur = 0; interrupts();
}

void setup() {
  Serial.begin(115200);
  Fnc.begin(FNC_BAUD, SERIAL_8N1, PIN_RX, PIN_TX);
  pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT);          // pull-up 4k7 sur la carte
  pinMode(PIN_AXE, INPUT_PULLUP); pinMode(PIN_PAS, INPUT_PULLUP);
  pinMode(PIN_ZERO, INPUT_PULLUP); pinMode(PIN_PAUSE, INPUT_PULLUP);
  for (int i = 0; i < 4; i++) pinMode(LED_AXE[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(LED_PAS[i], OUTPUT);
  // test des LED au démarrage
  for (int i = 0; i < 4; i++) { digitalWrite(LED_AXE[i], HIGH); delay(120); digitalWrite(LED_AXE[i], LOW); }
  for (int i = 0; i < 3; i++) { digitalWrite(LED_PAS[i], HIGH); delay(120); digitalWrite(LED_PAS[i], LOW); }
  attachInterrupt(digitalPinToInterrupt(PIN_A), surA, RISING);
  Serial.println("Pendant volant fin prêt");
}

void loop() {
  lireReponses();
  leds();
  uint32_t t = millis();

  if (t - dernierEtat > 500) { Fnc.write('?'); dernierEtat = t; }   // demande d'état (temps réel)

  int ba = bAxe.lire();
  if (ba == 1) { stopJog(); axe = (axe + 1 >= NB_AXES) ? -1 : axe + 1; }
  if (ba == 2) { stopJog(); axe = -1; }
  if (bPas.lire() == 1) { stopJog(); pas = (pas + 1) % 3; }
  if (bZero.lire() == 2 && axe >= 0) { Fnc.printf("G10 L20 P0 %c0\n", NOM_AXE[axe]); enAttente++; }
  if (bPause.lire() == 1) Fnc.write(etat == 'H' ? '~' : '!');

  if (t - dernierEnvoi < PERIODE_MS) return;
  noInterrupts(); int32_t n = compteur; compteur = 0; interrupts();

  if (axe < 0) n = 0;                            // ARRÊT : on jette les crans
  if (n != 0 && enAttente < MAX_EN_ATTENTE) {
    float d = n * PAS_MM[pas];
    float f = fabsf(d) / (PERIODE_MS / 60000.0f) * 1.1f;
    f = constrain(f, 10.0f, AVANCE_MAX);
    Fnc.printf("$J=G91 G21 %c%.3f F%.0f\n", NOM_AXE[axe], d, f);
    enAttente++;
    enMouvement = true; dernierMouvement = t; dernierEnvoi = t;
  } else if (n != 0) {
    noInterrupts(); compteur += n; interrupts();   // garder les crans, FluidNC est occupé
  }
  if (enMouvement && t - dernierMouvement > 250) {
    Fnc.write(0x85);                               // Jog Cancel : arrêt net quand on lâche le volant
    enMouvement = false; enAttente = 0;
  }
}

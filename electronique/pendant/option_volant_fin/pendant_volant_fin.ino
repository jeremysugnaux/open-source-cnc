// Pendant FluidNC « volant fin » (rév. C, 26 déc. 2026, NON TESTÉ sur le matériel) :
// volant MPG 60 mm + sélecteur d'axe rotatif (ARRÊT X Y Z A ARRÊT) + 3 boutons (PAS, ZÉRO, PAUSE) + 3 LED de pas.
// Carte : pcb/ (assemblée par JLCPCB) + Waveshare ESP32-S3-Zero-M enfichée dessous.
// Liaison par la prise RJ12 de la PiBot V5.88 : 5 V, 0 V, TX, RX (UART2 de la PiBot : sections uart2 + uart_channel2
// du config.yaml, 1 000 000 bauds, voir ../firmware/config_fluidnc_pendant.yaml).
//
// IDE Arduino 2 + paquet « esp32 » d'Espressif (compilé le 26 déc. avec la 2.0.9 : 58 % de la flash, mise à jour Wi-Fi comprise). Carte : « ESP32S3 Dev Module ».
//   Outils > USB CDC On Boot : Enabled   (les messages de test sortent sur l'USB-C de la carte Zero)
//   Outils > Flash Size : 4MB            (ESP32-S3-Zero-M : 4 Mo de flash)
// Brancher l'USB-C de la carte Zero, choisir le port, Téléverser.
// Si le port n'apparaît pas : maintenir BOOT de la carte Zero, brancher l'USB, lâcher BOOT.
//
// Broches (fixées par le PCB, barrettes J4/J5) :
//   UART           -> TX GPIO1 (vers RX PiBot), RX GPIO2 (depuis TX PiBot)
//   volant A / B   -> GPIO3 / GPIO4 (diode B5819W + pull-up 4k7 vers 3,3 V : le volant est alimenté en 5 V)
//   sélecteur      -> X GPIO8, Y GPIO9, Z GPIO10, A GPIO11 (vers 0 V, pull-up interne ; aucune = ARRÊT)
//   boutons        -> PAS GPIO6, ZÉRO GPIO7, PAUSE GPIO5 (vers 0 V, pull-up interne)
//   LED (1 = allumée) -> 0,01 GPIO12, 0,1 GPIO13, 1 GPIO44
//
// Utilisation :
//   SÉLECTEUR    : ARRÊT (le volant ne fait rien, sécurité quand on pose le pendant) / X / Y / Z / A
//   PAS (court)  : 0,01 -> 0,1 -> 1 mm par cran
//   ZÉRO (long, 1 s) : met l'axe choisi à zéro (G10 L20 P0 X0) ; ne fait rien sur ARRÊT
//   PAUSE (court) : pause / reprise (! puis ~)
// MISE À JOUR PAR WI-FI (la carte Zero est sous la face, son USB-C n'est pas accessible une fois monté) :
//   1. Débrancher le pendant, MAINTENIR PAUSE, le rebrancher : les 3 LED clignotent ensemble = mode mise à jour
//      (le volant et les boutons ne font plus rien).
//   2. Avec le PC ou le téléphone, se connecter au Wi-Fi « Pendant-CNC » (mot de passe MDP_MAJ ci-dessous).
//   3a. Navigateur : http://192.168.4.1/update , choisir le fichier .bin
//       (IDE Arduino : Croquis > Exporter les binaires compilés, prendre pendant_volant_fin.ino.bin), « Update ».
//   3b. Ou IDE Arduino : Outils > Port > port réseau « pendant-cnc », puis Téléverser (même mot de passe).
//   Le pendant redémarre tout seul avec le nouveau programme. Débrancher/rebrancher pour sortir sans mettre à jour.
//   La toute première fois, charger le programme par l'USB-C AVANT de monter la carte Zero.
//   Outils > Partition Scheme : « Default 4MB with spiffs » (garde la place pour la mise à jour).
// Signalisation (sur les 3 LED de pas) :
//   chenillard lent        : FluidNC ne répond pas (câble, config uart2, vitesse, TX/RX inversés, alimentation)
//   les 3 clignotent vite  : ALARME (faire $X ou un homing depuis l'interface)
//   la LED du pas clignote : machine en pause (Hold)

#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <HTTPUpdateServer.h>
#include <ArduinoOTA.h>

const int PIN_A = 3, PIN_B = 4, PIN_TX = 1, PIN_RX = 2;
const uint32_t FNC_BAUD = 1000000;   // = baud de uart2 dans le config.yaml de la PiBot (prise RJ12)
const int PIN_PAS = 6, PIN_ZERO = 7, PIN_PAUSE = 5;
const int SEL[4] = {8, 9, 10, 11};       // positions X, Y, Z, A du sélecteur
const int LED_PAS[3] = {12, 13, 44};
const char NOM_AXE[4] = {'X', 'Y', 'Z', 'A'};
const int NB_AXES = 3;              // mettre 4 si la machine a un axe A
const float PAS_MM[3] = {0.01f, 0.1f, 1.0f};
const float AVANCE_MAX = 3000.0f;   // mm/min, rester sous le max_rate de la machine
const uint32_t PERIODE_MS = 50;
const char *SSID_MAJ = "Pendant-CNC";
const char *MDP_MAJ = "pendant-cnc";   // 8 caractères minimum ; à changer si on veut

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
Bouton bPas(PIN_PAS, 1000), bZero(PIN_ZERO, 1000), bPause(PIN_PAUSE, 1000);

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

int lireSelecteur() {                     // -1 = ARRÊT ; filtré : 3 lectures identiques espacées de 10 ms
  static int stable = -1, dernier = -1; static uint8_t n = 0; static uint32_t t0 = 0;
  if (millis() - t0 < 10) return stable;
  t0 = millis();
  int lu = -1;
  for (int i = 0; i < 4; i++) if (digitalRead(SEL[i]) == LOW) lu = i;
  if (lu >= NB_AXES) lu = -1;               // position A sans axe A : ARRÊT
  if (lu == dernier) { if (n < 3) n++; } else { dernier = lu; n = 0; }
  if (n >= 3) stable = lu;
  return stable;
}

void leds() {
  uint32_t t = millis();
  bool lent = (t / 500) % 2, vite = (t / 120) % 2;
  bool muet = (t - derniereReponse > 2000);
  for (int i = 0; i < 3; i++) {
    bool on = (i == pas);
    if (muet) on = ((t / 300) % 3) == (uint32_t)i;
    else if (etat == 'A') on = vite;
    else if (etat == 'H' && i == pas) on = lent;
    digitalWrite(LED_PAS[i], on);
  }
}

void stopJog() {
  if (enMouvement) { Fnc.write(0x85); enMouvement = false; enAttente = 0; }   // Jog Cancel
  noInterrupts(); compteur = 0; interrupts();
}

// Mode mise à jour par Wi-Fi (PAUSE maintenu au démarrage) : point d'accès + page /update + ArduinoOTA. Ne revient pas.
void modeMiseAJour() {
  Serial.println("Mode mise a jour Wi-Fi : reseau Pendant-CNC, http://192.168.4.1/update");
  WiFi.mode(WIFI_AP);
  WiFi.softAP(SSID_MAJ, MDP_MAJ);
  static WebServer web(80);
  static HTTPUpdateServer maj;
  maj.setup(&web, "/update", "admin", MDP_MAJ);
  web.on("/", []() { web.send(200, "text/html; charset=utf-8",
    "<h2>Pendant CNC</h2><p><a href='/update'>Mettre à jour le programme</a> (utilisateur admin)</p>"); });
  web.begin();
  ArduinoOTA.setHostname("pendant-cnc");
  ArduinoOTA.setPassword(MDP_MAJ);
  ArduinoOTA.begin();
  for (;;) {
    web.handleClient();
    ArduinoOTA.handle();
    bool on = (millis() / 250) % 2;
    for (int i = 0; i < 3; i++) digitalWrite(LED_PAS[i], on);
    delay(2);
  }
}

void setup() {
  Serial.begin(115200);
  Fnc.begin(FNC_BAUD, SERIAL_8N1, PIN_RX, PIN_TX);
  pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT);          // pull-up 4k7 sur la carte
  pinMode(PIN_PAS, INPUT_PULLUP);
  for (int i = 0; i < 4; i++) pinMode(SEL[i], INPUT_PULLUP);
  pinMode(PIN_ZERO, INPUT_PULLUP); pinMode(PIN_PAUSE, INPUT_PULLUP);
  for (int i = 0; i < 3; i++) pinMode(LED_PAS[i], OUTPUT);
  // test des LED au démarrage
  for (int i = 0; i < 3; i++) { digitalWrite(LED_PAS[i], HIGH); delay(120); digitalWrite(LED_PAS[i], LOW); }
  delay(50);
  if (digitalRead(PIN_PAUSE) == LOW) modeMiseAJour();     // PAUSE maintenu au démarrage
  attachInterrupt(digitalPinToInterrupt(PIN_A), surA, RISING);
  Serial.println("Pendant volant fin prêt");
}

void loop() {
  lireReponses();
  leds();
  uint32_t t = millis();

  if (t - dernierEtat > 500) { Fnc.write('?'); dernierEtat = t; }   // demande d'état (temps réel)

  int s = lireSelecteur();
  if (s != axe) { stopJog(); axe = s; }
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

// Pendant FluidNC sans écran : volant MPG 60 mm + sélecteur d'axe + sélecteur de pas + bouton ZÉRO
// (rév. B, 9 déc. 2026, non testé). Carte : pcb/ (ESP32-DevKitC V4 38 broches).
// Liaison UART vers le port RJ12 de la PiBot V5.88 (section uart1 + uart_channel1 du config.yaml, 115 200 bauds).
// IDE Arduino, carte « ESP32 Dev Module », aucune bibliothèque.
//
// Câblage (borniers de la carte) :
//   J2 volant A / B      -> GPIO 34 / 35 (BAT43 + pull-up 4k7 vers 3,3 V sur la carte), volant en 5 V
//   J3 sélecteur AXE     : X -> GPIO18, Y -> GPIO19, Z -> GPIO21, A -> GPIO22, commun -> 0V
//                          une position libre du sélecteur (non câblée) = ARRÊT : volant inactif
//   J4 sélecteur PAS     : 0,01 -> GPIO23, 0,1 -> GPIO27, 1 mm -> GPIO32, commun -> 0V
//   J6 bouton ZÉRO       -> GPIO25 / 0V ; bouton PAUSE (facultatif) -> GPIO26 / 0V
//      LED d'état        <- GPIO33 (330 Ω sur la carte), cathode -> 0V
//   J1 UART : TX GPIO17 -> RX PiBot ; RX GPIO16 <- TX PiBot ; 0V commun
//
// Utilisation :
//   sélecteur AXE sur ARRÊT : le volant ne fait rien (sécurité quand on pose le pendant)
//   ZÉRO maintenu 1 s : met l'axe choisi à zéro (G10 L20 P0 X0)  -- appui long pour éviter les erreurs
//   PAUSE (court) : pause / reprise (! puis ~)
//   LED : fixe = FluidNC répond (Idle/Jog/Run) ; clignote lent = Hold (pause) ;
//         clignote vite = Alarm ; éteinte = pas de réponse (câble, config uart1)

#include <Arduino.h>

const int PIN_A = 34, PIN_B = 35, PIN_ZERO = 25, PIN_PAUSE = 26, PIN_LED = 33;
const int SEL_AXE[4] = {18, 19, 21, 22};
const int SEL_PAS[3] = {23, 27, 32};
const char NOM_AXE[4] = {'X', 'Y', 'Z', 'A'};
const float PAS_MM[3] = {0.01f, 0.1f, 1.0f};
const float AVANCE_MAX = 3000.0f;   // mm/min, rester sous le max_rate de la machine
const uint32_t PERIODE_MS = 50;
const int MAX_EN_ATTENTE = 2;

HardwareSerial Fnc(2);
volatile int32_t compteur = 0;
int axe = -1, pas = 0, enAttente = 0;   // axe = -1 : ARRÊT
bool enMouvement = false;
uint32_t dernierEnvoi = 0, dernierMouvement = 0, derniereReponse = 0, dernierEtat = 0;
char etat = '?';                        // 'I' Idle/Jog/Run, 'H' Hold, 'A' Alarm, '?' inconnu
String ligne;

void IRAM_ATTR surA() { if (digitalRead(PIN_B)) compteur--; else compteur++; }

// position d'un sélecteur : indice de la broche à 0 V, -1 si aucune ; filtrée (stable 60 ms)
struct Selecteur {
  const int *pins; int n; int lu = -2, stable = -1; uint32_t t0 = 0;
  Selecteur(const int *p, int nb) : pins(p), n(nb) {}
  int lire() {
    int p = -1;
    for (int i = 0; i < n; i++) if (digitalRead(pins[i]) == LOW) { p = i; break; }
    if (p != lu) { lu = p; t0 = millis(); }
    else if (millis() - t0 > 60) stable = p;
    return stable;
  }
};
Selecteur sAxe(SEL_AXE, 4), sPas(SEL_PAS, 3);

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
Bouton bZero(PIN_ZERO, 1000), bPause(PIN_PAUSE, 1000);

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

void led() {
  uint32_t t = millis();
  bool on;
  if (t - derniereReponse > 2000) on = false;
  else if (etat == 'A') on = (t / 120) % 2;
  else if (etat == 'H') on = (t / 500) % 2;
  else on = true;
  digitalWrite(PIN_LED, on);
}

void setup() {
  Serial.begin(115200);
  Fnc.begin(115200, SERIAL_8N1, 16, 17);
  pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT);
  pinMode(PIN_ZERO, INPUT_PULLUP); pinMode(PIN_PAUSE, INPUT_PULLUP);
  for (int i = 0; i < 4; i++) pinMode(SEL_AXE[i], INPUT_PULLUP);
  for (int i = 0; i < 3; i++) pinMode(SEL_PAS[i], INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_A), surA, RISING);
}

void loop() {
  lireReponses();
  led();
  uint32_t t = millis();

  if (t - dernierEtat > 500) { Fnc.write('?'); dernierEtat = t; }   // demande d'état (temps réel)

  int a = sAxe.lire();
  if (a != axe) {                                // changement d'axe : on arrête tout jog en cours
    if (enMouvement) { Fnc.write(0x85); enMouvement = false; enAttente = 0; }
    noInterrupts(); compteur = 0; interrupts();
    axe = a;
  }
  int p = sPas.lire();
  if (p >= 0) pas = p;                           // entre deux crans : garder le dernier pas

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

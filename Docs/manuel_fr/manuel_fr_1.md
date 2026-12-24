<!-- page 1 -->
<div class="titre">CNC 900x700<br>Manuel de montage mécanique</div>
<div class="soustitre"><b>Version 2.1 — décembre 2026</b><br>Conçue par <b>Teys Cocset</b><br><a href="https://www.youtube.com/@teyscocset">Teys Cocset - YouTube</a><br><i>Traduction française non officielle, faite le 24 décembre 2026 à partir du manuel anglais « CNC Assembly Manual - V1.0.pdf »</i></div>

![](fig_00.png){w=80}

<div class="alerte"><div class="alerte-titre">AVERTISSEMENT IMPORTANT</div><div class="alerte-corps">
<p>Ce produit se compose uniquement de documentation numérique pour la conception et le montage mécaniques d'une machine CNC à construire soi-même.</p>
<p><b>Ce n'est ni une machine CNC, ni un kit de construction, ni un produit prêt à l'emploi.</b> Aucun composant physique, électrique, électronique, de commande ou de sécurité n'est fourni.</p>
<p>L'acheteur est seul responsable de l'approvisionnement et du contrôle de tous les composants, du montage correct de la structure mécanique, de la conception et de l'intégration des systèmes électriques et de commande, de la mise en place de dispositifs de sécurité adaptés, de l'évaluation des risques et de la conformité de la machine terminée à toutes les réglementations applicables.</p>
<p>Construire et utiliser une machine CNC comporte des risques graves : choc électrique, incendie, mouvement inattendu, happement, écrasement, projection d'outils, de matière ou de débris. Le montage et la mise en service ne doivent être entrepris que par des personnes ayant les connaissances techniques et l'expérience nécessaires.</p>
<p><b>Ne pas monter, alimenter ni utiliser la machine avant d'avoir lu toutes les informations de sécurité et de responsabilité contenues dans ce manuel. Si vous n'êtes pas un constructeur de CNC expérimenté ou un professionnel qualifié, ne montez pas, n'alimentez pas et n'utilisez pas la machine sans l'aide d'une personne ayant les compétences mécaniques, électriques et de sécurité nécessaires.</b></p>
</div></div>

<!-- page 2 -->
# INFORMATIONS IMPORTANTES SUR LA SÉCURITÉ ET LA RESPONSABILITÉ
Ce produit est un dossier numérique de conception mécanique destiné à aider des utilisateurs expérimentés à se procurer les composants et à monter la structure mécanique d'une machine CNC à construire soi-même.

Ce n'est ni une machine CNC, ni un kit de construction, ni un produit prêt à l'emploi, ni une certification de la machine terminée.

Le dossier ne contient aucun composant physique. Il ne fournit pas non plus de conception complète des systèmes électriques, électroniques, de commande, de puissance ou de sécurité.

### Responsabilités de l'acheteur
L'acheteur et/ou le constructeur est seul responsable de :
- Vérifier les dimensions, les caractéristiques, la qualité et la compatibilité de tous les composants achetés.
- S'assurer de l'exactitude et de la bonne fabrication des pièces sur mesure.
- Monter, aligner, fixer et tester correctement la structure mécanique.
- Choisir, concevoir et installer tous les systèmes électriques, électroniques et de commande.
- Installer des protections, capotages, arrêts d'urgence, fins de course et autres dispositifs de sécurité adaptés.
- Réaliser une évaluation complète des risques avant la mise en service.
- S'assurer que la machine terminée respecte toutes les lois, normes et réglementations applicables.
- Utiliser et entretenir la machine en toute sécurité.

La nomenclature, les références fournisseurs et les liens d'achat sont donnés à titre d'information uniquement. Les produits, caractéristiques, prix et disponibilités peuvent changer. Toutes les informations doivent être vérifiées avant de commander.

### Avertissement de sécurité
Construire et utiliser une machine CNC comporte des risques graves, notamment, mais pas seulement :
- Choc électrique et incendie.
- Mouvement inattendu ou incontrôlé de la machine.
- Écrasement, coupure, happement et coincement.
- Rupture d'outil et projections à grande vitesse.
- Exposition à des copeaux tranchants, à des poussières et fumées nocives et au bruit.
- Dommages causés par un montage, une programmation ou une utilisation incorrects.

Ne jamais utiliser la machine terminée sans protections adaptées, sans système d'arrêt d'urgence fonctionnel et sans protection électrique correctement conçue.

### Expérience requise
Cette documentation s'adresse à des utilisateurs ayant des connaissances et une expérience mécaniques suffisantes.

Si vous n'êtes pas un constructeur de CNC expérimenté ou un professionnel qualifié, ne montez pas, n'alimentez pas et n'utilisez pas la machine sans l'aide d'une personne ayant les compétences mécaniques, électriques et de sécurité nécessaires.

### Limitation de responsabilité
L'auteur ne fabrique pas, ne fournit pas, ne monte pas, ne contrôle pas, ne met pas en service et ne certifie pas la machine terminée. L'auteur n'a aucun contrôle sur les composants choisis, leur qualité, les modifications apportées à la conception, la qualité du montage ou les conditions d'utilisation de la machine.

L'auteur ne peut donc pas garantir les performances, la fiabilité ou la sécurité d'une machine construite à l'aide de cette documentation.

Rien dans cet avis n'exclut ni ne limite une responsabilité qui ne peut légalement être exclue ou limitée selon le droit applicable.

En utilisant cette documentation, l'acheteur reconnaît les risques liés à la construction d'une machine CNC et accepte la responsabilité de la construction, de l'intégration, des essais, de la conformité, de l'utilisation et de l'entretien de la machine terminée.

<!-- toc 3 7 -->

<!-- page 8 -->
# 1. INTRODUCTION
## 1.1 À propos de ce projet
Cette machine CNC est une version actualisée de la machine d'origine que j'ai conçue et construite en septembre 2025. La conception a depuis été affinée pour améliorer le montage, la fiabilité et la cohérence mécanique d'ensemble.

Dès le départ, la machine a été développée autour d'objectifs de conception clairs :
- Utiliser au maximum des composants mécaniques standard, faciles à trouver.
- Garder une conception simple, logique et facile à comprendre.
- Obtenir des capacités d'usinage utiles tout en maîtrisant le coût global.
- Rendre le fonctionnement mécanique de la machine bien visible et compréhensible.
- Donner l'impression d'assembler un jeu de construction complexe, une sorte de LEGO pour adultes.
- Obtenir non seulement une machine utile, mais aussi un bel objet que son constructeur peut comprendre, entretenir et dont il peut être fier.

Le choix d'une **longueur maximale de profilé de 900 mm** est lui aussi délibéré. En gardant les dimensions principales de la structure sous un mètre, les composants sont plus faciles et plus économiques à expédier par avion, car les frais de transport augmentent généralement beaucoup au-delà de ce seuil.

Plutôt que de fournir un kit physique, cette documentation donne les informations nécessaires pour se procurer et monter les pièces mécaniques de la machine. Le dossier comprend :
- Les fichiers de conception mécanique (format STEP).
- Une nomenclature mécanique détaillée (sous forme de lien d'achat JLCMC).
- Des informations de commande pour certains composants.
- Des instructions détaillées de montage mécanique.

La nomenclature fournie a été préparée pour faciliter la commande des composants mécaniques standard chez **JLCMC** et des composants usinés sur mesure chez **JLCCNC**.

Ces fournisseurs ont servi de référence pour rendre le projet plus facile à reproduire. Les constructeurs restent toutefois libres de fabriquer eux-mêmes les pièces sur mesure ou d'acheter n'importe quel composant ailleurs, à condition de vérifier soigneusement ses dimensions, ses tolérances, sa matière et ses caractéristiques mécaniques.

Ce projet est conçu comme une base mécanique que des constructeurs expérimentés peuvent compléter avec leurs propres systèmes électriques, de commande et de sécurité, selon leurs besoins, leurs connaissances techniques et les réglementations locales applicables.

L'architecture de la machine est volontairement évolutive. Les constructeurs peuvent modifier la longueur des rails linéaires, des vis à billes, des profilés aluminium et des autres éléments de structure pour créer une machine aux dimensions et aux courses adaptées à leurs besoins.

Cependant, les plans, la nomenclature et les instructions de montage fournis correspondent précisément à la version 900 mm documentée. Toute modification de dimension peut affecter la compatibilité des composants, la rigidité, la précision, les vitesses critiques, le couple moteur nécessaire et les performances globales de la machine.

Les constructeurs qui modifient les dimensions d'origine doivent adapter les pièces associées, vérifier tous les jeux et toutes les limites de course, et s'assurer que la structure obtenue reste mécaniquement adaptée et sûre.

<!-- page 9 -->
## 1.2 Étendue de la documentation
Cette documentation couvre l'approvisionnement, le contrôle et le montage de la structure mécanique de la machine CNC présentée dans ce manuel.
### Ce que cette documentation ne contient pas
Ce dossier ne comprend pas :
- Les pièces physiques ou les outils.
- Les schémas de câblage électrique.
- Les armoires électriques ou systèmes de distribution de puissance.
- Les contrôleurs CNC, ordinateurs ou logiciels de commande.
- Les systèmes d'alimentation et de commande de la broche.
- La conception du circuit d'arrêt d'urgence.
- Les fins de course, verrouillages ou systèmes de commande de sécurité.
- Les systèmes d'aspiration des poussières.
- Les protections, capotages ou autres équipements de protection.
- La programmation CNC, la formation FAO ou les instructions d'utilisation.
- La certification ou l'homologation réglementaire de la machine terminée.

Toute information électrique, électronique, de commande ou de sécurité visible sur les photos, vidéos ou illustrations n'est donnée qu'à titre d'exemple de la machine d'origine. Elle ne doit pas être interprétée comme une conception complète, validée ou certifiée.

Le constructeur est responsable du choix et de l'intégration de tous les systèmes qui sortent du cadre mécanique de cette documentation, et doit s'assurer que la machine terminée est sûre et conforme à toutes les exigences applicables.
## 1.3 Compétences requises
Le montage mécanique a été conçu pour être aussi logique et compréhensible que possible. Construire une machine CNC reste cependant un projet technique qui demande du soin, de la patience et de l'expérience en mécanique.

Pour monter la structure mécanique documentée, le constructeur doit être capable de :
- Identifier les composants mécaniques et la visserie standard.
- Lire des plans techniques, des cotes et des vues d'assemblage.
- Utiliser correctement les outils à main courants.
- Utiliser des instruments de mesure tels qu'un pied à coulisse, une équerre et éventuellement un comparateur.
- Monter des rails linéaires, des patins, des vis à billes et des accouplements flexibles.
- Respecter les ordres de serrage et appliquer le couple approprié.
- Contrôler l'alignement, le parallélisme, la perpendicularité et les jeux mécaniques.
- Reconnaître un frottement anormal, un point dur, un jeu ou une interférence.
- Travailler avec méthode et vérifier chaque étape de montage avant de continuer.

Une expérience professionnelle de l'usinage n'est pas nécessaire pour monter la structure mécanique, mais une expérience préalable en construction mécanique, en machines CNC, en imprimantes 3D ou en systèmes de mouvement similaires est fortement recommandée.

Une machine mal montée ou mal alignée peut se déplacer de façon imprévisible, endommager des composants ou créer des risques graves pour la sécurité.

La conception et l'installation des systèmes électriques, électroniques, de commande et de sécurité exigent des connaissances spécialisées supplémentaires et sortent du cadre de cette documentation. Si le constructeur n'a pas l'expérience nécessaire, ces systèmes doivent être conçus, installés et contrôlés avec l'aide d'un professionnel qualifié.

<!-- page 10 -->
## 1.4 Présentation de la machine
La CNC documentée est une machine compacte à portique mobile, conçue pour combiner une surface de travail utile, de la rigidité mécanique, une construction simple et un coût de composants maîtrisé.

Son architecture à cadre ouvert rend le fonctionnement de chaque système mécanique facile à observer et à comprendre.

La machine est principalement destinée à l'usinage de l'aluminium, du bois et des plastiques, lorsqu'elle est équipée, réglée et utilisée correctement.

![Figure 1 — Vue générale de la machine CNC montée.](fig_01.png){w=82}

### Caractéristiques générales
| Caractéristique | Configuration documentée |
|---|---|
| Architecture de la machine | Portique mobile |
| Dimensions hors tout (sans les moteurs pas à pas) | 942,5 × 918 × 500 mm |
| Course d'usinage utile | 700 × 520 × 100 mm |
| Profilés principaux de la structure | Profilés aluminium 40 × 80 mm |
| Système de profilés | Standard métrique série 20 |
| Guidages linéaires des axes X et Y | Guidages linéaires taille 15 à profil standard |
{.spec}

<!-- page 11 -->
| Caractéristique (suite) | Configuration documentée |
|---|---|
| Guidages linéaires de l'axe Z | Guidages linéaires miniatures taille 15 |
| Vis à billes | Ø16 mm, pas de 5 mm |
| Broche | 2,2 kW, refroidie par air |
| Matières prévues | Aluminium, bois et plastiques |
{.spec}

Les dimensions extérieures indiquées ne comprennent pas les moteurs d'axes, les connecteurs des moteurs, les chaînes porte-câbles ni un éventuel capotage. Il faut donc prévoir de l'espace supplémentaire autour de la machine pour ces éléments, pour l'accès à l'entretien et pour une utilisation sûre.

![Figure 2 — Dimensions hors tout de la machine, sans les moteurs ni les connecteurs externes.](fig_02.png){w=100}

<!-- page 12 -->
### Système de mouvement
La machine utilise une architecture à portique mobile. Le portique se déplace le long des deux côtés du bâti, tandis que l'axe X déplace l'ensemble axe Z et broche sur la largeur de la machine.

L'axe Y est entraîné des deux côtés du bâti pour répartir la force d'entraînement sur le portique et réduire le risque de mise en travers. L'alignement et la synchronisation corrects des deux côtés sont essentiels.

Les axes X et Y utilisent des guidages linéaires taille 15 à profil standard, choisis pour leur capacité de charge et leur rigidité. L'axe Z, plus compact, utilise des guidages linéaires miniatures taille 15 afin de réduire la taille de l'ensemble mobile de la broche.

Tous les axes utilisent des vis à billes Ø16 mm au pas de 5 mm. Le même diamètre et le même pas sur toute la machine simplifient l'achat des composants, le montage, l'entretien et la configuration du mouvement.

### Zone de travail
![Figure 3 — Courses d'usinage utiles X, Y et Z dans la configuration documentée.](fig_03.png){w=82}

La configuration documentée offre une course d'usinage utile de :
- **Axe X : 700 mm**
- **Axe Y : 520 mm**
- **Axe Z : 100 mm**

Ces valeurs décrivent la course disponible des axes et ne doivent pas être automatiquement comprises comme les dimensions maximales possibles de la pièce à usiner.

Le volume d'usinage réel dépend de la longueur de l'outil, de l'épaisseur du plateau martyr, du système de bridage, de la position des fins de course et de l'accès nécessaire autour de la pièce.

> **Note du traducteur :** les axes X et Y sont inversés ici par rapport à la définition donnée page 19 (X = chariot de broche le long du portique, Y = déplacement du portique). Avec cette définition, la course est d'environ **520 mm en X** et **700 mm en Y** : les profilés du portique ne font que 731 mm de long.

<!-- page 13 -->
### Structure principale
Les principaux éléments de structure sont des profilés d'aluminium extrudé 40 × 80 mm, basés sur le standard métrique série 20.

Ces profilés standard offrent un bon équilibre entre rigidité, disponibilité, modularité et coût. Leurs rainures en T simplifient aussi le montage, le réglage et l'ajout ultérieur d'accessoires.

### Broche et utilisation prévue
La conception documentée est prévue pour recevoir une broche de 2,2 kW refroidie par air.

Correctement montée et réglée, la machine est destinée à usiner :
- L'acier.
- L'aluminium.
- Le bois et les matériaux à base de bois.
- Les plastiques techniques.
- Les matières non ferreuses et usinables similaires.

La capacité d'usinage réelle dépend de la qualité du montage, de l'alignement de la machine, du choix de la broche et des outils, des paramètres de coupe, du bridage, de la lubrification ou de l'aspiration, ainsi que des systèmes électriques et de commande choisis par le constructeur.

Cette documentation ne garantit aucune précision, répétabilité, vitesse d'enlèvement de matière ou qualité d'état de surface particulière.

<!-- page 14 -->
## 2.1 Outils nécessaires
La machine a été conçue pour être montée avec des outils à main courants. Un équipement de mesure spécialisé est recommandé pour obtenir la meilleure précision et la meilleure durée de vie mécanique, mais il n'est pas strictement indispensable pour terminer la construction.
### Outils de montage essentiels
- Jeu de clés Allen (six pans) métriques.
- Jeu de clés Torx métriques.
- Jeu de clés et de douilles métriques.
- Tournevis plats et cruciformes.
- Maillet en caoutchouc ou à embouts tendres.
- Pinces.
- Pince coupante.
- Pied à coulisse.
- Réglet ou mètre ruban.
- Équerre de mécanicien.
- Frein-filet démontable à résistance moyenne.
- Graisse adaptée aux guidages linéaires et aux vis à billes.

Les clés Allen à boule peuvent être utiles pour atteindre la visserie en biais, mais il faut utiliser des clés Allen normales pour le serrage final afin de réduire le risque d'abîmer les têtes de vis.
### Alignement de base ou de précision
La machine peut être montée et réglée à deux niveaux différents, selon les outils, l'expérience et les exigences de performance du constructeur.
#### Alignement de base
Une machine fonctionnelle peut être montée avec une équerre de mécanicien, un pied à coulisse, un réglet et des contrôles manuels soigneux.

À ce niveau, le constructeur peut :
- Vérifier que le bâti est d'équerre en mesurant ses diagonales.
- Positionner les guidages linéaires à l'aide de distances de référence constantes.
- Déplacer chaque axe à la main pour sentir les variations de résistance.
- Régler les vis à billes jusqu'à ce que les axes se déplacent en douceur, sans point dur évident.
- Rechercher un défaut d'alignement visible, un jeu excessif ou un frottement anormal.

Cette méthode peut suffire aux constructeurs qui n'ont pas besoin de la meilleure précision ou répétabilité possible.

Cependant, un alignement basé surtout sur des mesures simples et sur le ressenti mécanique est moins précis. De petits défauts d'alignement peuvent passer inaperçus, réduire la précision d'usinage et augmenter le frottement, le bruit et l'usure prématurée des guidages linéaires, des vis à billes, des roulements et des accouplements.
#### Alignement de précision
Pour obtenir les meilleurs résultats possibles, les outils suivants sont recommandés :
- Comparateur avec un support adapté.
- Équerre de précision.

<!-- page 15 -->
- Règle de précision vérifiée ou référence plane.
- Jeu de cales d'épaisseur.
- Clé dynamométrique pour faibles couples.

Ces outils permettent de mesurer des défauts d'alignement difficiles à détecter à l'œil ou au toucher. Ils sont particulièrement utiles pour régler les guidages linéaires, contrôler l'équerrage du portique, aligner les vis à billes et mesurer la perpendicularité de la broche.

Un réglage de précision est fortement recommandé si la machine doit servir à usiner de l'aluminium avec précision, des pièces à tolérances serrées ou des séries.
### Choisir la bonne méthode
Il n'est pas nécessaire que chaque constructeur atteigne un alignement de niveau métrologique. Le niveau de réglage approprié dépend de l'utilisation de la machine.

Un alignement de base soigneux peut donner une machine utile et fonctionnelle. Les constructeurs peuvent aussi commencer avec des outils simples et faire un réglage plus précis plus tard, si le besoin s'en fait sentir.

Quelle que soit la méthode choisie, aucun axe ne doit être serré, irrégulier ou difficile à déplacer. Un point dur persistant ou une résistance excessive ne doit jamais être ignoré : il indique un problème mécanique qui peut endommager les composants avec le temps.
### Outils électroportatifs (en option)
Une perceuse-visseuse sans fil ou un tournevis électrique peut être utilisé à faible couple pour accélérer la première mise en place de la visserie.

Le serrage final doit être fait à la main ou avec une clé dynamométrique correctement réglée. Un serrage excessif peut endommager les filetages, les profilés aluminium et les pièces usinées.

<!-- page 16 -->
## 2.2 Espace de travail nécessaire
La CNC doit être montée dans un espace propre, sec et bien éclairé, avec assez de place pour accéder à la machine de tous les côtés.

La machine documentée mesure environ **940 × 920 mm**, sans les moteurs, les connecteurs et les éléments de gestion des câbles. La surface de montage doit donc être plus grande que la machine elle-même.
### Surface de montage
Utiliser un établi ou une table rigide, stable et raisonnablement plane.

Une surface utile d'au moins **1 200 × 1 200 mm** environ est recommandée. Plus d'espace facilite le rangement des pièces et l'accès à la visserie autour du bâti.

La surface de montage n'a pas besoin d'être un marbre de précision. Elle ne doit cependant pas se tordre, fléchir ou bouger de façon visible pendant le montage et l'alignement de la machine.

Un support irrégulier ou instable peut déformer le bâti et rendre un alignement précis plus difficile.
### Préparation de l'espace de travail
Avant de commencer le montage :
- Nettoyer l'établi et ses alentours.
- Enlever les copeaux métalliques, la poussière et les débris abrasifs.
- Prévoir un éclairage suffisant pour contrôler les surfaces de contact et la visserie.
- Classer les composants par étape de montage.
- Garder la visserie dans des boîtes étiquetées.
- Protéger les guidages linéaires, les vis à billes et les surfaces usinées contre les chocs et la saleté.
- Préparer une zone propre où poser les longs profilés et les rails sans les plier ni les rayer.

Ne pas poser les composants de précision directement sur un sol sale ou une surface rugueuse.
### Accès autour de la machine
Si possible, placer la table de montage de façon à pouvoir accéder à la machine des quatre côtés.

Plusieurs opérations de montage et d'alignement demandent d'accéder aux deux côtés du bâti. Si la table est contre un mur, s'assurer que la machine peut être déplacée en toute sécurité lorsque c'est nécessaire.
### Manutention et levage
Demander l'aide d'une autre personne dès qu'un composant ne peut pas être mis en place confortablement et sûrement par une seule personne. Ne pas soulever ni déplacer la machine par la broche, les vis à billes, les guidages linéaires, les chaînes porte-câbles ou les moteurs.

Soulever la structure uniquement par des profilés de structure adaptés ou par des points de fixation prévus à cet effet.

<!-- page 17 -->
### Propreté pendant le montage
Les guidages linéaires et les vis à billes sont des composants de précision. La poussière, les copeaux et les particules abrasives peuvent endommager leurs pistes de roulement et réduire leur durée de vie.

Garder ces composants couverts jusqu'au moment de les utiliser. Nettoyer toutes les surfaces de montage et de contact avant l'assemblage, et ne pas utiliser l'air comprimé d'une manière qui pourrait pousser des débris dans les roulements ou les écrous à billes.
### Installation définitive
Le support définitif doit pouvoir porter la machine complète sans vibration, flexion ou mouvement excessifs.

La machine doit être solidement mise en place avant la mise en service. Il faut aussi réserver de la place pour :
- Le dégagement des moteurs et des connecteurs.
- Le passage des câbles.
- Le matériel électrique et de commande.
- L'accès pour l'entretien.
- La retenue des copeaux et des poussières.
- Des protections ou un capotage complet.
- L'aspiration des poussières ou la lubrification, selon les matières usinées.

## 2.3 Précautions générales de sécurité
Lire l'étape de montage en entier avant de positionner les pièces ou de serrer la visserie. Si une instruction n'est pas claire, s'arrêter et vérifier le montage avant de continuer.
### Pendant le montage mécanique
- Travailler sur une surface stable et dégagée.
- Porter des lunettes de sécurité pour percer, ébavurer, couper ou travailler sur des composants sous tension mécanique.
- Porter des gants adaptés pour manipuler des composants tranchants ou bruts, mais les enlever s'ils risquent d'être pris dans des pièces en mouvement.
- Ébavurer les arêtes vives avant la manipulation ou le montage.
- Garder les doigts loin des jonctions, des patins et des sous-ensembles mobiles.
- Soutenir les composants lourds avant de desserrer ou de déplacer leur visserie.
- Demander l'aide d'une autre personne pour installer ou déplacer le portique.
- Utiliser la bonne taille d'outil pour ne pas abîmer la visserie.
- Ne pas forcer les composants pour les mettre en place.

Si deux pièces ne s'emboîtent pas comme indiqué, vérifier leur orientation, leur référence et leurs dimensions. Forcer un assemblage incorrect peut endommager les composants ou créer un défaut d'alignement caché.
### Guidages linéaires
Les patins des guidages linéaires contiennent des billes à recirculation et doivent être manipulés avec soin.
- Ne pas retirer un patin de son rail, sauf nécessité absolue.
- Si un retrait est nécessaire, utiliser le rail de transport ou l'insert de retenue approprié.
- Ne pas laisser un patin glisser hors de l'extrémité d'un rail non protégé.
- Ne pas frapper le rail ou les patins.

<!-- page 18 -->
- Garder les composants propres et à l'abri des copeaux et de la poussière.
- Ne pas exercer de force excessive sur un patin mal aligné.

Un patin qui sort de son rail peut perdre des billes internes et devenir inutilisable, ou nécessiter un remontage spécialisé.
### Vis à billes
Ne jamais dévisser un écrou à billes jusqu'à le sortir de sa vis.

L'écrou contient des billes à recirculation qui peuvent s'échapper s'il est retiré sans le manchon de transfert adapté. Protéger les extrémités de la vis pendant la manipulation et garder l'écrou bien en place sur la partie filetée.

Ne pas utiliser la vis à billes comme poignée ou point de levage. Éviter les chocs, les efforts de flexion et la saleté.
### Ensembles mobiles
Avant l'installation des moteurs, les axes peuvent se déplacer librement sous leur propre poids ou lorsque la machine est inclinée.

Bloquer le portique et le chariot de l'axe Z chaque fois que la machine est soulevée, inclinée ou déplacée. Un mouvement inattendu peut causer des blessures par écrasement ou endommager les plaques d'extrémité, les paliers et les accouplements.

Une fois les moteurs raccordés, ne pas mettre les mains dans la machine tant que toutes les sources d'énergie ne sont pas coupées et que tout mouvement involontaire n'est pas empêché.
### Visserie et frein-filet
Utiliser uniquement le type et la longueur de vis indiqués. Une vis trop longue peut toucher le fond, endommager un composant ou empêcher un serrage correct.

Appliquer le frein-filet avec parcimonie et seulement là où il est demandé. Suivre les instructions du fabricant et éviter le contact avec la peau et les yeux.

Ne pas appliquer le couple de serrage final avant que l'étape de montage concernée ne le demande. Beaucoup de composants doivent rester réglables pendant les premières étapes d'alignement.
### Sécurité électrique
Les systèmes électriques et de commande sortent du cadre de ce manuel.

Ne pas raccorder la broche, les moteurs, les pilotes (drivers) ou le matériel de commande si l'installation n'a pas été conçue et contrôlée par une personne ayant les connaissances électriques nécessaires.

Toute alimentation électrique doit rester débranchée pendant le montage et le réglage mécaniques.
### Avant tout mouvement motorisé
Avant de mettre sous tension un moteur ou la broche :
- Terminer le contrôle mécanique décrit plus loin dans ce manuel.
- Vérifier que tous les outils et composants non fixés ont été enlevés.
- Vérifier que chaque axe peut parcourir sa course prévue sans collision.
- Installer un système d'arrêt d'urgence fonctionnel et accessible.
- Tenir toutes les personnes à l'écart de la machine.

<!-- page 19 -->
- Se tenir prêt à couper l'alimentation immédiatement.

Les premiers mouvements motorisés doivent être faits à faible vitesse et sur une distance limitée.
## 2.4 Comprendre les instructions de montage
Chaque étape de montage contient les informations nécessaires pour identifier, positionner et fixer les composants mécaniques concernés.

Lire l'étape en entier avant de commencer. Certaines pièces doivent rester réglables jusqu'à une opération d'alignement ultérieure.
### Identification des pièces
Les composants sont identifiés par les mêmes noms et références que ceux de la nomenclature mécanique.

Avant chaque étape :
- Rassembler tous les composants et toute la visserie de la liste.
- Vérifier les quantités.
- Contrôler les références et les dimensions des composants.
- Comparer soigneusement les pièces qui se ressemblent.
- Regarder la vue d'assemblage avant d'installer quoi que ce soit.

Si plusieurs vis semblent identiques, vérifier leur longueur avant de les utiliser. Une vis trop longue ou trop courte peut endommager un composant ou donner un serrage insuffisant.
### Orientation de la machine
Les axes X, Y et Z sont définis dans l'illustration de présentation de la machine et restent les mêmes dans tout ce manuel :
- **Axe X :** déplacement du chariot de broche le long du portique.
- **Axe Y :** déplacement du portique complet le long du bâti.
- **Axe Z :** déplacement vertical de l'ensemble de broche.

<!-- page 20 -->
![Figure 4 — Vue générale de la machine CNC montée.](fig_01.png){w=82}

Lorsqu'une instruction mentionne la gauche, la droite, l'avant ou l'arrière de la machine, suivre l'orientation montrée dans la vue d'assemblage correspondante. Ne pas supposer que l'orientation est la même dans toutes les illustrations.
### Désignation de la visserie
Les vis métriques sont identifiées par leur diamètre nominal de filetage et leur longueur.

Par exemple : **M5 × 16**
- **M5** indique un diamètre nominal de filetage de 5 mm.
- **16** indique la longueur de la vis en millimètres.

Sauf indication contraire, la longueur d'une vis se mesure depuis le dessous de la tête. Les vis à tête fraisée se mesurent sur toute leur longueur, tête comprise.

Les rondelles, écrous en T, entretoises et autres composants associés sont indiqués séparément si nécessaire.
### Instructions de serrage
Les termes suivants sont utilisés dans tout le manuel :
- **Serré à la main :** tourner la vis jusqu'à ce que les pièces tiennent ensemble tout en restant librement réglables.
- **Serrage léger :** serrer assez pour supprimer le mouvement visible, sans appliquer le couple final.
- **Serrer progressivement :** serrer plusieurs vis petit à petit, en alternance ou en croix.

<!-- page 21 -->
- **Serrage final :** appliquer le couple indiqué, ou serrer fermement avec un outil à main adapté si aucun couple n'est donné.
- **Ne pas serrer :** laisser la vis assez lâche pour permettre l'alignement ou le mouvement nécessaire.

Ne pas serrer complètement une vis simplement parce qu'elle est en place. Le serrage final se fait souvent seulement après l'alignement des profilés, des rails ou des paliers concernés.
### Ordre des instructions
Les actions doivent être faites dans l'ordre indiqué, sauf si le manuel précise que l'ordre est libre.

Les instructions numérotées décrivent l'ordre de montage. Les listes à puces indiquent des pièces, des contrôles ou des informations importantes liés à l'étape.

Si une opération se répète du côté opposé de la machine, avancer assez sur le premier côté pour bien comprendre l'orientation avant de la répéter.
### Contrôles de montage
À la fin de chaque étape importante, faire les contrôles indiqués avant de continuer.

Si une pièce ne bouge pas librement, ne repose pas à plat ou ne peut pas être positionnée comme indiqué :
1. Arrêter le montage.
2. Desserrer la visserie concernée.
3. Vérifier l'orientation et la référence du composant.
4. Rechercher des débris ou des bavures sur les surfaces de contact.
5. Vérifier les dimensions et les jeux.
6. Corriger la cause avant d'exercer plus de force.

Ne jamais utiliser le serrage final pour forcer des pièces mal alignées à se mettre en place.

<!-- page 22 -->
# 3. NOMENCLATURE MÉCANIQUE
La nomenclature mécanique (BOM) fournie avec cette documentation identifie les composants nécessaires pour reproduire la configuration documentée de la machine.

Elle est organisée en catégories :
- Composants mécaniques standard.
- Composants usinés sur mesure.
- Profilés aluminium.
- Visserie et éléments pour rainure en T.
- Éléments de gestion des câbles.
- Composants mécaniques en option.

La nomenclature couvre uniquement la conception mécanique. Les moteurs peuvent apparaître dans le modèle 3D pour montrer leurs interfaces de fixation, mais les composants électriques, électroniques, de commande et de sécurité ne sont pas inclus, sauf s'ils sont explicitement indiqués comme éléments de référence en option.
### Utiliser la nomenclature
Avant de commander :
1. Décider si les dimensions documentées de la machine sont conservées ou modifiées.
2. Vérifier toutes les quantités, dimensions et options choisies.
3. Contrôler les caractéristiques et la disponibilité actuelles chez le fournisseur.
4. Relire la commande complète avant de payer.

Si les dimensions de la machine sont modifiées, il peut aussi falloir changer la longueur des profilés, des guidages linéaires, des vis à billes, des chaînes porte-câbles et d'autres composants associés.

Le constructeur est responsable d'identifier tous les composants touchés par une modification de la conception.
### Références fournisseurs
La configuration documentée a été préparée pour simplifier les commandes :
- Les composants mécaniques standard peuvent être achetés chez **JLCMC**.
- Les composants usinés sur mesure peuvent être commandés chez **JLCCNC**.

Les noms de fournisseurs, références et liens sont donnés par commodité. Ils n'empêchent pas les constructeurs de fabriquer eux-mêmes les pièces ou d'acheter des composants équivalents ailleurs.

Un composant équivalent ne doit pas être choisi seulement d'après sa description générale. Il faut comparer aux fichiers de conception ses dimensions complètes, son plan de perçage, sa précharge ou son jeu, sa classe de précision, sa matière et ses caractéristiques mécaniques.

Les prix, les caractéristiques, les stocks, les délais de livraison et les références des fournisseurs peuvent changer après la publication de ce manuel.

<!-- page 23 -->
## 3.1 Composants mécaniques standard
Les composants mécaniques standard comprennent les éléments de guidage linéaire, les paliers, les accouplements, les profilés aluminium et les autres pièces du commerce utilisées dans la conception documentée.
### Paramètres de commande importants
Certains composants existent en plusieurs configurations qui se ressemblent. Lors de la commande, faire particulièrement attention à :
- La taille et le type de rail.
- Le nombre et le type de patins.
- La longueur du guidage linéaire.
- La classe de précision.
- L'option de précharge ou de jeu interne.
- Le diamètre et le pas de la vis à billes.
- La longueur totale de la vis à billes.
- Les dimensions d'usinage des extrémités.
- Le type d'écrou à billes.
- La configuration des paliers.
- Les diamètres d'alésage des accouplements.
- La section et la longueur des profilés aluminium.
- Les dimensions intérieures et le rayon de courbure des chaînes porte-câbles.

Ne pas supposer que l'option affichée par défaut sur la page du fournisseur correspond à la configuration documentée.
### Composants livrés assemblés
Si possible, commander les guidages linéaires avec leurs patins déjà montés et les vis à billes avec leurs écrous déjà en place.

Ne pas retirer les patins ou les écrous à billes simplement pour faciliter l'emballage ou la manipulation. Un retrait incorrect peut libérer les billes internes et endommager le composant.
### Quantités à commander
Commander au moins la quantité indiquée dans la nomenclature.

Pour la visserie standard bon marché, les rondelles, les écrous en T et les petits accessoires, il est recommandé d'acheter quelques pièces de plus. Elles sont utiles si un composant est perdu, abîmé ou défectueux pendant le montage.

Des patins, écrous à billes et roulements de précision supplémentaires ne doivent pas être substitués ou mélangés sans vérifier leur compatibilité avec les rails ou les vis fournis.
### Vérification de la commande
Avant de confirmer la commande, comparer une dernière fois chaque configuration choisie avec la nomenclature.

<!-- page 24 -->
## 3.2 Composants usinés sur mesure
La machine utilise un ensemble de composants sur mesure qui n'existent pas comme pièces standard du commerce.

![Figure 5 — Vue d'ensemble des composants usinés sur mesure utilisés dans la configuration documentée.](fig_05.png){w=100}

> **Note du traducteur :** sur cette figure, MP-012 est dessiné plus long que MP-011. C'est l'inverse en réalité (fichiers STEP) : **MP-011 (axe X) est le plus long**, environ 54 mm, MP-012 (axe Z) fait environ 44,7 mm et MP-010 (axe Y) 41 mm.

Des fichiers de fabrication sont fournis pour faciliter la commande de ces composants chez **JLCCNC**. Les constructeurs peuvent aussi les fabriquer eux-mêmes ou passer par un autre atelier d'usinage.
### Fichiers de fabrication fournis
Selon le composant, le dossier de conception peut comprendre :
- Un modèle 3D STEP.
- L'indication de la matière.
- Les informations sur les filetages et les trous.
- Les tolérances générales.
- Les exigences d'état de surface.
- La quantité nécessaire.

Toujours utiliser des fichiers de la même révision. Ne pas combiner des pièces de versions différentes de la machine sans avoir vérifié leur compatibilité.

<!-- page 25 -->
### Modèles 3D et plans techniques
Le modèle STEP définit la géométrie générale du composant. Lorsqu'un plan technique est fourni, il donne des informations de fabrication supplémentaires qui ne sont pas toujours entièrement représentées dans le modèle 3D.

Il peut s'agir de :
- Spécifications des filetages.
- Tolérances critiques.
- Exigences d'état de surface.
- Profondeurs de trous.
- Chanfreins ou arêtes à casser.
- Spécifications de matière ou de traitement.

Si le plan et le modèle 3D semblent se contredire, ne pas passer commande avant d'avoir confirmé la bonne révision.
### Fabrication par un autre fournisseur
Les fichiers fournis peuvent être envoyés à un autre atelier d'usinage compétent ou servir à une fabrication personnelle.

Avec un autre fabricant, fournir tous les modèles, plans et spécifications associés. Demander confirmation que l'atelier peut respecter les tolérances, les filetages et les états de surface demandés.

Le constructeur reste responsable de vérifier que les composants livrés correspondent à la conception avant le montage.
### Contrôle à la réception
Contrôler chaque composant usiné sur mesure à son arrivée.

Vérifier :
- La quantité.
- La géométrie générale.
- L'absence de dommage ou de déformation visible.
- L'absence de trous, lamages ou filetages manquants.
- La matière et le traitement de surface.
- L'absence d'arêtes vives ou d'ébavurage incomplet.
- L'absence de copeaux dans les trous filetés ou borgnes.
- L'absence de dommages de transport sur les surfaces de précision.
- L'absence d'erreurs de dimension évidentes.

Ne pas forcer une vis dans un filetage. Si la résistance est anormale, s'arrêter et contrôler le filetage, la taille de la vis et la propreté du trou.

Les dimensions critiques et les plans de perçage doivent être comparés au plan fourni avec un équipement de mesure adapté.

Tout composant non conforme doit être corrigé, remplacé ou formellement accepté comme utilisable avant d'être monté.

<!-- page 26 -->
## 3.3 Visserie et éléments pour rainure en T
La nomenclature mécanique comprend les vis, rondelles, écrous et éléments pour rainure en T nécessaires au montage documenté.

La visserie est regroupée par type, diamètre et longueur. Les vis qui se ressemblent doivent rester séparées et clairement identifiées pendant toute la construction.

Ne pas remplacer un type de tête de vis par un autre sans vérifier l'espace disponible et la surface d'appui.
### Éléments pour rainure en T
Le bâti principal utilise des profilés aluminium métriques série 20. Il faut utiliser uniquement des écrous en T compatibles avec la géométrie du profilé et les dimensions de la rainure.

Des écrous en T de même filetage ne sont pas forcément compatibles avec tous les systèmes de profilés aluminium.

Avant de commander, vérifier :
- La série du profilé.
- La largeur et la géométrie de la rainure.
- La taille du filetage.
- Les dimensions de l'écrou.

Les écrous en T doivent être insérés par l'extrémité du profilé avant la fermeture du bâti.

Les instructions de montage signalent les éléments à insérer avant que l'accès au bout du profilé ne soit bouché.
### Longueur des vis
Utiliser la longueur de vis indiquée dans la nomenclature et dans l'étape de montage concernée.

Une vis trop courte peut ne pas offrir une prise suffisante dans le filetage. Une vis trop longue peut toucher le fond, gêner un autre composant ou endommager un rail, un profilé ou une pièce usinée.

Avec des écrous en T, vérifier que la vis serre bien les pièces sans toucher le fond de la rainure du profilé.
### Rondelles
Installer des rondelles partout où elles sont indiquées dans la nomenclature ou sur les illustrations de montage.

Les rondelles aident à répartir l'effort de serrage et protègent la surface sous la tête de vis. Cependant, une rondelle non prévue modifie la longueur de filetage en prise et peut créer un problème de dégagement.

Ne pas ajouter ni enlever de rondelles sans vérifier la prise de filetage qui en résulte.

<!-- page 27 -->
### Frein-filet
Utiliser du frein-filet démontable à résistance moyenne uniquement là où les instructions de montage le demandent.

Ne pas appliquer de frein-filet pendant le premier positionnement ou l'alignement, sauf indication contraire. Beaucoup de vis doivent rester réglables tant que la géométrie n'a pas été contrôlée.

N'en appliquer qu'une petite quantité sur des filetages propres. L'excédent peut se répandre sur les surfaces de roulement, les guidages linéaires ou d'autres composants.
### Serrage
Sauf si un couple précis est donné :
- Commencer chaque vis à la main.
- Vérifier que le filetage s'engage en douceur.
- Serrer les groupes de vis progressivement.
- Serrer en alternance ou en croix lorsque c'est approprié.
- Ne pas utiliser d'outil électrique pour le serrage final.
- Ne pas continuer à serrer une vis qui a touché le fond.

Un couple excessif peut endommager les trous filetés dans l'aluminium.
## 3.4 Composants en option et au choix de l'utilisateur
La nomenclature mécanique couvre les composants nécessaires pour monter la structure documentée de la machine. Certains éléments doivent être choisis séparément selon l'utilisation prévue.

Par exemple :
- Plateau martyr, plateau de bridage en aluminium ou table à rainures en T.
- Brides, étau ou table à vide.
- Brosse d'aspiration et système d'aspiration.
- Soufflage d'air ou micro-lubrification.
- Pieds de machine ou châssis support.
- Bac à copeaux ou capotage de protection.
- Capteurs de fin de course et de prise d'origine (homing).
- Protections et autres équipements de sécurité.

La conception documentée est prévue pour une **broche de 2,2 kW refroidie par air**. Pour toute autre broche, vérifier le diamètre, la masse, la compatibilité de fixation et la course disponible en Z.

Les équipements en option ne doivent pas gêner le mouvement des axes, réduire les dégagements nécessaires ni créer de nouveaux points de collision.

Les protections, le système d'arrêt d'urgence et les autres équipements de sécurité ne font pas partie de la nomenclature mécanique, mais doivent être choisis et installés avant d'utiliser la machine.

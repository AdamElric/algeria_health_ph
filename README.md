# CHU Algérie — mod pour Project Hospital

Ce mod transforme l'hôpital de Project Hospital en CHU algérien : hiérarchie
hospitalo-universitaire, services et gardes renommés, pathologies fréquentes en
Algérie et évacuations vers les centres de référence.

Il ne dépend d'aucun autre mod ni d'aucun DLC : il n'utilise que les services,
examens et traitements du jeu de base.

## Contenu

**Hiérarchie médicale** : Interne → Résident → Maître-assistant → Maître de
conférences → Professeur. Paramédicaux : Élève paramédical → Infirmier de santé
publique → Infirmier major.

**Services** : UMC (urgences médico-chirurgicales), Réanimation, services de
médecine interne, chirurgie générale, orthopédie-traumatologie, cardiologie,
neurologie, imagerie médicale et laboratoire central.

**Gardes** : l'équipe de nuit devient « Garde : consultations » et
« Garde : hospitalisation ».

**Pathologies algériennes** (13 au départ, plus celles de réanimation et du CTD)

| Service | Pathologie | Diagnostic | Prise en charge |
|---|---|---|---|
| Médecine interne | Brucellose | Sérologie (Wright) | Antibiotiques |
| Médecine interne | Leishmaniose viscérale | Myélogramme | Antiparasitaires, hospitalisation |
| Médecine interne | Tuberculose pulmonaire | BK dans les crachats | Traitement antituberculeux gratuit (nouveau) |
| Médecine interne | Fièvre typhoïde | Hémocultures | Antibiotiques IV, hospitalisation |
| Médecine interne | Kyste hydatique du poumon | Radio / scanner | Chirurgie pulmonaire |
| Chirurgie générale | Kyste hydatique du foie | Échographie / scanner | Chirurgie abdominale |
| Orthopédie | Pied diabétique infecté | Radio du pied | Chirurgie de l'ostéite |
| UMC | Envenimation scorpionique | Examen clinique | Soins d'urgence, surveillance |
| UMC | Morsure de chien | Examen clinique | Sérovaccination antirabique (nouveau) |
| UMC | Brûlure grave | Examen clinique | **Évacuation** (centre des grands brûlés) |
| Cardiologie | Valvulopathie rhumatismale | Échocardiographie | **Évacuation** (chirurgie cardiaque) |
| Cardiologie | Cardiopathie congénitale | Échocardiographie | **Évacuation** |
| Neurologie | Tumeur cérébrale | IRM / scanner | **Évacuation** (neurochirurgie, CAC) |

**Évacuations** : un nouveau traitement « Évacuation vers un centre de
référence ». Le médecin le prescrit une fois le diagnostic posé et le patient
quitte le CHU. L'hôpital touche moins d'argent que s'il l'avait soigné.

**Anesthésie-réanimation** : spécialisations renommées « Anesthésie-Réanimation »
et « Réanimation médicale », réanimation renommée « Réanimation polyvalente (A/R) »,
3 pathologies de réanimation (organophosphorés, alpha-chloralose, scorpion grave
avec OAP) et un nouveau service **CTD** tenu par les A/R. Le CTD propose 4 gestes :
infiltration transforaminale, cryoneurolyse, radiofréquence facettaire et bloc
d'Arnold. Détails et limites dans
[docs/organisation_anesthesie_reanimation.md](docs/organisation_anesthesie_reanimation.md).

**Ténia du porc** : désactivé, car sans objet en Algérie.

Le reste du jeu n'est pas modifié.

## Installation

1. Copier le dossier `CHU_Algerie` dans le dossier des add-ons du jeu :
   `…\steamapps\common\Project Hospital\ProjectHospital_Data\StreamingAssets\Addons\`
2. Lancer le jeu en français et activer le mod dans la liste des mods au
   démarrage d'une partie.

## Plugin de règles (facultatif, change le code du jeu)

Certaines règles du CHU ne peuvent pas s'écrire en XML : chef de service
Professeur obligatoire, réanimation A/R séparée de la réanimation médicale,
département A/R, rôles par grade (interne, résident, professeur) et centre de
trauma tenu par les A/R. Elles sont dans `plugin/CHU_Algerie_Regles`, un plugin
BepInEx 5. Le détail est dans
[docs/organisation_anesthesie_reanimation.md](docs/organisation_anesthesie_reanimation.md).

### Radiologie

- **Radiologues** : ce sont des médecins (Résident, Maître-assistant, Maître de
  conférences, Professeur ; pas d'interne). Le service de radiologie a un
  Professeur chef de service. Ils travaillent dans la **salle d'interprétation**
  (nouvelle salle, un ordinateur par radiologue).
- **MIMSP** : le personnel radio du jeu, renommé. Il faut un MIMSP dans chaque
  salle pour faire tourner la machine.
- **Validation** : scanner, IRM, angiographie et radios autres que le thorax ne
  se font que si un radiologue est en poste dans l'unité pour la même équipe
  (jour ou nuit) et si le service de radiologie a son Professeur chef. La radio
  du thorax ne demande qu'un MIMSP.
- **Radiologie des urgences** (nouveau service) : salle de radio obligatoire,
  scanner et échographie facultatifs, Résidents et Maîtres-assistants
  seulement. Elle reçoit les patients externes des UMC. Le **service de
  radiologie** reçoit les patients hospitalisés (et les externes des autres
  services). Sans unité aux urgences, tout passe par le service.
- Les radiologues des urgences ont le chef du service de radiologie comme
  supérieur.

### Horaires, gardes et paramédicaux

- **Horaires** (mod XML) : journée de 8 h à 16 h, garde de 16 h à 8 h.
  Consultations de 8 h à 15 h. Le plugin fait partir les employés de chez eux
  à la bonne heure (le jeu avait 7 h et 20 h écrits en dur).
- **Composition d'une garde** : au plus 1 interne, 3 résidents et 1
  maître-assistant (MAHU) ou maître de conférences (MC) par service la nuit.
  Le jeu refuse le quatrième résident, le deuxième interne ou le deuxième
  senior. Le Professeur ne prend pas de garde.
- **Liste de garde du mois** : touche **F8** en jeu. Pour chaque service,
  « Générer la liste » répartit les gardes des 30 prochains jours à tour de
  rôle (jamais deux gardes de suite), en prenant dans l'équipe de jour 1
  senior, jusqu'à 3 résidents et 1 interne s'il y en a. On clique sur un jour
  pour cocher ou décocher des médecins. Chaque jour à 16 h, les médecins de
  garde passent sur un poste de nuit du service (salle de garde, ou bureau de
  consultation aux UMC). Le lendemain à 8 h ils rentrent chez eux pour la
  **récupération**, puis reprennent leur poste de jour le surlendemain à 8 h.
  La liste est enregistrée à côté des sauvegardes du jeu
  (`%USERPROFILE%\AppData\LocalLow\Oxymoron Games\Project Hospital\CHU_Algerie_gardes`),
  un fichier par nom d'hôpital. La case « Appliquer à 16 h » coupe
  l'application automatique.
- **Paramédicaux** (renommage des personnels du jeu) : infirmier de niveau 1 =
  **ATS** (aide-soignant, sans spécialisation), niveaux 2 et 3 = **ISP**, avec
  les spécialisations du jeu. Au bloc : **IBOSP** (spécialisation bloc du jeu)
  et **AMAR** (nouvelle spécialisation : la moitié des candidats du bloc sont
  des AMAR, qui ont aussi la compétence de bloc pour pouvoir y travailler).
  Techniciens : **MIMSP** (imagerie) et **LSP** (laboratoire).

Installation :

1. Installer BepInEx 5 (version `win_x64`) dans le dossier du jeu : copier le
   contenu de l'archive à côté de `ProjectHospital.exe`, lancer le jeu une fois
   puis le fermer.
2. Dans `BepInEx\config\BepInEx.cfg`, mettre `HideManagerGameObject = true`
   (sinon le jeu détruit le plugin au démarrage).
3. Copier `CHU_Algerie_Regles.dll` dans `BepInEx\plugins\`.

Compilation (SDK .NET récent) :

```
dotnet build plugin/CHU_Algerie_Regles -c Release -p:JeuDir="C:\Program Files (x86)\Steam\steamapps\common\Project Hospital"
```

Pour tout enlever : supprimer `winhttp.dll`, `doorstop_config.ini`,
`.doorstop_version` et le dossier `BepInEx` du dossier du jeu.

## Modifier ou ajouter des pathologies

Tout le contenu est décrit en français dans `outils/contenu.py`. Après une
modification :

```
python outils/generer_mod.py
```

Le script réécrit les XML de `CHU_Algerie/Database` et vérifie que chaque
symptôme, examen et traitement du jeu de base cité existe bien (liste tirée des
fichiers du jeu sans DLC dans `outils/donnees_jeu_de_base.json`). Il s'arrête
avec un message d'erreur en cas de faute. Les « avertissements » signalent
seulement un examen ou un traitement secondaire qu'aucune maladie de base de ce
service n'utilise : rien de bloquant.

## Limites connues

- Le jeu n'a que deux équipes (jour et nuit) : la garde de 16 h à 8 h est
  l'équipe de nuit. Pour les paramédicaux, il n'y a pas de liste de garde :
  chacun reste dans son équipe.
- La liste de garde déplace les médecins entre postes de jour et de nuit du
  même service ; il faut donc un poste de nuit libre (salle de garde) pour
  chaque médecin de garde, sinon il est sauté (message dans le journal).
- Lancer le jeu par `ProjectHospital.exe` : si Steam a été redémarré par le
  jeu, les lancements depuis Steam peuvent ne plus charger BepInEx.
- Le mod et le plugin (0.3.0) se chargent sans erreur (menu du jeu atteint, 71
  méthodes du jeu réécrites pour les réanimations et la radiologie), mais ils
  n'ont pas encore été essayés en cours de partie.
- Un médecin déjà embauché ailleurs ne peut pas être muté en radiologie (le jeu
  l'interdit) : il faut embaucher les radiologues depuis un poste de la salle
  d'interprétation.

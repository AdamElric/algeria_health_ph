# Organisation de l'anesthésie-réanimation dans le mod

## Ce qui se fait dans la réalité

**France.** Depuis la réforme du 3e cycle de 2017, il y a deux DES distincts :
le DES d'anesthésie-réanimation (AR) et le DES de médecine intensive-réanimation
(MIR). Les AR tiennent le bloc, la SSPI, la réanimation chirurgicale, la
consultation d'anesthésie et, souvent, les structures douleur (CETD). Les MIR
tiennent la réanimation médicale. Le référentiel du Conseil de l'Ordre juge
pourtant « obsolète » la séparation entre réanimation médicale et chirurgicale.
Dans les CHU, les AR forment un département ou un pôle, et chaque médecin est
affecté à un secteur : bloc d'une spécialité, réanimation, urgences et
déchocage, douleur.

**Algérie.** L'anesthésie-réanimation est un DEMS (résidanat). Le programme
couvre aussi les intoxications, la médecine de catastrophe et l'ALR. Les
résidents tournent entre le bloc, la réanimation et les UMC. Je n'ai pas
trouvé de texte officiel sur le statut exact de la réanimation médicale comme
spécialité séparée en Algérie. À compléter par ton expérience.

Sources :
- [Réforme du 3e cycle (ministère)](https://www.enseignementsup-recherche.gouv.fr/fr/reforme-du-3e-cycle-des-etudes-de-medecine-une-formation-renovee-modernisee-et-simplifiee-49202)
- [DES AR](https://univ-cotedazur.fr/formation/offre-de-formation/des-anesthesie-reanimation)
- [DES MIR](https://univ-cotedazur.fr/formation/offre-de-formation/des-medecine-intensive-et-reanimation)
- [Référentiel réanimation (CNOM)](https://www.conseil-national.medecin.fr/sites/default/files/referentiel_reanimation.pdf)
- [Programme 4e année AR, faculté de Sidi Bel Abbès](https://www.univ-sba.dz/med/wp-content/uploads/2026/02/programme-4°-AR-2025-2026.pdf)

## Ce que le jeu permet (mod XML, sans code)

| Demande | État | Détail |
|---|---|---|
| Spécialisations renommées | Fait | « Anesthésie-Réanimation » et « Réanimation médicale » |
| Pathologies de réanimation | Fait | Organophosphorés, alpha-chloralose, scorpion grave avec OAP |
| CTD tenu par les A/R | Fait, à tester | Nouveau service « CTD », bureau réservé aux A/R, 4 gestes, 4 pathologies |
| A/R affectés au bloc des services | Déjà dans le jeu | Chaque service chirurgical a son anesthésiste ; s'il manque, le jeu va le chercher en réanimation |
| Réa A/R pour complications chirurgicales et réa médicale séparée | Fait avec le plugin | Voir plus bas |
| Centre de trauma tenu par les A/R | Fait avec le plugin | La salle de garde des UMC (déchocage) n'accepte que des A/R |
| Éclampsie | Pas ajoutée | Pas de maternité dans le jeu de base |
| Tétanos grave | Déjà dans le jeu | Tétanos en neurologie |

La réanimation du jeu s'appelle désormais « Réanimation chirurgicale (département A/R) ».

## Ce que fait le plugin de règles (code du jeu, BepInEx)

Le plugin `plugin/CHU_Algerie_Regles` change le comportement du jeu là où le
XML ne suffit pas. Il ne s'active que si le mod XML `CHU_Algerie` est chargé.

| Règle | Comment le jeu l'applique |
|---|---|
| Pas de service sans Professeur | Un service clinique (urgences, médecine, chirurgie, réa, CTD...) ne reçoit aucun patient tant qu'il n'a pas un Professeur (niveau 5) comme chef. Le plus qualifié des Professeurs du service est nommé chef automatiquement. Une notification prévient quand un service n'en a pas. Nommer un chef qui n'est pas Professeur est refusé. |
| Deux réanimations | La réanimation du jeu devient la **réanimation chirurgicale A/R** (spécialisation Anesthésie-Réanimation). Le mod ajoute la **réanimation médicale** (spécialisation Réanimation médicale). Quand le jeu cherche « la réanimation », il choisit selon le patient : opéré, en cours d'opération, avec un geste chirurgical prévu, en hospitalisation de trauma ou venant de chirurgie générale, orthopédie ou traumatologie, il va en réa A/R ; sinon en réa médicale. |
| A/R formés à la réa | Un A/R compte comme compétent en réanimation (il peut travailler en réa médicale). L'inverse n'est pas vrai. |
| Département A/R | Quand la réa A/R a un Professeur chef, tous les A/R affectés ailleurs (bloc des services de chirurgie, UMC, CTD) l'ont comme supérieur. |
| Centre de trauma | La salle de garde des UMC (déchocage) n'accepte que des A/R. La salle de garde de la réa A/R aussi ; celle de la réa médicale demande la spécialisation Réanimation médicale. Le bureau du CTD n'accepte que des A/R. |
| Interne | Affecté seulement aux UMC le jour, et aux gardes de nuit. Il ne peut ni opérer, ni aider, ni endormir au bloc. |
| Résident | Peut opérer : des chirurgiens et anesthésistes de niveau Résident apparaissent à l'embauche (le jeu ne proposait que des niveaux 4 et 5). |
| Professeur | Réservé aux consultations spécialisées : pas d'affectation de nuit, ni dans les salles de garde d'hospitalisation (sauf UMC). |
| Externe | Aucun : le premier grade est Interne. |

Limites :

- Le jeu interdit lui-même aux internes les salles de garde d'hospitalisation
  (code non modifié). L'interne ne peut donc faire la garde qu'aux UMC.
- Le « département A/R » passe par le lien de supérieur hiérarchique : les A/R
  restent affectés dans leur service, comme dans la réalité.
- Une sauvegarde faite sans le mod garde son ancienne réanimation ; il faut
  construire la réanimation médicale dans la partie.

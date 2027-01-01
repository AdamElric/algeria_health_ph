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
| Réa A/R pour complications chirurgicales et réa médicale séparée | Pas faisable | Le jeu n'a qu'une réanimation, remplie par son code quel que soit le service d'origine |
| Centre de trauma tenu par les A/R | Pas faisable sans le fichier des UMC | La salle de déchocage appartient aux UMC ; il faudrait réécrire le service UMC |
| Éclampsie | Pas ajoutée | Pas de maternité dans le jeu de base |
| Tétanos grave | Déjà dans le jeu | Tétanos en neurologie |

La réanimation du jeu s'appelle désormais « Réanimation polyvalente (A/R) ».

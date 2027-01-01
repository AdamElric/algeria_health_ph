# -*- coding: utf-8 -*-
"""Contenu du mod « CHU Algérie » : tout ce qui est propre au mod est décrit ici.

Le script generer_mod.py lit ce fichier et écrit les XML dans CHU_Algerie/.
Pour ajouter une pathologie : ajouter un symptôme principal dans SYMPTOMES_PRINCIPAUX,
puis une entrée dans PATHOLOGIES, et relancer :  python outils/generer_mod.py
"""

IM = "DPT_INTERNAL_MEDICINE_DEPARTMENT"
CG = "DPT_GENERAL_SURGERY_DEPARTMENT"
URG = "DPT_EMERGENCY"
CARDIO = "DPT_CARDIOLOGY"
NEURO = "DPT_NEUROLOGY"
ORTHO = "DPT_ORTHOPAEDICS_AND_TRAUMATOLOGY"
CTD = "DPT_ALG_CTD"  # service créé par le mod (voir SERVICES)

# ---------------------------------------------------------------------------
# Nouveaux traitements
# ---------------------------------------------------------------------------
TRAITEMENTS = {
    "TRT_ALG_EVACUATION": dict(
        modele="prescription", icone=1913, cout=0,
        nom="Évacuation vers un centre de référence",
        description="Le patient est adressé, avec une lettre de liaison, vers un établissement "
                    "qui dispose du plateau technique nécessaire (chirurgie cardiaque, centre des "
                    "grands brûlés, neurochirurgie, centre anti-cancer…). Le patient quitte le CHU."),
    "TRT_ALG_ANTITUBERCULEUX": dict(
        modele="ordonnance", icone=1887, cout=0,
        nom="Traitement antituberculeux (2RHZE/4RH)",
        description="Quadrithérapie rifampicine, isoniazide, pyrazinamide, éthambutol pendant 2 mois "
                    "puis bithérapie 4 mois, délivrée gratuitement par le programme national de lutte "
                    "antituberculeuse (SCMR)."),
    "TRT_ALG_SEROVACCINATION_ANTIRABIQUE": dict(
        modele="soin", icone=1959, cout=0,
        nom="Sérovaccination antirabique",
        description="Lavage prolongé de la plaie, sérum antirabique et première dose de vaccin "
                    "(Institut Pasteur d'Algérie). La suite du protocole se fait au centre antirabique."),
    # Gestes du CTD : réalisés par un anesthésiste-réanimateur dans le bureau du CTD.
    "TRT_ALG_INFILTRATION_TRANSFORAMINALE": dict(
        modele="geste_ar", icone=1959, cout=300,
        nom="Infiltration transforaminale (TFI)",
        description="Injection de corticoïde au contact de la racine nerveuse, sous contrôle "
                    "radioscopique, par un anesthésiste-réanimateur du CTD."),
    "TRT_ALG_CRYONEUROLYSE": dict(
        modele="geste_ar", icone=1959, cout=400,
        nom="Cryoneurolyse",
        description="Destruction réversible d'un nerf périphérique douloureux par le froid, "
                    "guidée par l'échographie."),
    "TRT_ALG_RADIOFREQUENCE_FACETTAIRE": dict(
        modele="geste_ar", icone=1959, cout=400,
        nom="Thermocoagulation par radiofréquence des facettes",
        description="Dénervation par radiofréquence des branches médiales innervant les "
                    "articulations zygapophysaires."),
    "TRT_ALG_BLOC_ARNOLD": dict(
        modele="geste_ar", icone=1959, cout=150,
        nom="Bloc du grand nerf occipital (Arnold)",
        description="Infiltration d'anesthésique local et de corticoïde au contact du grand nerf occipital."),
}

# ---------------------------------------------------------------------------
# Symptômes principaux (un par pathologie, c'est lui qui pose le diagnostic)
# ---------------------------------------------------------------------------
# examens : ce qui révèle le symptôme ; traitement : ce qui le guérit.
SYMPTOMES_PRINCIPAUX = {
    "SYM_ALG_WRIGHT_POSITIF": dict(
        examens=["EXM_SEROLOGY_TESTING_TESTING"], traitement="TRT_ANTIBIOTICS", danger="Low",
        icone=1139, nom="Sérodiagnostic de Wright positif",
        description="La sérologie confirme une infection à Brucella."),
    "SYM_ALG_LEISHMANIES_MYELOGRAMME": dict(
        examens=["EXM_BIOPSY_TESTING"], traitement="TRT_ANTIPARASITIC_DRUGS", danger="Medium",
        icone=1035, nom="Corps de Leishman au myélogramme",
        description="Le myélogramme montre des corps de Leishman-Donovan."),
    "SYM_ALG_BK_CRACHATS": dict(
        examens=["EXM_BACTERIA_CULTIVATION_TESTING"], traitement="TRT_ALG_ANTITUBERCULEUX",
        danger="Medium", icone=1149, nom="BK positif dans les crachats",
        description="L'examen des crachats retrouve des bacilles de Koch."),
    "SYM_ALG_HEMOCULTURE_TYPHI": dict(
        examens=["EXM_BACTERIA_CULTIVATION_TESTING"], traitement="TRT_INTRAVENOUS_ANTIBIOTICS",
        danger="Medium", collapsus=("SYM_DEHYDRATION", 6, 24), icone=1141,
        nom="Hémoculture positive à Salmonella Typhi",
        description="Les hémocultures isolent Salmonella Typhi."),
    "SYM_ALG_KYSTE_HYDATIQUE_FOIE": dict(
        examens=["EXM_USG", "EXM_CT"], traitement="TRT_ABDOMINAL_SURGERY", danger="Medium",
        icone=1095, nom="Kyste hydatique hépatique",
        description="L'imagerie montre un kyste hydatique du foie (membrane décollée, vésicules filles)."),
    "SYM_ALG_KYSTE_HYDATIQUE_POUMON": dict(
        examens=["EXM_X_RAY_TORSO", "EXM_CT"], traitement="TRT_PULMONARY_SURGERY", danger="Medium",
        icone=1191, nom="Kyste hydatique pulmonaire",
        description="Opacité ronde « en boulet de canon » à la radiographie, confirmée au scanner."),
    "SYM_ALG_PIQURE_SCORPION": dict(
        examens=["EXM_PHYSICAL_AND_VISUAL_EXAMINATION"], traitement="TRT_EMERGENCY_CARE",
        danger="High", collapsus=("SYM_HEART_FAILURE", 2, 8), icone=1051,
        nom="Piqûre de scorpion",
        description="Point de piqûre douloureux ; le risque est l'atteinte cardiaque dans les heures qui suivent."),
    "SYM_ALG_EXPOSITION_RABIQUE": dict(
        examens=["EXM_PHYSICAL_AND_VISUAL_EXAMINATION"],
        traitement="TRT_ALG_SEROVACCINATION_ANTIRABIQUE", danger="Medium", icone=1755,
        nom="Exposition rabique (catégorie III)",
        description="Morsure transdermique par un animal non suivi : la prophylaxie antirabique est obligatoire."),
    "SYM_ALG_BRULURE_ETENDUE": dict(
        examens=["EXM_PHYSICAL_AND_VISUAL_EXAMINATION"], traitement="TRT_ALG_EVACUATION",
        danger="High", collapsus=("SYM_HYPOVOLEMIC_SHOCK", 2, 6), icone=1051,
        nom="Brûlure étendue (plus de 20 % de la surface corporelle)",
        description="Brûlure profonde et étendue qui relève d'un centre des grands brûlés."),
    "SYM_ALG_VALVULOPATHIE_RHUMATISMALE": dict(
        examens=["EXM_ECHO", "EXM_CC_ECHO"], traitement="TRT_ALG_EVACUATION", danger="High",
        collapsus=("SYM_HEART_FAILURE", 6, 24), icone=1289,
        nom="Valvulopathie rhumatismale sévère",
        description="L'échocardiographie montre une atteinte mitrale serrée d'origine rhumatismale, à opérer."),
    "SYM_ALG_CARDIOPATHIE_CONGENITALE": dict(
        examens=["EXM_ECHO"], traitement="TRT_ALG_EVACUATION", danger="Medium", icone=1289,
        nom="Cardiopathie congénitale opérable",
        description="L'échocardiographie montre une communication interauriculaire ou interventriculaire à fermer."),
    "SYM_ALG_PROCESSUS_EXPANSIF": dict(
        examens=["EXM_MRI", "EXM_CT"], traitement="TRT_ALG_EVACUATION", danger="High",
        collapsus=("SYM_UNCONSCIOUSNESS", 6, 24), icone=1753,
        nom="Processus expansif intracrânien",
        description="L'imagerie montre une tumeur cérébrale qui relève de la neurochirurgie et de l'oncologie."),
    "SYM_ALG_OSTEITE_PIED_DIABETIQUE": dict(
        examens=["EXM_X_RAY_LOWER_LIMB"], traitement="TRT_OSTEOMYELITIS_SURGERY", danger="Medium",
        icone=1221, nom="Ostéite sur pied diabétique",
        description="La radiographie du pied montre une ostéite sous un mal perforant plantaire."),
    # --- Réanimation ---
    "SYM_ALG_CHOLINESTERASES_EFFONDREES": dict(
        examens=["EXM_BLOOD_TEST_TESTING"], traitement="TRT_INTRAVENOUS_ATROPINE", danger="High",
        collapsus=("SYM_DYSPNEA", 1, 6), icone=1203,
        nom="Cholinestérases effondrées",
        description="Le dosage des cholinestérases confirme une intoxication aux organophosphorés."),
    "SYM_ALG_ALPHA_CHLORALOSE": dict(
        examens=["EXM_BLOOD_TEST_TESTING"], traitement="TRT_ANTI_SEIZURES_MEDICINE", danger="High",
        collapsus=("SYM_UNCONSCIOUSNESS", 1, 6), icone=1203,
        nom="Alpha-chloralose retrouvé",
        description="La recherche toxicologique retrouve de l'alpha-chloralose (raticide)."),
    "SYM_ALG_OAP_SCORPIONIQUE": dict(
        examens=["EXM_CC_ECHO", "EXM_X_RAY_TORSO"], traitement="TRT_ARTIFICIAL_VENTILATION",
        danger="High", collapsus=("SYM_HEART_FAILURE", 0.5, 4), icone=1289,
        nom="Œdème pulmonaire cardiogénique scorpionique",
        description="Dysfonction ventriculaire gauche avec œdème pulmonaire après une piqûre de scorpion."),
    # --- CTD ---
    "SYM_ALG_CONFLIT_DISCO_RADICULAIRE": dict(
        examens=["EXM_MRI"], traitement="TRT_ALG_INFILTRATION_TRANSFORAMINALE", danger="Low",
        icone=1219, nom="Conflit disco-radiculaire",
        description="L'IRM montre une hernie discale au contact de la racine douloureuse."),
    "SYM_ALG_NEVROME_DOULOUREUX": dict(
        examens=["EXM_PHYSICAL_AND_VISUAL_EXAMINATION"], traitement="TRT_ALG_CRYONEUROLYSE",
        danger="Low", icone=1753, nom="Névrome cicatriciel douloureux",
        description="Point gâchette sur la cicatrice reproduisant la douleur neuropathique."),
    "SYM_ALG_ARTHROSE_ZYGAPOPHYSAIRE": dict(
        examens=["EXM_X_RAY_BACK", "EXM_CT"], traitement="TRT_ALG_RADIOFREQUENCE_FACETTAIRE",
        danger="Low", icone=1217, nom="Arthrose zygapophysaire",
        description="L'imagerie montre une arthrose des articulations postérieures lombaires."),
    "SYM_ALG_NEVRALGIE_OCCIPITALE": dict(
        examens=["EXM_PHYSICAL_AND_VISUAL_EXAMINATION"], traitement="TRT_ALG_BLOC_ARNOLD",
        danger="Low", icone=1759, nom="Névralgie occipitale",
        description="Douleur reproduite par la pression du point d'émergence du grand nerf occipital."),
}

# ---------------------------------------------------------------------------
# Pathologies
# ---------------------------------------------------------------------------
# signes : (symptôme secondaire du jeu de base, probabilité en %)
# examens_en_plus : explorations proposées en plus de celles déduites des signes.
# consultation=True : le patient peut venir à pied en consultation ;
# False : il arrive par les urgences et est hospitalisé.
PATHOLOGIES = {
    "DIA_ALG_BRUCELLOSE": dict(
        service=IM, principal="SYM_ALG_WRIGHT_POSITIF", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=4, paiement=700, icone=1139,
        signes=[("SYM_FEVER", 90), ("SYM_NIGHT_SWEATS", 80), ("SYM_MUSCLES_AND_JOINTS_PAIN", 80),
                ("SYM_FATIGUE", 70), ("SYM_HEADACHE", 40), ("SYM_WEIGHT_LOSS", 40),
                ("SYM_LOSS_OF_APETITE", 40)],
        examens_en_plus=["EXM_BLOOD_TEST_SAMPLING", "EXM_CBC_SAMPLING", "EXM_CRP"],
        en_plus=["TRT_ANTIPYRETICS", "TRT_REST", "TRT_HOME_TREATMENT"],
        nom="Brucellose",
        description="Fièvre sudoro-algique transmise par le lait cru et les fromages frais non "
                    "pasteurisés ou par contact avec le bétail. Très fréquente dans les Hauts Plateaux."),
    "DIA_ALG_LEISHMANIOSE_VISCERALE": dict(
        service=IM, principal="SYM_ALG_LEISHMANIES_MYELOGRAMME", frequence="OCCURRENCE_RARE",
        consultation=False, duree=6, paiement=1500, icone=1035,
        signes=[("SYM_FEVER", 90), ("SYM_ANEMIA", 80), ("SYM_ABDOMINAL_SWELLING", 70),
                ("SYM_WEIGHT_LOSS", 70), ("SYM_PALE_SKIN", 60), ("SYM_FATIGUE", 70),
                ("SYM_LEUKOPENIA", 50)],
        examens_en_plus=["EXM_USG"],
        en_plus=["TRT_HOSPITALIZATION_NORMAL", "TRT_ANTIPYRETICS"],
        nom="Leishmaniose viscérale (kala-azar)",
        description="Parasitose transmise par le phlébotome, surtout chez l'enfant dans le nord du "
                    "pays (Kabylie). Fièvre prolongée, pâleur et grosse rate ; traitement par antimoniés."),
    "DIA_ALG_TUBERCULOSE_PULMONAIRE": dict(
        service=IM, principal="SYM_ALG_BK_CRACHATS", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=6, paiement=900, icone=1149,
        signes=[("SYM_SPUTUM_COUGH", 90), ("SYM_NIGHT_SWEATS", 70), ("SYM_WEIGHT_LOSS", 70),
                ("SYM_FEVER", 60), ("SYM_FATIGUE", 60), ("SYM_LUNG_FINDINGS", 60),
                ("SYM_HEMOPTYSIS", 25)],
        en_plus=["TRT_HOME_TREATMENT"],
        nom="Tuberculose pulmonaire commune",
        description="Tuberculose pulmonaire à microscopie positive. Déclaration obligatoire et "
                    "traitement gratuit par le programme national ; suivi au service de "
                    "contrôle des maladies respiratoires."),
    "DIA_ALG_FIEVRE_TYPHOIDE": dict(
        service=IM, principal="SYM_ALG_HEMOCULTURE_TYPHI", frequence="OCCURRENCE_UNCOMMON",
        consultation=False, duree=4, paiement=1200, icone=1141,
        signes=[("SYM_HYPERPYREXIA", 70), ("SYM_HEADACHE", 70), ("SYM_ABDOMINAL_PAIN", 60),
                ("SYM_DIARRHEA", 40), ("SYM_CONSTIPATION", 30), ("SYM_FATIGUE", 70),
                ("SYM_CONFUSION", 20)],
        en_plus=["TRT_HOSPITALIZATION_NORMAL", "TRT_INTRAVENOUS_INFUSION", "TRT_ANTIPYRETICS"],
        nom="Fièvre typhoïde",
        description="Salmonellose transmise par l'eau ou les aliments souillés, avec des pics en été. "
                    "Fièvre en plateau, tuphos et troubles digestifs. Maladie à déclaration obligatoire."),
    "DIA_ALG_KYSTE_HYDATIQUE_FOIE": dict(
        service=CG, principal="SYM_ALG_KYSTE_HYDATIQUE_FOIE", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=5, paiement=2800, icone=1095,
        signes=[("SYM_ABDOMINAL_PAIN", 80), ("SYM_ABDOMINAL_SWELLING", 40), ("SYM_NAUSEA", 40),
                ("SYM_LFT_HIGH_LEVEL", 30), ("SYM_JAUNDICE", 15)],
        examens_en_plus=["EXM_SEROLOGY_TESTING_SAMPLING"],
        en_plus=["TRT_HOSPITALIZATION_NORMAL", "TRT_ANTIPARASITIC_DRUGS"],
        nom="Kyste hydatique du foie",
        description="Échinococcose due au ténia du chien, endémique dans les régions d'élevage ovin. "
                    "Le traitement est chirurgical, encadré par l'albendazole."),
    "DIA_ALG_KYSTE_HYDATIQUE_POUMON": dict(
        service=IM, principal="SYM_ALG_KYSTE_HYDATIQUE_POUMON", frequence="OCCURRENCE_UNCOMMON",
        consultation=False, duree=5, paiement=3000, icone=1191,
        signes=[("SYM_DRY_COUGH", 70), ("SYM_CHEST_PAIN", 60), ("SYM_DYSPNEA", 40),
                ("SYM_HEMOPTYSIS", 30), ("SYM_FEVER", 20)],
        examens_en_plus=["EXM_SEROLOGY_TESTING_SAMPLING"],
        en_plus=["TRT_HOSPITALIZATION_NORMAL", "TRT_ANTIPARASITIC_DRUGS"],
        nom="Kyste hydatique du poumon",
        description="Deuxième localisation de l'hydatidose après le foie, fréquente chez l'enfant. "
                    "Vomique possible en cas de rupture ; traitement chirurgical."),
    "DIA_ALG_ENVENIMATION_SCORPIONIQUE": dict(
        service=URG, principal="SYM_ALG_PIQURE_SCORPION", frequence="OCCURRENCE_UNCOMMON",
        consultation=True, duree=1, paiement=600, icone=1051,
        signes=[("SYM_PAIN", 90), ("SYM_SWEATING", 70), ("SYM_VOMITING", 50),
                ("SYM_TACHYCARDIA", 50), ("SYM_HYPERTENSION", 30)],
        en_plus=["TRT_HOSPITALIZATION_OBSERVATION", "TRT_INTRAVENOUS_INFUSION"],
        nom="Envenimation scorpionique",
        description="Piqûre de scorpion, surtout l'été dans le Sud et les Hauts Plateaux. La plupart "
                    "des cas sont simples, mais l'enfant peut faire une défaillance cardiaque : "
                    "surveillance aux urgences."),
    "DIA_ALG_MORSURE_CHIEN": dict(
        service=URG, principal="SYM_ALG_EXPOSITION_RABIQUE", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=1, paiement=400, icone=1755,
        signes=[("SYM_OPEN_WOUND", 90), ("SYM_PAIN", 80), ("SYM_BLEEDING_FROM_THE_WOUND", 40),
                ("SYM_ANXIETY", 40)],
        en_plus=["TRT_ANTISEPTICS", "TRT_ANTIBIOTICS", "TRT_BANDAGE"],
        nom="Morsure de chien (exposition rabique)",
        description="Morsure par un chien errant ou non vacciné. La rage reste présente en Algérie : "
                    "toute morsure profonde impose une sérovaccination."),
    "DIA_ALG_BRULURE_GRAVE": dict(
        service=URG, principal="SYM_ALG_BRULURE_ETENDUE", frequence="OCCURRENCE_RARE",
        consultation=True, duree=1, paiement=300, icone=1051,
        signes=[("SYM_PAIN", 100), ("SYM_DEHYDRATION", 60), ("SYM_TACHYCARDIA", 50),
                ("SYM_ANXIETY", 40)],
        en_plus=["TRT_ANALGESICS", "TRT_INTRAVENOUS_INFUSION", "TRT_BANDAGE"],
        nom="Brûlure grave (à évacuer)",
        description="Brûlure domestique (bouteille de gaz, chauffe-bain, eau bouillante) trop étendue "
                    "pour le CHU : mise en condition puis évacuation vers un centre des grands brûlés."),
    "DIA_ALG_VALVULOPATHIE_RHUMATISMALE": dict(
        service=CARDIO, principal="SYM_ALG_VALVULOPATHIE_RHUMATISMALE", frequence="OCCURRENCE_UNCOMMON",
        consultation=True, duree=5, paiement=1500, icone=1289,
        signes=[("SYM_DYSPNEA", 80), ("SYM_FATIGUE", 70), ("SYM_PALPITATIONS", 60),
                ("SYM_IRREGULAR_HEARTBEAT", 50), ("SYM_EDEMA", 30), ("SYM_HEMOPTYSIS", 10)],
        en_plus=["TRT_DIURETICS", "TRT_CLOT_PREVENTING_DRUGS", "TRT_BETA_BLOCKERS"],
        nom="Valvulopathie rhumatismale (à évacuer)",
        description="Séquelle d'un rhumatisme articulaire aigu mal traité dans l'enfance. "
                    "L'indication chirurgicale impose une évacuation vers un service de chirurgie cardiaque."),
    "DIA_ALG_CARDIOPATHIE_CONGENITALE": dict(
        service=CARDIO, principal="SYM_ALG_CARDIOPATHIE_CONGENITALE", frequence="OCCURRENCE_RARE",
        consultation=True, duree=5, paiement=1200, icone=1289,
        signes=[("SYM_DYSPNEA", 70), ("SYM_FATIGUE", 60), ("SYM_TACHYCARDIA", 40),
                ("SYM_CYANOSIS", 30), ("SYM_WEIGHT_LOSS", 30)],
        en_plus=["TRT_DIURETICS"],
        nom="Cardiopathie congénitale (à évacuer)",
        description="Shunt intracardiaque découvert tardivement. La fermeture chirurgicale ou "
                    "percutanée se fait dans un centre spécialisé, parfois à l'étranger."),
    "DIA_ALG_TUMEUR_CEREBRALE": dict(
        service=NEURO, principal="SYM_ALG_PROCESSUS_EXPANSIF", frequence="OCCURRENCE_RARE",
        consultation=True, duree=5, paiement=1500, icone=1753,
        signes=[("SYM_HEADACHE", 90), ("SYM_VOMITING", 40), ("SYM_SEIZURES", 30),
                ("SYM_HEMIPARESIS", 30), ("SYM_BLURRED_VISION", 30), ("SYM_CONFUSION", 20)],
        en_plus=["TRT_CORTICOSTEROIDS", "TRT_ANALGESICS"],
        nom="Tumeur cérébrale (à évacuer)",
        description="Processus expansif intracrânien. Après bilan et mise sous corticoïdes, le "
                    "patient est adressé en neurochirurgie puis au centre anti-cancer."),
    "DIA_ALG_PIED_DIABETIQUE": dict(
        service=ORTHO, principal="SYM_ALG_OSTEITE_PIED_DIABETIQUE", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=5, paiement=3000, icone=1221,
        signes=[("SYM_SWELLING_FOOT", 80), ("SYM_INFECTED_WOUND", 70), ("SYM_PAIN", 50),
                ("SYM_FEVER", 40), ("SYM_REDNESS_OF_SKIN", 50)],
        en_plus=["TRT_HOSPITALIZATION_NORMAL", "TRT_INTRAVENOUS_ANTIBIOTICS"],
        nom="Pied diabétique infecté",
        description="Complication du diabète, très fréquent en Algérie : mal perforant plantaire "
                    "compliqué d'ostéite. Parage chirurgical et antibiothérapie."),
    # --- Réanimation (hospitalisation en réanimation) ---
    "DIA_ALG_INTOX_ORGANOPHOSPHORES": dict(
        service=IM, principal="SYM_ALG_CHOLINESTERASES_EFFONDREES", frequence="OCCURRENCE_UNCOMMON",
        consultation=False, duree=3, paiement=2500, icone=1203,
        signes=[("SYM_SWEATING", 80), ("SYM_VOMITING", 60), ("SYM_BRADYCARDIA", 60),
                ("SYM_BREATHING_DIFFICULTIES", 60), ("SYM_DIARRHEA", 50), ("SYM_SPASMS", 40),
                ("SYM_CONFUSION", 40)],
        en_plus=["TRT_HOSPITALIZATION_ICU", "TRT_OXYGENOTHERAPY"],
        nom="Intoxication aux organophosphorés",
        description="Intoxication par un insecticide agricole, accidentelle ou volontaire. "
                    "Syndrome muscarinique et nicotinique ; atropine à fortes doses en réanimation."),
    "DIA_ALG_INTOX_ALPHA_CHLORALOSE": dict(
        service=IM, principal="SYM_ALG_ALPHA_CHLORALOSE", frequence="OCCURRENCE_UNCOMMON",
        consultation=False, duree=2, paiement=2000, icone=1203,
        signes=[("SYM_SEIZURES", 60), ("SYM_CONFUSION", 60), ("SYM_SPASMS", 50),
                ("SYM_UNCONSCIOUSNESS", 40), ("SYM_VOMITING", 30)],
        en_plus=["TRT_HOSPITALIZATION_ICU", "TRT_ARTIFICIAL_VENTILATION"],
        nom="Intoxication à l'alpha-chloralose",
        description="Ingestion de raticide, surtout chez l'adolescent et l'adulte jeune. Coma "
                    "hypertonique et convulsions ; évolution favorable sous réanimation."),
    "DIA_ALG_SCORPION_GRAVE": dict(
        service=IM, principal="SYM_ALG_OAP_SCORPIONIQUE", frequence="OCCURRENCE_RARE",
        consultation=False, duree=2, paiement=3000, icone=1289,
        signes=[("SYM_DYSPNEA", 90), ("SYM_PAIN", 70), ("SYM_SWEATING", 70),
                ("SYM_TACHYCARDIA", 70), ("SYM_VOMITING", 60), ("SYM_HYPOTENSION", 40),
                ("SYM_CYANOSIS", 30)],
        en_plus=["TRT_HOSPITALIZATION_ICU", "TRT_OXYGENOTHERAPY", "TRT_DIURETICS"],
        nom="Envenimation scorpionique grave (classe III)",
        description="Défaillance cardiaque et œdème pulmonaire après une piqûre de scorpion, surtout "
                    "chez l'enfant. Prise en charge en réanimation."),
    # --- CTD (centre de traitement de la douleur, tenu par les A/R) ---
    "DIA_ALG_RADICULALGIE_CHRONIQUE": dict(
        service=CTD, principal="SYM_ALG_CONFLIT_DISCO_RADICULAIRE", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=10, paiement=1200, icone=1219,
        signes=[("SYM_BACK_PAIN", 90), ("SYM_SEVERE_LEG_PAIN", 60), ("SYM_NUMBNESS", 60),
                ("SYM_WALKING_DIFFICULTIES", 40), ("SYM_SLEEPING_DIFFICULTIES", 40),
                ("SYM_DEPRESSION", 20)],
        en_plus=["TRT_ANALGESICS", "TRT_REHABILITATION"],
        nom="Lombosciatique chronique",
        description="Radiculalgie chronique sur hernie discale, résistante au traitement médical. "
                    "Indication d'infiltration transforaminale."),
    "DIA_ALG_NEVROME_CICATRICIEL": dict(
        service=CTD, principal="SYM_ALG_NEVROME_DOULOUREUX", frequence="OCCURRENCE_UNCOMMON",
        consultation=True, duree=10, paiement=1400, icone=1753,
        signes=[("SYM_PAIN", 90), ("SYM_NUMBNESS", 40), ("SYM_SLEEPING_DIFFICULTIES", 40),
                ("SYM_ANXIETY", 30)],
        en_plus=["TRT_ANALGESICS"],
        nom="Douleur neuropathique post-chirurgicale",
        description="Douleur chronique sur névrome cicatriciel après une chirurgie (hernie inguinale, "
                    "thoracotomie…). Indication de cryoneurolyse."),
    "DIA_ALG_LOMBALGIE_FACETTAIRE": dict(
        service=CTD, principal="SYM_ALG_ARTHROSE_ZYGAPOPHYSAIRE", frequence="OCCURRENCE_COMMON",
        consultation=True, duree=10, paiement=1300, icone=1217,
        signes=[("SYM_BACK_PAIN", 90), ("SYM_STIFFNESS_OF_THE_BACK", 70),
                ("SYM_SLEEPING_DIFFICULTIES", 30)],
        en_plus=["TRT_ANALGESICS", "TRT_EXERCISE"],
        nom="Lombalgie chronique facettaire",
        description="Lombalgie mécanique chronique d'origine articulaire postérieure. Indication "
                    "de thermocoagulation par radiofréquence."),
    "DIA_ALG_NEVRALGIE_ARNOLD": dict(
        service=CTD, principal="SYM_ALG_NEVRALGIE_OCCIPITALE", frequence="OCCURRENCE_UNCOMMON",
        consultation=True, duree=10, paiement=700, icone=1759,
        signes=[("SYM_HEADACHE", 90), ("SYM_NECK_PAIN", 70), ("SYM_STIFFNESS_OF_THE_NECK", 40),
                ("SYM_PHOTOPHOBIA", 20)],
        en_plus=["TRT_ANALGESICS"],
        nom="Névralgie d'Arnold",
        description="Céphalée occipitale en éclair irradiant vers le vertex. Indication de bloc du "
                    "grand nerf occipital."),
}

# ---------------------------------------------------------------------------
# Services créés par le mod
# ---------------------------------------------------------------------------
SERVICES = {
    "DPT_ALG_CTD": dict(
        nom="CTD (centre de traitement de la douleur)",
        specialite="SKILL_DOC_SPEC_ANESTHESIOLOGY",
        bureau="ROOM_TYPE_ALG_CTD_OFFICE", tag_bureau="alg_ctd_office",
        nom_bureau="Bureau du CTD",
        description_bureau="Consultation et gestes antalgiques (infiltrations, blocs, cryoneurolyse, "
                           "radiofréquence) réalisés par les anesthésistes-réanimateurs.",
        bureau_hospit="ROOM_TYPE_ALG_CTD_INPATIENT_OFFICE", tag_bureau_hospit="alg_ctd_inpatient_office",
        nom_bureau_hospit="Bureau médical du CTD (hospitalisation)",
        description_bureau_hospit="Bureau des médecins pour les patients du CTD hospitalisés.",
        poids_patients=20, icone=423, ordre=95, nom_fichier="CTD"),
}

# ---------------------------------------------------------------------------
# Les deux réanimations (copie de la réanimation du jeu de base, voir
# outils/modele_reanimation.xml.in). DPT_ICU est remplacé pour être tenu par les A/R.
# Le tri des patients entre les deux réas est fait par le plugin (dossier plugin/).
# autres_specialites : le jeu lit la 1re pour les médecins « diagnostic avancé » et la 2e
# (la 3e pour un service avec chirurgiens) pour l'embauche des « anesthésistes » : au moins 2.
# ---------------------------------------------------------------------------
REANIMATIONS = {
    "DPT_ICU": dict(
        verrou="true", ordre=30, nom_fichier="ReaAR",
        specialite="SKILL_DOC_SPEC_ANESTHESIOLOGY",
        autres_specialites=["SKILL_DOC_SPEC_ADVANCED_DIAGNOSIS", "SKILL_DOC_SPEC_ANESTHESIOLOGY", "SKILL_DOC_SPEC_CRITICAL_CARE"]),
    "DPT_ALG_REA_MEDICALE": dict(
        verrou="false", ordre=31, nom_fichier="ReaMedicale",
        nom="Réanimation médicale",
        specialite="SKILL_DOC_SPEC_CRITICAL_CARE",
        autres_specialites=["SKILL_DOC_SPEC_ADVANCED_DIAGNOSIS", "SKILL_DOC_SPEC_CRITICAL_CARE"]),
}

# ---------------------------------------------------------------------------
# Radiologie : service (patients hospitalisés) et unité des urgences (externes des UMC).
# Radiologues = médecins (spécialité ci-dessous) ; MIMSP = personnel radio du jeu.
# Les salles listées sont facultatives ; la salle de radio et la salle d'attente sont obligatoires.
# ---------------------------------------------------------------------------
SPECIALITE_RADIOLOGIE = dict(
    id="SKILL_ALG_DOC_SPEC_RADIOLOGIE", nom="Radiologie",
    description="Le radiologue interprète et valide les examens d'imagerie : scanner, IRM, angiographie, radiographies.")

# Spécialisation AMAR des infirmiers (posée par le plugin sur la moitié des candidats du bloc)
SPECIALITE_AMAR = dict(
    id="SKILL_ALG_NURSE_SPEC_AMAR", nom="AMAR (anesthésie-réanimation)", parent=None, icone=2400,
    description="L'AMAR (assistant médical en anesthésie-réanimation) prépare l'anesthésie et surveille le patient au bloc, avec le médecin A/R.")

# ---------------------------------------------------------------------------
# Horaires du CHU : journée 8 h - 16 h, garde 16 h - 8 h (le plugin gère la récupération)
# (heure de début, heure de fin) ; les autres horaires du jeu restent ceux du jeu de base.
# ---------------------------------------------------------------------------
HORAIRES = {
    "SCHEDULE_OPENING_HOURS_STAFF": (8, 16),
    "SCHEDULE_OPENING_HOURS_STAFF_NIGHT": (16, 8),
    "SCHEDULE_OPENING_HOURS_PATIENTS": (8, 15),        # consultations : derniers patients à 15 h
    "SCHEDULE_SHIFT_CHANGE_MORNING": (8, 8.5),
    "SCHEDULE_SHIFT_CHANGE_EVENING": (16, 16.5),
    "SCHEDULE_NURSE_PILLS_EVENING": (14.5, 15.5),      # avant la relève de 16 h
    "SCHEDULE_PATIENTS_PILLS_EVENING": (14, 15.5),
}

SALLE_LECTURE = dict(
    id="ROOM_TYPE_ALG_SALLE_LECTURE", nom="Salle d'interprétation",
    description="Bureau des radiologues : ils y lisent et valident les examens d'imagerie. Un ordinateur par radiologue.")

RADIOLOGIES = {
    "DPT_RADIOLOGY": dict(
        verrou="false", ordre=10, nom_fichier="Radiologie",
        salles=[("ROOM_TYPE_ALG_SALLE_LECTURE", 0, 2), ("ROOM_TYPE_CLEANING_CLOSET", 0, 1),
                ("ROOM_TYPE_ANGIOGRAPHY_ROOM", 0, 1), ("ROOM_TYPE_CT_ROOM", 0, 1), ("ROOM_TYPE_MRI_ROOM", 0, 1),
                ("ROOM_TYPE_RADIO_CARDIO_UNIT", 0, 1), ("ROOM_TYPE_RADIO_SONO_UNIT", 0, 1)]),
    "DPT_ALG_RADIO_URGENCES": dict(
        verrou="false", ordre=11, nom_fichier="RadioUrgences",
        nom="Radiologie des urgences",
        salles=[("ROOM_TYPE_ALG_SALLE_LECTURE", 0, 1), ("ROOM_TYPE_CLEANING_CLOSET", 0, 1),
                ("ROOM_TYPE_CT_ROOM", 0, 1), ("ROOM_TYPE_RADIO_SONO_UNIT", 0, 1)]),
}

# ---------------------------------------------------------------------------
# Messages des règles du CHU (affichés par le plugin)
# ---------------------------------------------------------------------------
MESSAGES_REGLES = {
    "ALG_REGLE_CHEF_PROFESSEUR": "Seul un Professeur peut être chef de service.",
    "ALG_REGLE_INTERNE": "L'interne travaille aux UMC, ou de garde la nuit dans les autres services.",
    "ALG_REGLE_PROFESSEUR_GARDE": "Le Professeur ne prend pas de garde.",
    "ALG_REGLE_PROFESSEUR_CONSULTATION": "Dans ce service, le Professeur travaille en consultation spécialisée.",
    "ALG_REGLE_TRAUMA_AR": "Le centre de trauma des UMC est tenu par les anesthésistes-réanimateurs.",
    "ALG_REGLE_REA_AR": "La réanimation chirurgicale est tenue par les anesthésistes-réanimateurs.",
    "ALG_REGLE_REA_MED": "La réanimation médicale est tenue par les réanimateurs médicaux.",
    "ALG_REGLE_CTD_AR": "Le CTD est tenu par les anesthésistes-réanimateurs.",
    "ALG_REGLE_RADIO_INTERNE": "Pas d'interne en radiologie : le premier grade est Résident.",
    "ALG_REGLE_RADIO_RADIOLOGUE": "En radiologie, seuls les radiologues peuvent occuper un poste de médecin.",
    "ALG_REGLE_RADIO_URGENCES": "La radiologie des urgences est tenue par des Résidents et des Maîtres-assistants.",
    "ALG_REGLE_GARDE_COMPOSITION": "Une garde compte au plus 1 interne, 3 résidents et 1 MAHU ou MC.",
    "ALG_REGLE_GARDE_COMMENCEE": "La garde de ce jour a déjà commencé.",
    "NOTIF_ALG_SERVICE_SANS_PROFESSEUR": "Service fermé : pas de Professeur",
    "NOTIF_ALG_SERVICE_SANS_PROFESSEUR_TEXT": "<i>{1}</i> ne peut pas ouvrir sans un Professeur. "
                                              "Embauchez un Professeur : il deviendra chef de service.",
}

# ---------------------------------------------------------------------------
# Textes du jeu de base renommés à l'algérienne (langue française du jeu)
# ---------------------------------------------------------------------------
RENOMMAGES = {
    # Hiérarchie hospitalo-universitaire
    "DOCTOR_LEVEL_1": "Interne",
    "DOCTOR_LEVEL_2": "Résident",
    "DOCTOR_LEVEL_3": "Maître-assistant",
    "DOCTOR_LEVEL_4": "Maître de conférences",
    "DOCTOR_LEVEL_5": "Professeur",
    # Paramédicaux : ATS, ISP (avec spécialisations), IBOSP et AMAR au bloc, MIMSP et LSP
    "NURSE": "Paramédical",
    "NURSES": "Paramédicaux",
    "OCCUPATION_NURSE": "Paramédical",
    "NURSE_LEVEL_1": "ATS (aide-soignant)",
    "NURSE_LEVEL_2": "ISP (infirmier de santé publique)",
    "NURSE_LEVEL_3": "ISP principal",
    "SKILL_NURSE_QUALIF_PATIENT_CARE": "Soins aux patients",
    "SKILL_NURSE_QUALIF_PATIENT_CARE_DESCRIPTION": "Soins de base et soins infirmiers aux patients.",
    "SKILL_NURSE_SPEC_CLINICAL_SPECIALIST": "ISP spécialisé (clinique)",
    "SKILL_NURSE_SPEC_CLINICAL_SPECIALIST_DESCRIPTION": "L'ISP spécialisé repère l'apparition des symptômes chez le patient.",
    "SKILL_NURSE_SPEC_RECEPTIONIST": "Accueil et orientation",
    "SKILL_NURSE_SPEC_MEDICAL_SURGERY": "Bloc opératoire (IBOSP)",
    "SKILL_NURSE_SPEC_MEDICAL_SURGERY_DESCRIPTION": "L'IBOSP (infirmier de bloc opératoire de santé publique) est instrumentiste au bloc. Les AMAR ont aussi cette compétence de bloc.",
    "SURGERY_NURSE": "Équipe du bloc (IBOSP / AMAR)",
    "SURGERY_NURSES": "Équipe du bloc (IBOSP / AMAR)",
    "EMPL_ROLE_SURGERY_NURSE": "Bloc opératoire (IBOSP / AMAR)",
    "LAB_TECHNOLOGIST": "Technicien (MIMSP / LSP)",
    "LAB_TECHNOLOGISTS": "Techniciens (MIMSP / LSP)",
    "OCCUPATION_LAB_SPECIALIST": "Technicien",
    "SKILL_LAB_SPECIALIST_QUALIF_SCIENCE_EDUCATION": "Laboratoire (LSP)",
    "SKILL_LAB_SPECIALIST_QUALIF_SCIENCE_EDUCATION_DESCRIPTION": "Le LSP (laborantin de santé publique) fait les analyses du laboratoire.",
    "SKILL_LAB_SPECIALIST_SPEC_BIOCHEMISTRY": "Biochimie avancée (LSP)",
    # Services du CHU
    "DPT_EMERGENCY": "UMC (Urgences médico-chirurgicales)",
    "DPT_GENERAL_SURGERY_DEPARTMENT": "Service de chirurgie générale",
    "DPT_INTERNAL_MEDICINE_DEPARTMENT": "Service de médecine interne",
    "DPT_ORTHOPAEDICS_AND_TRAUMATOLOGY": "Service d'orthopédie et traumatologie",
    "DPT_CARDIOLOGY": "Service de cardiologie",
    "DPT_NEUROLOGY": "Service de neurologie",
    "DPT_RADIOLOGY": "Service de radiologie",
    "LAB_TECHNOLOGIST_RADIOLOGIST": "MIMSP (manipulateur en imagerie)",
    "LAB_TECHNOLOGIST_RADIOLOGISTS": "MIMSP",
    "SKILL_LAB_SPECIALIST_SPEC_RADIOLOGY": "Manipulation en imagerie (MIMSP)",
    "SKILL_LAB_SPECIALIST_SPEC_RADIOLOGY_DESCRIPTION": "Le MIMSP (manipulateur en imagerie médicale de santé publique) fait tourner les appareils de radiologie. Il fait seul la radio du thorax ; les autres examens sont validés par un radiologue.",
    "DPT_LAB": "Laboratoire central",
    # Anesthésie-réanimation
    "DPT_ICU": "Réanimation chirurgicale (département A/R)",
    "ROOM_TYPE_TRAUMA_CENTER": "Centre de trauma (déchocage, A/R)",
    "SKILL_DOC_SPEC_ANESTHESIOLOGY": "Anesthésie-Réanimation",
    "SKILL_DOC_SPEC_CRITICAL_CARE": "Réanimation médicale",
    # Gardes
    "HIRING_SHIFT_DAY_CLINIC": "Jour : consultations",
    "HIRING_SHIFT_NIGHT_CLINIC": "Garde : consultations",
    "HIRING_SHIFT_DAY_HOSPITALIZATION": "Jour : hospitalisation",
    "HIRING_SHIFT_NIGHT_CLINIC_HOSPITALIZATION": "Garde : hospitalisation",
    "NO_NIGHT_SHIFT_WITHOUT_EMERGENCY": "Pas de garde dans les services sans garde aux UMC.",
    "NOTIF_NIGHT_CLINIC_CLOSED_TEXT": "Sans médecin de garde, les consultations ne fonctionnent plus que de jour.",
}

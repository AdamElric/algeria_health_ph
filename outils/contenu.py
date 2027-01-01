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
    "NURSE_LEVEL_1": "Élève paramédical",
    "NURSE_LEVEL_2": "Infirmier de santé publique",
    "NURSE_LEVEL_3": "Infirmier major",
    # Services du CHU
    "DPT_EMERGENCY": "UMC (Urgences médico-chirurgicales)",
    "DPT_ICU": "Réanimation",
    "DPT_GENERAL_SURGERY_DEPARTMENT": "Service de chirurgie générale",
    "DPT_INTERNAL_MEDICINE_DEPARTMENT": "Service de médecine interne",
    "DPT_ORTHOPAEDICS_AND_TRAUMATOLOGY": "Service d'orthopédie et traumatologie",
    "DPT_CARDIOLOGY": "Service de cardiologie",
    "DPT_NEUROLOGY": "Service de neurologie",
    "DPT_RADIOLOGY": "Service d'imagerie médicale",
    "DPT_LAB": "Laboratoire central",
    # Gardes
    "HIRING_SHIFT_DAY_CLINIC": "Jour : consultations",
    "HIRING_SHIFT_NIGHT_CLINIC": "Garde : consultations",
    "HIRING_SHIFT_DAY_HOSPITALIZATION": "Jour : hospitalisation",
    "HIRING_SHIFT_NIGHT_CLINIC_HOSPITALIZATION": "Garde : hospitalisation",
    "NO_NIGHT_SHIFT_WITHOUT_EMERGENCY": "Pas de garde dans les services sans garde aux UMC.",
    "NOTIF_NIGHT_CLINIC_CLOSED_TEXT": "Sans médecin de garde, les consultations ne fonctionnent plus que de jour.",
}

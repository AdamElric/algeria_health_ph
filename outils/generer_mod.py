# -*- coding: utf-8 -*-
"""Génère les fichiers XML du mod dans CHU_Algerie/Database à partir de contenu.py.

Usage :  python outils/generer_mod.py
Vérifie aussi que chaque identifiant du jeu de base utilisé existe
(liste dans donnees_jeu_de_base.json, extraite des fichiers du jeu sans DLC).
"""
import json
import os
import sys
from xml.sax.saxutils import escape

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import contenu as C  # noqa: E402

RACINE = os.path.join(os.path.dirname(ICI), "CHU_Algerie")
DB = os.path.join(RACINE, "Database")
BASE = json.load(open(os.path.join(ICI, "donnees_jeu_de_base.json"), encoding="utf-8"))

ENTETE = "<?xml version='1.0' encoding='UTF-8' standalone='no'?>\n<!-- Fichier généré par outils/generer_mod.py : modifier outils/contenu.py puis relancer le script. -->\n<Database>\n"
PIED = "</Database>\n"

erreurs, avertissements = [], []


def ecrire(chemin, corps):
    chemin = os.path.join(DB, chemin)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTETE + corps + PIED)


# ---------------------------------------------------------------- vérifications
sym_mod = set(C.SYMPTOMES_PRINCIPAUX)
trt_mod = set(C.TRAITEMENTS)
exams_base = set(BASE["examinations"])
trt_base = set(BASE["treatments"])
sym_base = BASE["symptoms"]


def verifier_exam(e, ou):
    if e not in exams_base:
        erreurs.append(f"{ou} : examen inconnu {e}")


def verifier_trt(t, ou):
    if t not in trt_base and t not in trt_mod:
        erreurs.append(f"{ou} : traitement inconnu {t}")


def verifier_sym(s, ou):
    if s not in sym_base:
        erreurs.append(f"{ou} : symptôme inconnu {s}")
    elif sym_base[s]["main"]:
        erreurs.append(f"{ou} : {s} est un symptôme principal d'une autre maladie")


# ---------------------------------------------------------------- traitements
def traitement_xml(tid, t):
    d = t["modele"]
    if d == "prescription":
        proc = """            <StaffSelectionRules>REQUIRED_ROOM_OR_DEFAULT_ROOM</StaffSelectionRules>
            <RequiredDoctorQualificationList>
                <SkillRef>SKILL_DOC_QUALIF_GENERAL_MEDICINE</SkillRef>
            </RequiredDoctorQualificationList>
            <RequiredRoomTags>
                <Tag>receipt</Tag>
            </RequiredRoomTags>
            <ProcedureScript>ProcedureScriptTreatmentPrescription</ProcedureScript>
            <AnimationSetupSitting>
                <AnimationNameIn>sit_doc_recommendation_in</AnimationNameIn>
                <AnimationNameIdle>sit_doc_recommendation_idle</AnimationNameIdle>
                <AnimationNameOut>sit_doc_recommendation_out</AnimationNameOut>
            </AnimationSetupSitting>
            <DressLevel>FULL</DressLevel>
            <DressLevelAfter>FULL</DressLevelAfter>"""
        type_, gene, extra = "PRESCRIPTION", "None", ""
    elif d == "ordonnance":
        proc = """            <StaffSelectionRules>REQUIRED_ROOM_OR_DEFAULT_ROOM</StaffSelectionRules>
            <RequiredDoctorQualificationList>
                <SkillRef>SKILL_DOC_QUALIF_GENERAL_MEDICINE</SkillRef>
            </RequiredDoctorQualificationList>
            <RequiredEquipmentList>
                <RequiredEquipment>
                    <Tag>receipt</Tag>
                </RequiredEquipment>
            </RequiredEquipmentList>
            <RequiredRoomTags>
                <Tag>receipt</Tag>
            </RequiredRoomTags>
            <ProcedureScript>ProcedureScriptTreatmentReceipt</ProcedureScript>"""
        type_, gene, extra = "RECEIPT", "None", "        <PharmacyPickup>true</PharmacyPickup>\n"
    elif d == "soin":
        proc = """            <StaffSelectionRules>REQUIRED_ROOM_OR_DEFAULT_ROOM</StaffSelectionRules>
            <RequiredDoctorQualificationList>
                <SkillRef>SKILL_DOC_QUALIF_GENERAL_MEDICINE</SkillRef>
            </RequiredDoctorQualificationList>
            <RequiredEquipmentList>
                <RequiredEquipment>
                    <Tag>sit_exam</Tag>
                </RequiredEquipment>
                <RequiredEquipment>
                    <Tag>doc_equipment</Tag>
                </RequiredEquipment>
                <RequiredEquipment>
                    <Tag>clean_hands</Tag>
                </RequiredEquipment>
            </RequiredEquipmentList>
            <RequiredRoomTags>
                <Tag>examinations_basic_equipment</Tag>
            </RequiredRoomTags>
            <ProcedureScript>ProcedureScriptTreatmentProcedure</ProcedureScript>
            <AnimationSetupSitting>
                <AnimationNameIn>stand_treatment_in</AnimationNameIn>
                <AnimationNameIdle>stand_treatment_idle</AnimationNameIdle>
                <AnimationNameOut>stand_treatment_out</AnimationNameOut>
            </AnimationSetupSitting>
            <AnimationSetupLying>
                <AnimationNameIn>stand_treatment_in</AnimationNameIn>
                <AnimationNameIdle>stand_treatment_idle</AnimationNameIdle>
                <AnimationNameOut>stand_treatment_out</AnimationNameOut>
            </AnimationSetupLying>
            <DressLevel>FULL</DressLevel>
            <DressLevelAfter>FULL</DressLevelAfter>"""
        type_, gene, extra = "PROCEDURE", "Low", ""
    elif d == "geste_ar":
        tag = C.SERVICES["DPT_ALG_CTD"]["tag_bureau"]
        proc = f"""            <StaffSelectionRules>REQUIRED_ROOM_OR_DEFAULT_ROOM</StaffSelectionRules>
            <RequiredSkillsToPrescribe>
                <SkillRef>SKILL_DOC_SPEC_ANESTHESIOLOGY</SkillRef>
            </RequiredSkillsToPrescribe>
            <RequiredDoctorQualificationList>
                <SkillRef>SKILL_DOC_SPEC_ANESTHESIOLOGY</SkillRef>
            </RequiredDoctorQualificationList>
            <RequiredEquipmentList>
                <RequiredEquipment>
                    <Tag>doc_equipment</Tag>
                </RequiredEquipment>
                <RequiredEquipment>
                    <Tag>clean_hands</Tag>
                </RequiredEquipment>
            </RequiredEquipmentList>
            <RequiredRoomTags>
                <Tag>{tag}</Tag>
            </RequiredRoomTags>
            <ProcedureScript>ProcedureScriptTreatmentProcedure</ProcedureScript>
            <AnimationSetupSitting>
                <AnimationNameIn>stand_treatment_in</AnimationNameIn>
                <AnimationNameIdle>stand_treatment_idle</AnimationNameIdle>
                <AnimationNameOut>stand_treatment_out</AnimationNameOut>
            </AnimationSetupSitting>
            <AnimationSetupLying>
                <AnimationNameIn>stand_treatment_in</AnimationNameIn>
                <AnimationNameIdle>stand_treatment_idle</AnimationNameIdle>
                <AnimationNameOut>stand_treatment_out</AnimationNameOut>
            </AnimationSetupLying>
            <DressLevel>FULL</DressLevel>
            <DressLevelAfter>FULL</DressLevelAfter>"""
        type_, gene, extra = "PROCEDURE", "Medium", ""
    else:
        raise ValueError(d)
    return f"""
    <GameDBTreatment ID="{tid}">
        <AbbreviationLocID>{tid}_DESCRIPTION</AbbreviationLocID>
        <DiscomfortLevel>{gene}</DiscomfortLevel>
        <Procedure>
{proc}
        </Procedure>
        <TreatmentType>{type_}</TreatmentType>
{extra}        <Cost>{t['cout']}</Cost>
        <IconIndex>{t['icone']}</IconIndex>
        <DurationHours>0</DurationHours>
    </GameDBTreatment>
"""


# ---------------------------------------------------------------- symptômes
def symptome_xml(sid, s):
    for e in s["examens"]:
        verifier_exam(e, sid)
    verifier_trt(s["traitement"], sid)
    collapsus = ""
    if "collapsus" in s:
        cs, debut, fin = s["collapsus"]
        if cs not in sym_base:
            erreurs.append(f"{sid} : symptôme de collapsus inconnu {cs}")
        collapsus = f"""        <RiskOfCollapseStartHours>{debut}</RiskOfCollapseStartHours>
        <RiskOfCollapseEndHours>{fin}</RiskOfCollapseEndHours>
        <CollapseSymptomRef>{cs}</CollapseSymptomRef>
"""
    exams = "".join(f"            <ExaminationRef>{e}</ExaminationRef>\n" for e in s["examens"])
    return f"""
    <GameDBSymptom ID="{sid}">
        <DescriptionLocID>{sid}_DESCRIPTION</DescriptionLocID>
        <DiscomfortLevel>None</DiscomfortLevel>
        <PatientComplains>false</PatientComplains>
        <Hazard>{s['danger']}</Hazard>
        <PatientMobility>MOBILE</PatientMobility>
{collapsus}        <Examinations>
{exams}        </Examinations>
        <Treatments>
            <TreatmentRef>{s['traitement']}</TreatmentRef>
        </Treatments>
        <ShameLevel>0</ShameLevel>
        <IsMainSymptom>true</IsMainSymptom>
        <SpeechBubbleRef>BUBBLE_PLACEHOLDER</SpeechBubbleRef>
        <IconIndex>{s['icone']}</IconIndex>
    </GameDBSymptom>
"""


# ---------------------------------------------------------------- pathologies
def prelevement(e):
    """Les symptômes sont révélés par *_TESTING ; la maladie liste le *_SAMPLING."""
    if e.endswith("_TESTING"):
        s = e[: -len("_TESTING")] + "_SAMPLING"
        if s in exams_base:
            return s
    return e


def ajouter(liste, x):
    if x not in liste:
        liste.append(x)


def pathologie_xml(did, p):
    sp = C.SYMPTOMES_PRINCIPAUX[p["principal"]]
    exams = ["EXM_INTERVIEW", "EXM_PHYSICAL_AND_VISUAL_EXAMINATION"]
    trts = [sp["traitement"]]
    for s, _ in p["signes"]:
        verifier_sym(s, did)
        for e in sym_base.get(s, {}).get("exams", []):
            ajouter(exams, prelevement(e))
        for t in sym_base.get(s, {}).get("treatments", []):
            ajouter(trts, t)
    for e in p.get("examens_en_plus", []):
        ajouter(exams, e)
    for e in sp["examens"]:
        ajouter(exams, prelevement(e))
    ajouter(exams, "EXM_DIFFERENTIAL_DIAGNOSIS")
    for t in p["en_plus"]:
        ajouter(trts, t)
    if sp["traitement"] in BASE["treatments"] and "SURGERY" in sp["traitement"]:
        ajouter(trts, "TRT_HOSPITALIZATION_NORMAL")
    for e in exams:
        verifier_exam(e, did)
        if p["service"] in BASE["dept_exams"] and e not in BASE["dept_exams"][p["service"]]:
            avertissements.append(f"{did} : {e} n'est utilisé par aucune maladie de base de {p['service']}")
    for t in trts:
        verifier_trt(t, did)
        if t not in trt_mod and p["service"] in BASE["dept_treatments"] and t not in BASE["dept_treatments"][p["service"]]:
            avertissements.append(f"{did} : {t} n'est utilisé par aucune maladie de base de {p['service']}")
    if p["frequence"] not in BASE["occurrences"]:
        erreurs.append(f"{did} : fréquence inconnue {p['frequence']}")

    regles = "".join(f"""            <GameDBSymptomRules>
                <DayOfFirstOccurence>0</DayOfFirstOccurence>
                <ProbabilityPercent>{pr}</ProbabilityPercent>
                <GameDBSymptomRef>{s}</GameDBSymptomRef>
            </GameDBSymptomRules>
""" for s, pr in p["signes"])
    regles += f"""            <GameDBSymptomRules>
                <ProbabilityPercent>100</ProbabilityPercent>
                <GameDBSymptomRef>{p['principal']}</GameDBSymptomRef>
            </GameDBSymptomRules>
"""
    tags = "            <Tag>disease</Tag>\n" + ("            <Tag>clinic</Tag>\n" if p["consultation"] else "")
    return f"""
    <!-- {p['nom']} -->
    <GameDBMedicalCondition ID="{did}">
        <AbbreviationLocID>{did}_DESCRIPTION</AbbreviationLocID>
        <Duration>{p['duree']}</Duration>
        <OccurrenceRef>{p['frequence']}</OccurrenceRef>
        <Symptoms>
{regles}        </Symptoms>
        <Examinations>
{''.join(f'            <ExaminationRef>{e}</ExaminationRef>{chr(10)}' for e in exams)}        </Examinations>
        <Treatments>
{''.join(f'            <TreatmentRef>{t}</TreatmentRef>{chr(10)}' for t in trts)}        </Treatments>
        <IconIndex>{p['icone']}</IconIndex>
        <DepartmentRef>{p['service']}</DepartmentRef>
        <InsurancePayment>{p['paiement']}</InsurancePayment>
        <Tags>
{tags}        </Tags>
    </GameDBMedicalCondition>
"""


# ---------------------------------------------------------------- services
def salles_xml(svc):
    with open(os.path.join(ICI, "modele_bureau_consultation.xml.in"), encoding="utf-8") as f:
        a = f.read()
    with open(os.path.join(ICI, "modele_bureau_hospitalisation.xml.in"), encoding="utf-8") as f:
        b = f.read()
    a = (a.replace("ROOM_TYPE_INTERNAL_MEDICINE_OFFICE", svc["bureau"])
          .replace("<Tag>intern_workspace</Tag>", "")
          .replace("<Tag>internal_medicine_office</Tag>", f"<Tag>{svc['tag_bureau']}</Tag>")
          .replace("SKILL_DOC_SPEC_INTERNAL_MEDICINE", svc["specialite"]))
    b = (b.replace("ROOM_TYPE_INPATIENT_IM_OFFICE", svc["bureau_hospit"])
          .replace("<Tag>internal_medicine_office</Tag>", f"<Tag>{svc['tag_bureau']}</Tag>")
          .replace("<Tag>im_inpatient_office</Tag>", f"<Tag>{svc['tag_bureau_hospit']}</Tag>"))
    for x in (a, b):
        if "INTERNAL_MEDICINE" in x or "_IM_" in x:
            erreurs.append("modèle de salle mal adapté")
    return "\n" + a + "\n\n" + b + "\n"


def salle(ref, mini, maxi):
    return f"""            <GameDBDepartmentRoomRequirement>
                <RoomDatabaseEntryRef>{ref}</RoomDatabaseEntryRef>
                <MinCount>{mini}</MinCount>
                <MaxCount>{maxi}</MaxCount>
            </GameDBDepartmentRoomRequirement>
"""


def service_xml(did, svc):
    return f"""
    <GameDBDepartment ID="{did}">
        <LockedByDefault>false</LockedByDefault>
        <HospitalizationLockedByDefault>true</HospitalizationLockedByDefault>
        <MinDoctorLevel>2</MinDoctorLevel>
        <PatientGenerationWeight>{svc['poids_patients']}</PatientGenerationWeight>
        <FirstDoctorSpecialization>{svc['specialite']}</FirstDoctorSpecialization>
        <SecondDoctorSpecializations>
            <SkillRef>SKILL_DOC_SPEC_ADVANCED_DIAGNOSIS</SkillRef>
            <SkillRef>SKILL_DOC_SPEC_CRITICAL_CARE</SkillRef>
            <SkillRef>SKILL_DOC_SPEC_ANESTHESIOLOGY</SkillRef>
        </SecondDoctorSpecializations>
        <SurgerySpecialization>{svc['specialite']}</SurgerySpecialization>
        <RequiredRoomsClinic>
{salle(svc['bureau'], 1, 1)}{salle('ROOM_TYPE_WAITING', 1, 1)}{salle('ROOM_TYPE_CLEANING_CLOSET', 0, 1)}{salle('ROOM_TYPE_RECEPTION', 0, 1)}        </RequiredRoomsClinic>
        <SharedRoomsClinic>
{salle('ROOM_TYPE_WC', 0, 1)}{salle('ROOM_TYPE_COMMON_ROOM', 0, 1)}{salle('ROOM_TYPE_CORRIDOR', 0, 1)}{salle('ROOM_TYPE_ELEVATOR_MARKER', 0, 2)}        </SharedRoomsClinic>
        <RequiredRoomsHospitalization>
{salle('ROOM_TYPE_ON_CALL_ROOM', 1, 1)}{salle('ROOM_TYPE_NURSES_STATION', 1, 1)}{salle(svc['bureau_hospit'], 1, 1)}{salle('ROOM_TYPE_INPATIENT_WARD', 1, 1)}        </RequiredRoomsHospitalization>
        <SharedRoomsHospitalization>
{salle('ROOM_TYPE_OPERATING_ROOM', 0, 1)}        </SharedRoomsHospitalization>
        <MinClinicnDoctorsDay>1</MinClinicnDoctorsDay>
        <MinStretchers>1</MinStretchers>
        <MinHospitalizationDoctorsDay>2</MinHospitalizationDoctorsDay>
        <MinHospitalizationDoctorNight>1</MinHospitalizationDoctorNight>
        <MinHospitalizationNursesDay>2</MinHospitalizationNursesDay>
        <MinHospitalizationNursesNight>1</MinHospitalizationNursesNight>
        <MinSurgeonsDay>0</MinSurgeonsDay>
        <MinAnestezilogistDay>0</MinAnestezilogistDay>
        <MinSurgeryNurseDay>0</MinSurgeryNurseDay>
        <IconID>{svc['icone']}</IconID>
        <PatientRounds>
            <ExaminationRef>EXM_INTERVIEW</ExaminationRef>
            <ExaminationRef>EXM_PHYSICAL_AND_VISUAL_EXAMINATION</ExaminationRef>
        </PatientRounds>
        <PrefabTag>ui_prefab_emergency</PrefabTag>
        <PrefabButtonIndex>1</PrefabButtonIndex>
        <PrestigeModifierStaff>1.0</PrestigeModifierStaff>
        <PrestigeModifierPatients>1.0</PrestigeModifierPatients>
        <PrestigeModifierTreated>1.0</PrestigeModifierTreated>
        <PrestigeModifierDead>1.0</PrestigeModifierDead>
        <DisplayIndex>{svc['ordre']}</DisplayIndex>
        <DiagnosisRoleIcon>424</DiagnosisRoleIcon>
    </GameDBDepartment>
"""


def reanimation_xml(did, r):
    with open(os.path.join(ICI, "modele_reanimation.xml.in"), encoding="utf-8") as f:
        m = f.read()
    m = m.split("\n", 1)[1]  # retire le commentaire d'en-tête du modèle
    for s in [r["specialite"]] + r["autres_specialites"]:
        if not s.startswith("SKILL_DOC_SPEC_"):
            erreurs.append(f"{did} : spécialité inconnue {s}")
    autres = "".join(f"            <SkillRef>{s}</SkillRef>\n" for s in r["autres_specialites"])
    return "\n" + (m.replace("@ID@", did).replace("@VERROU@", r["verrou"]).replace("@SPEC1@", r["specialite"])
                   .replace("@SPEC2@", autres).replace("@ORDRE@", str(r["ordre"]))) + "\n"


def radiologie_xml(did, r):
    with open(os.path.join(ICI, "modele_radiologie.xml.in"), encoding="utf-8") as f:
        m = f.read()
    m = m.split("\n", 1)[1]
    salles = "".join(salle(ref, mini, maxi) for ref, mini, maxi in r["salles"])
    return "\n" + (m.replace("@ID@", did).replace("@VERROU@", r["verrou"]).replace("@SALLES@", salles)
                   .replace("@ORDRE@", str(r["ordre"]))) + "\n"


def salle_lecture_xml(sl):
    # Bureau sans consultation (AcceptsOutpatients false) : les radiologues n'y reçoivent pas de patients.
    return f"""
    <GameDBRoomType ID="{sl['id']}">
        <AbbreviationLocID>{sl['id']}_DESCRIPTION</AbbreviationLocID>
        <TextureID>384</TextureID>
        <IconIndex>800</IconIndex>
        <AccessRights>STAFF</AccessRights>
        <RequiredEquipment>
            <GameDBRequiredEquipment>    <Tag>ui_pc</Tag>              <MinCount>1</MinCount>    </GameDBRequiredEquipment>
            <GameDBRequiredEquipment>    <Tag>ui_office_desk</Tag>     <MinCount>0</MinCount>    </GameDBRequiredEquipment>
            <GameDBRequiredEquipment>    <Tag>ui_chair_office</Tag>    <MinCount>0</MinCount>    </GameDBRequiredEquipment>
            <GameDBRequiredEquipment>    <Tag>whiteboard</Tag>         <MinCount>0</MinCount>    </GameDBRequiredEquipment>
        </RequiredEquipment>
        <LockedByDefault>false</LockedByDefault>
        <AcceptsOutpatients>false</AcceptsOutpatients>
        <BuildingModeFilters>
            <Tag>ui_equipment_table</Tag>
            <Tag>ui_cabinets</Tag>
            <Tag>ui_bookcase</Tag>
            <Tag>ui_chair_def</Tag>
        </BuildingModeFilters>
        <Tags>
            <Tag>doctor_workspace</Tag>
            <Tag>any_office</Tag>
        </Tags>
        <MinWidth>3</MinWidth>
        <MinHeight>3</MinHeight>
        <StatisticsMultiplier>1.0</StatisticsMultiplier>
    </GameDBRoomType>
"""


def specialite_xml(sp):
    parent = sp.get("parent", "SKILL_DOC_QUALIF_GENERAL_MEDICINE")
    ligne_parent = f"\n        <ParentSkill>{parent}</ParentSkill>" if parent else ""
    return f"""
    <GameDBSkill ID="{sp['id']}">
        <AbbreviationLocID>{sp['id']}_DESCRIPTION</AbbreviationLocID>{ligne_parent}
        <IconIndex>{sp.get('icone', 437)}</IconIndex>
        <ExtraLevelingPercent>100</ExtraLevelingPercent>
    </GameDBSkill>
"""


def horaires_xml():
    corps = ""
    for sid, (debut, fin) in C.HORAIRES.items():
        extra = ""
        if sid == "SCHEDULE_OPENING_HOURS_PATIENTS":
            extra = "\n        <HideIfNightClinic>true</HideIfNightClinic>"
        elif sid.startswith("SCHEDULE_NURSE_PILLS"):
            extra = "\n        <FunctionalHospitalization>true</FunctionalHospitalization>"
        elif sid.startswith("SCHEDULE_SHIFT_CHANGE") or sid.startswith("SCHEDULE_PATIENTS_PILLS"):
            extra = "\n        <HiddenInUI>true</HiddenInUI>"
        corps += f"""
    <GameDBSchedule ID="{sid}">
        <StartTime>{debut}</StartTime>
        <EndTime>{fin}</EndTime>{extra}
    </GameDBSchedule>
"""
    return corps


# ---------------------------------------------------------------- traductions
def chaine(loc, texte):
    return f"            <GameDBLocalizedString><LocID>{loc}</LocID><Text>{escape(texte)}</Text></GameDBLocalizedString>\n"


def table(id_, code, nom_langue, chaines):
    return f"""
    <GameDBStringTable ID="{id_}">
        <LanguageCode>{code}</LanguageCode>
        <LanguageNameLocalized>{nom_langue}</LanguageNameLocalized>
        <LocalizedStrings>
{chaines}        </LocalizedStrings>
    </GameDBStringTable>
"""


def main():
    # vérifie l'unicité des symptômes principaux
    vus = {}
    for did, p in C.PATHOLOGIES.items():
        if p["principal"] in vus:
            erreurs.append(f"{did} et {vus[p['principal']]} partagent le symptôme principal {p['principal']}")
        vus[p["principal"]] = did
        if p["principal"] not in sym_mod:
            erreurs.append(f"{did} : symptôme principal non défini {p['principal']}")

    ecrire("Traitements/Traitements_CHU_Algerie.xml",
           "".join(traitement_xml(k, v) for k, v in C.TRAITEMENTS.items()))
    ecrire("Symptomes/Symptomes_principaux_CHU_Algerie.xml",
           "".join(symptome_xml(k, v) for k, v in C.SYMPTOMES_PRINCIPAUX.items()))
    par_service = {}
    for did, p in C.PATHOLOGIES.items():
        par_service.setdefault(p["service"], []).append(pathologie_xml(did, p))
    noms = {C.IM: "MedecineInterne", C.CG: "ChirurgieGenerale", C.URG: "Urgences",
            C.CARDIO: "Cardiologie", C.NEURO: "Neurologie", C.ORTHO: "Orthopedie"}
    noms.update({k: v["nom_fichier"] for k, v in C.SERVICES.items()})
    for svc, corps in par_service.items():
        ecrire(f"Pathologies/Pathologies_{noms[svc]}.xml", "".join(corps))
    with open(os.path.join(ICI, "porc_desactive.xml.in"), encoding="utf-8") as f:
        ecrire("Pathologies/Desactivees_jeu_de_base.xml",
               "\n    <!-- Ténia du porc : sans objet en Algérie, désactivé. -->\n" + f.read() + "\n")

    for did, svc in C.SERVICES.items():
        ecrire(f"Services/Service_{svc['nom_fichier']}.xml", service_xml(did, svc))
        ecrire(f"Services/Salles_{svc['nom_fichier']}.xml", salles_xml(svc))
    for did, r in C.REANIMATIONS.items():
        ecrire(f"Services/Service_{r['nom_fichier']}.xml", reanimation_xml(did, r))
    for did, r in C.RADIOLOGIES.items():
        ecrire(f"Services/Service_{r['nom_fichier']}.xml", radiologie_xml(did, r))
    ecrire("Competences_CHU_Algerie.xml", specialite_xml(C.SPECIALITE_RADIOLOGIE) + specialite_xml(C.SPECIALITE_AMAR))
    ecrire("Horaires_CHU_Algerie.xml", horaires_xml())
    ecrire("Services/Salles_Radiologie.xml", salle_lecture_xml(C.SALLE_LECTURE))
    ecrire("Notifications_CHU_Algerie.xml", """
    <GameDBNotification ID="NOTIF_ALG_SERVICE_SANS_PROFESSEUR">
        <TextLocID>NOTIF_ALG_SERVICE_SANS_PROFESSEUR_TEXT</TextLocID>
        <DefaultMessageLevel>POPUP</DefaultMessageLevel>
        <PopupButtonActionA>POPUP_HIDDEN_BUTTON</PopupButtonActionA>
        <PopupButtonActionB>POPUP_GOTO</PopupButtonActionB>
        <PopupButtonActionC>POPUP_OK</PopupButtonActionC>
        <DefaultColorRef>NOTIF_COLOR_YELLOW</DefaultColorRef>
    </GameDBNotification>
""")

    contenu_fr = ""
    for k, v in C.PATHOLOGIES.items():
        contenu_fr += chaine(k, v["nom"]) + chaine(k + "_DESCRIPTION", v["description"])
    for k, v in C.SYMPTOMES_PRINCIPAUX.items():
        contenu_fr += chaine(k, v["nom"]) + chaine(k + "_DESCRIPTION", v["description"])
    for k, v in C.TRAITEMENTS.items():
        contenu_fr += chaine(k, v["nom"]) + chaine(k + "_DESCRIPTION", v["description"])
    for did, r in C.REANIMATIONS.items():
        if "nom" in r:
            contenu_fr += chaine(did, r["nom"])
    for did, r in C.RADIOLOGIES.items():
        if "nom" in r:
            contenu_fr += chaine(did, r["nom"])
    for sp in (C.SPECIALITE_RADIOLOGIE, C.SPECIALITE_AMAR):
        contenu_fr += chaine(sp["id"], sp["nom"]) + chaine(sp["id"] + "_DESCRIPTION", sp["description"])
    sl = C.SALLE_LECTURE
    contenu_fr += chaine(sl["id"], sl["nom"]) + chaine(sl["id"] + "_DESCRIPTION", sl["description"])
    for k, v in C.MESSAGES_REGLES.items():
        contenu_fr += chaine(k, v)
    for did, svc in C.SERVICES.items():
        contenu_fr += chaine(did, svc["nom"])
        for cle in ("bureau", "bureau_hospit"):
            contenu_fr += chaine(svc[cle], svc["nom_" + cle])
            contenu_fr += chaine(svc[cle] + "_DESCRIPTION", svc["description_" + cle])
    renommages = "".join(chaine(k, v) for k, v in C.RENOMMAGES.items())

    ecrire("Traductions/Fr/Textes_CHU_Algerie_Fr.xml",
           table("LOC_FR_CHU_ALGERIE", "fr", "Français", contenu_fr))
    ecrire("Traductions/Fr/Renommages_CHU_Algerie_Fr.xml",
           table("LOC_FR_CHU_ALGERIE_RENOMMAGES", "fr", "Français", renommages))
    # Les nouveaux contenus sont aussi lisibles si le jeu est en anglais (textes en français).
    ecrire("Traductions/En/Textes_CHU_Algerie_En.xml",
           table("LOC_EN_CHU_ALGERIE", "en", "English", contenu_fr))
    ecrire("Addon_CHU_Algerie.xml", """    <GameDBAddon ID="ADDON_MOD_CHU_ALGERIE">
        <Author>AdamElric</Author>
    </GameDBAddon>
""")

    for a in avertissements:
        print("avertissement :", a)
    if erreurs:
        for e in erreurs:
            print("ERREUR :", e)
        sys.exit(1)
    print(f"OK : {len(C.PATHOLOGIES)} pathologies, {len(C.SYMPTOMES_PRINCIPAUX)} symptômes principaux, "
          f"{len(C.TRAITEMENTS)} traitements, {len(C.RENOMMAGES)} textes renommés.")


if __name__ == "__main__":
    main()

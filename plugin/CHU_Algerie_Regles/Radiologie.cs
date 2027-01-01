using System;
using System.Collections.Generic;
using GLib;
using HarmonyLib;
using Lopital;
using UnityEngine;

namespace CHU_Algerie
{
    /// <summary>
    /// Radiologie du CHU :
    /// - les MIMSP (le personnel radio du jeu) font tourner les machines dans toutes les salles ;
    /// - les radiologues sont des médecins (Résident à Professeur, pas d'interne). Un examen
    ///   d'imagerie (scanner, IRM, angiographie, radios autres que le thorax) n'est fait que si un
    ///   radiologue est en poste dans l'unité pour l'équipe du MIMSP, car c'est lui qui valide le résultat ;
    /// - la radio du thorax ne demande qu'un MIMSP ;
    /// - l'unité de radiologie des urgences (DPT_ALG_RADIO_URGENCES) reçoit les patients externes
    ///   des UMC ; le service de radiologie (DPT_RADIOLOGY) reçoit les patients hospitalisés ;
    /// - le service de radiologie a un Professeur chef de service ; les radiologues des urgences
    ///   (Résidents, Maîtres-assistants) dépendent de lui.
    /// </summary>
    internal static class Radiologie
    {
        private static GameDBDepartment s_radio, s_urg, s_umc;
        private static GameDBProcedure s_rxThorax;
        private static GameDBSkill s_mimsp;
        private static Database s_base;

        private static void Cache()
        {
            if (s_base == Database.Instance && s_radio != null)
                return;
            s_base = Database.Instance;
            s_radio = Ids.Dpt(Ids.Radiologie);
            s_urg = Ids.Dpt(Ids.RadioUrgences);
            s_umc = Ids.Dpt(Ids.Urgences);
            s_mimsp = Ids.Skill(Ids.SkillMimsp);
            var rx = Database.Instance.GetEntry<GameDBExamination>(Ids.RxThorax);
            s_rxThorax = rx == null ? null : rx.Procedure;
        }

        public static bool EstRadiologie(GameDBDepartment t)
        {
            if (t == null)
                return false;
            Cache();
            return ReferenceEquals(t, s_radio) || (s_urg != null && ReferenceEquals(t, s_urg));
        }

        public static bool EstRadiologie(Department d)
        {
            return d != null && EstRadiologie(d.GetDepartmentType());
        }

        public static bool EstUniteUrgences(Department d)
        {
            Cache();
            return d != null && s_urg != null && ReferenceEquals(d.GetDepartmentType(), s_urg);
        }

        // ------------------------------------------------------------------ appelées par le code réécrit

        /// <summary>Remplace « a == DPT_RADIOLOGY » : l'unité des urgences est aussi une radiologie.</summary>
        public static bool EgalRadio(object a, object b)
        {
            if (ReferenceEquals(a, b))
                return true;
            if (a == null || b == null)
                return false;
            Cache();
            if (s_urg == null)
                return false;
            return (ReferenceEquals(a, s_urg) && ReferenceEquals(b, s_radio)) || (ReferenceEquals(a, s_radio) && ReferenceEquals(b, s_urg));
        }

        /// <summary>
        /// Remplace « GetDepartmentOfType(service d'un examen) » : pour la radiologie, choisit l'unité
        /// des urgences pour un patient externe des UMC, le service de radiologie pour les autres.
        /// </summary>
        public static Department RadioPour(MapScriptInterface msi, GameDBDepartment type, object contexte)
        {
            Department choisi = msi.GetDepartmentOfType(type);
            try
            {
                Cache();
                if (s_urg == null || !ReferenceEquals(type, s_radio))
                    return choisi;
                Department urg = msi.GetDepartmentOfType(s_urg);
                if (urg == null)
                    return choisi; // pas d'unité aux urgences : tout passe par le service
                var dpt = contexte as Department;
                if (dpt == urg || (dpt != null && dpt == choisi))
                    return dpt;
                Entity patient = SeparationReas.Patient(contexte) ?? SeparationReas.t_patient;
                if (patient == null)
                    return choisi;
                return EstExterneDesUrgences(patient) ? urg : choisi;
            }
            catch (Exception e)
            {
                Plugin.Log.LogWarning("Choix de la radiologie : " + e.Message);
                return choisi;
            }
        }

        public static bool EstExterneDesUrgences(Entity patient)
        {
            var hc = patient.GetComponent<HospitalizationComponent>();
            if (hc != null && hc.IsHospitalized())
                return false;
            var bp = patient.GetComponent<BehaviorPatient>();
            var d = bp == null ? null : bp.m_state.m_department.GetEntity();
            Cache();
            return d != null && ReferenceEquals(d.GetDepartmentType(), s_umc);
        }

        // ------------------------------------------------------------------ radiologues

        public static bool EstRadiologue(Entity medecin)
        {
            return Ids.EstMedecin(medecin) && Ids.Grade(medecin) >= Ids.Resident && Ids.ASpecialite(medecin, Ids.SpecRadio);
        }

        /// <summary>Un radiologue est-il en poste dans ce service pour cette équipe ?</summary>
        public static bool RadiologueEnPoste(Department d, Shift equipe)
        {
            if (d == null)
                return false;
            foreach (var p in d.m_departmentPersistentData.m_doctors)
            {
                Entity m = p.GetEntity();
                if (m == null || !EstRadiologue(m))
                    continue;
                var emp = Ids.Employe(m);
                if (emp.IsFired() || emp.m_state.m_shift != equipe || emp.m_state.m_homeRoom.GetEntity() == null)
                    continue;
                return true;
            }
            return false;
        }

        /// <summary>
        /// Création d'une scène d'examen : un examen d'imagerie (sauf la radio du thorax) attend
        /// qu'un radiologue soit en poste dans l'unité du MIMSP ; le service de radiologie doit avoir
        /// un Professeur chef.
        /// </summary>
        [HarmonyPatch(typeof(ProcedureSceneFactory), nameof(ProcedureSceneFactory.CreateProcedureScene),
            new Type[] { typeof(GameDBProcedure), typeof(Entity), typeof(Entity), typeof(Entity), typeof(Entity),
                         typeof(AccessRights), typeof(Room), typeof(ProcedureSceneType), typeof(EquipmentListRules) })]
        private static class PatchValidationParLeRadiologue
        {
            private static void Postfix(GameDBProcedure procedure, Entity labSpecialist, ProcedureScene __result)
            {
                try
                {
                    if (__result == null || procedure == null || labSpecialist == null
                        || __result.m_availability != ProcedureSceneAvailability.AVAILABLE || !Ids.ModCharge())
                        return;
                    Cache();
                    if (s_mimsp == null || procedure.RequiredStatLabQualificationRef == null
                        || !ReferenceEquals(procedure.RequiredStatLabQualificationRef.Entry, s_mimsp))
                        return;
                    if (ReferenceEquals(procedure, s_rxThorax))
                        return; // la radio du thorax ne demande qu'un MIMSP
                    var emp = Ids.Employe(labSpecialist);
                    Department unite = emp == null ? null : emp.m_state.m_department.GetEntity();
                    if (!EstRadiologie(unite))
                        return;
                    Department service = EstUniteUrgences(unite) ? MapScriptInterface.Instance.GetDepartmentOfType(s_radio) : unite;
                    if (service == null || !ChefDeService.APourChefUnProfesseur(service) || !RadiologueEnPoste(unite, emp.m_state.m_shift))
                        __result.m_availability = ProcedureSceneAvailability.STAFF_UNAVAILABLE;
                }
                catch (Exception e)
                {
                    Plugin.Log.LogWarning("Validation radiologique : " + e.Message);
                }
            }
        }

        // ------------------------------------------------------------------ embauche

        /// <summary>Radiologie des urgences : des Résidents et des Maîtres-assistants seulement.</summary>
        [HarmonyPatch(typeof(LopitalEntityFactory), nameof(LopitalEntityFactory.CreateCharacterDoctor))]
        private static class PatchGradesUrgences
        {
            private static void Prefix(GameDBDepartment department, ref int minLevel, ref int maxLevel)
            {
                if (department == null || !Ids.ModCharge())
                    return;
                Cache();
                if (!EstRadiologie(department))
                    return;
                if (minLevel < Ids.Resident)
                    minLevel = Ids.Resident; // pas d'interne en radiologie
                if (ReferenceEquals(department, s_urg))
                    maxLevel = Math.Min(maxLevel, Ids.MaitreAssistant + 1); // Random.Range : borne exclue
                if (maxLevel <= minLevel)
                    maxLevel = minLevel + 1;
            }
        }

        /// <summary>Le jeu ne propose pas de médecins en radiologie : on affiche le bouton des radiologues.</summary>
        [HarmonyPatch(typeof(HiringPanelController), nameof(HiringPanelController.SortDoctorButtons))]
        private static class PatchBoutonRadiologues
        {
            private static void Postfix(HiringPanelController __instance)
            {
                try
                {
                    if (!Ids.ModCharge())
                        return;
                    var d = Hospital.Instance.m_activeDepartment.GetEntity();
                    if (!EstRadiologie(d))
                        return;
                    List<GameObject> boutons = __instance.m_doctorCharacters;
                    if (boutons == null || boutons.Count == 0)
                        return;
                    for (int i = 0; i < boutons.Count; i++)
                        boutons[i].SetActive(i == 0);
                    var icone = boutons[0].GetComponentInChildren<IconButtonController>();
                    int id = d.GetDepartmentType().IconID;
                    icone.SetIcon(id + 2);
                    icone.SetInactiveIcon(id + 3);
                }
                catch (Exception e)
                {
                    Plugin.Log.LogWarning("Boutons d'embauche radiologie : " + e.Message);
                }
            }
        }

        // ------------------------------------------------------------------ rattachement

        /// <summary>Les radiologues de l'unité des urgences ont pour supérieur le chef du service de radiologie.</summary>
        public static void RattacherLesRadiologues()
        {
            var msi = MapScriptInterface.Instance;
            Cache();
            if (msi == null || s_urg == null)
                return;
            Department service = msi.GetDepartmentOfType(s_radio);
            Department urg = msi.GetDepartmentOfType(s_urg);
            if (service == null || urg == null || !ChefDeService.APourChefUnProfesseur(service))
                return;
            Entity chef = service.m_departmentPersistentData.m_chiefDoctor.GetEntity();
            foreach (var p in urg.m_departmentPersistentData.m_doctors)
            {
                Entity m = p.GetEntity();
                if (m == null || m == chef)
                    continue;
                var emp = Ids.Employe(m);
                if (emp.IsFired() || emp.m_state.m_supervisor.GetEntity() == chef)
                    continue;
                emp.m_state.m_supervisor = chef;
                emp.CheckBossModifiers();
            }
        }
    }
}

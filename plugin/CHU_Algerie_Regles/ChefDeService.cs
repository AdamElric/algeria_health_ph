using System.Collections.Generic;
using GLib;
using HarmonyLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Un service ne fonctionne pas tant qu'il n'a pas de Professeur ; le Professeur en est le chef.
    /// Le jeu connaît déjà le chef de service (m_chiefDoctor) : on le désigne automatiquement
    /// et on ferme consultations et hospitalisation tant qu'aucun Professeur n'est chef.
    /// </summary>
    internal static class ChefDeService
    {
        // Services déjà signalés au joueur, pour ne pas répéter la notification.
        private static readonly HashSet<Department> s_signales = new HashSet<Department>();

        /// <summary>Services médicaux (avec diagnostic) concernés par la règle. Imagerie, laboratoire, etc. sont exclus.</summary>
        public static bool EstConcerne(Department d)
        {
            if (d == null || !Ids.ModCharge())
                return false;
            var t = d.GetDepartmentType();
            return t != null && !t.NoDiagnoses && !t.NoSpecificStaffRequired && t.FirstDoctorSpecialization != null
                   && t.FirstDoctorSpecialization.Entry != null && t.DatabaseID.ToString() != "DPT_DEFAULT";
        }

        /// <summary>
        /// Services qui ont un Professeur chef : les services médicaux, plus le service de radiologie
        /// (sans diagnostic pour le jeu ; ses examens sont bloqués ailleurs, voir Radiologie).
        /// </summary>
        public static bool AUnChef(Department d)
        {
            return EstConcerne(d) || (d != null && Ids.ModCharge() && d.GetDepartmentType() != null
                                      && d.GetDepartmentType().DatabaseID.ToString() == Ids.Radiologie);
        }

        public static bool EstProfesseurDuService(Department d, Entity medecin)
        {
            if (medecin == null || Ids.Grade(medecin) < Ids.Professeur)
                return false;
            var emp = Ids.Employe(medecin);
            return !emp.IsFired() && emp.m_state.m_department.GetEntity() == d;
        }

        public static bool APourChefUnProfesseur(Department d)
        {
            return EstProfesseurDuService(d, d.m_departmentPersistentData.m_chiefDoctor.GetEntity());
        }

        /// <summary>Le service peut-il fonctionner ? Vrai pour les services non concernés.</summary>
        public static bool PeutFonctionner(Department d)
        {
            return !EstConcerne(d) || APourChefUnProfesseur(d);
        }

        /// <summary>Appelé chaque seconde : nomme un Professeur chef de service s'il y en a un.</summary>
        public static void VerifierTousLesServices()
        {
            foreach (var d in Hospital.Instance.m_departments)
            {
                if (!AUnChef(d) || APourChefUnProfesseur(d))
                {
                    s_signales.Remove(d);
                    continue;
                }
                var medecins = d.m_departmentPersistentData.m_doctors;
                int meilleur = -1;
                float experience = -1f;
                for (int i = 0; i < medecins.Count; i++)
                {
                    var m = medecins[i].GetEntity();
                    if (!EstProfesseurDuService(d, m))
                        continue;
                    // à grade égal, le plus expérimenté dans sa spécialité
                    float xp = Ids.Employe(m).GetFirstQualificationLevel();
                    if (xp > experience)
                    {
                        experience = xp;
                        meilleur = i;
                    }
                }
                if (meilleur >= 0)
                {
                    d.SetChiefDoctor(meilleur);
                    s_signales.Remove(d);
                    Plugin.Log.LogInfo("Chef de service nommé : " + d.GetDepartmentType().DatabaseID);
                }
                else if (medecins.Count > 0 && !s_signales.Contains(d))
                {
                    // Le service a du personnel mais pas de Professeur : on prévient une fois.
                    s_signales.Add(d);
                    try
                    {
                        NotificationManager.GetInstance().AddMessage(medecins[0].GetEntity(), "NOTIF_ALG_SERVICE_SANS_PROFESSEUR",
                            StringTable.GetInstance().GetLocalizedText(d.GetDepartmentType()), string.Empty, string.Empty);
                    }
                    catch (System.Exception e)
                    {
                        Plugin.Log.LogWarning("Notification non affichée : " + e.Message);
                    }
                }
            }
        }

        // ------------------------------------------------------------------ patches

        /// <summary>Le joueur ne peut choisir comme chef qu'un Professeur.</summary>
        [HarmonyPatch(typeof(Department), nameof(Department.SetChiefDoctor))]
        private static class PatchChoixDuChef
        {
            private static bool Prefix(Department __instance, int index, bool assignChiefDoctor)
            {
                if (!assignChiefDoctor || !AUnChef(__instance))
                    return true;
                var medecins = __instance.m_departmentPersistentData.m_doctors;
                if (index < 0 || index >= medecins.Count)
                    return true;
                if (Ids.Grade(medecins[index].GetEntity()) >= Ids.Professeur)
                    return true;
                Ids.Refuser("ALG_REGLE_CHEF_PROFESSEUR");
                return false;
            }
        }

        [HarmonyPatch(typeof(Department), nameof(Department.AcceptsOutpatients))]
        private static class PatchConsultations
        {
            private static void Postfix(Department __instance, ref bool __result)
            {
                if (__result && !PeutFonctionner(__instance)) __result = false;
            }
        }

        [HarmonyPatch(typeof(Department), nameof(Department.AcceptsInpatients))]
        private static class PatchHospitalisation
        {
            private static void Postfix(Department __instance, ref bool __result)
            {
                if (__result && !PeutFonctionner(__instance)) __result = false;
            }
        }

        [HarmonyPatch(typeof(Department), nameof(Department.HasWorkingClinic))]
        private static class PatchClinique
        {
            private static void Postfix(Department __instance, ref bool __result)
            {
                if (__result && !PeutFonctionner(__instance)) __result = false;
            }
        }

        [HarmonyPatch(typeof(Department), nameof(Department.HasWorkingNightClinic))]
        private static class PatchCliniqueNuit
        {
            private static void Postfix(Department __instance, ref bool __result)
            {
                if (__result && !PeutFonctionner(__instance)) __result = false;
            }
        }

        [HarmonyPatch(typeof(Department), nameof(Department.HasWorkingHospitalization))]
        private static class PatchHospitalisationFonctionnelle
        {
            private static void Postfix(Department __instance, ref bool __result)
            {
                if (__result && !PeutFonctionner(__instance)) __result = false;
            }
        }
    }
}

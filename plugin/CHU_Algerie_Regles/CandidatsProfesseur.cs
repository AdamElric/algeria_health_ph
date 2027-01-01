using System.Collections.Generic;
using GLib;
using HarmonyLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Un service ne fonctionne pas sans Professeur. Le jeu ne tire le grade de Professeur qu'au
    /// hasard (rarement) : on garantit au moins un Professeur parmi les candidats médecins de
    /// chaque service (consultation et hospitalisation), sauf la radiologie des urgences.
    /// </summary>
    internal static class CandidatsProfesseur
    {
        [HarmonyPatch(typeof(HiringManager), nameof(HiringManager.GenerateAvailableCharacters))]
        private static class PatchCandidats
        {
            private static void Postfix(AvailableCharacters availableCharacters, GameDBDepartment gameDBDepartment)
            {
                try
                {
                    if (availableCharacters == null || gameDBDepartment == null || !Ids.ModCharge())
                        return;
                    if (gameDBDepartment.DatabaseID.ToString() == Ids.RadioUrgences)
                        return;
                    Garantir(availableCharacters.m_availableDoctorsWithInterns, gameDBDepartment);
                    Garantir(availableCharacters.m_availableNormalDoctors, gameDBDepartment);
                }
                catch (System.Exception e)
                {
                    Plugin.Log.LogWarning("Candidat Professeur : " + e.Message);
                }
            }
        }

        private static void Garantir(List<Entity> candidats, GameDBDepartment service)
        {
            if (candidats == null || candidats.Count == 0)
                return;
            foreach (var c in candidats)
                if (Ids.Grade(c) >= Ids.Professeur)
                    return;
            // le candidat le plus gradé devient Professeur
            Entity choisi = candidats[0];
            foreach (var c in candidats)
                if (Ids.Grade(c) > Ids.Grade(choisi))
                    choisi = c;
            var emp = Ids.Employe(choisi);
            if (emp == null)
                return;
            var competences = emp.m_state.m_skillSet;
            GameDBSkill spec = competences != null && competences.m_specialization1 != null ? competences.m_specialization1.m_gameDBSkill.Entry : null;
            emp.m_state.m_level = Ids.Professeur;
            emp.m_state.m_hiredLevel = Ids.Professeur;
            emp.m_state.m_skillSet = SkillSet.CreateDoctorSkillSet(service, Ids.Professeur, spec);
            var info = choisi.GetComponent<CharacterPersonalInfoComponent>();
            if (info != null && info.m_personalInfo.m_age < 55)
                info.m_personalInfo.m_age = 55 + UnityEngine.Random.Range(0, 10);
        }
    }
}

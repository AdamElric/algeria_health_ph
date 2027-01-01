using GLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Département d'anesthésie-réanimation. Dans le jeu, un médecin appartient au service où il
    /// travaille. Les A/R affectés aux UMC, au CTD, au bloc des services de chirurgie ou au centre
    /// de trauma restent donc dans ces services pour leur travail, mais leur supérieur devient le
    /// chef du département d'A/R (le Professeur chef de la réanimation A/R), comme au CHU.
    /// Au bloc, le jeu fait déjà venir l'anesthésiste de la réanimation A/R quand le service n'en a pas.
    /// </summary>
    internal static class DepartementAR
    {
        public static void RattacherLesAR()
        {
            var msi = MapScriptInterface.Instance;
            if (msi == null)
                return;
            Department departementAR = msi.GetDepartmentOfType(Ids.Dpt(Ids.ReaAR));
            if (departementAR == null || !ChefDeService.APourChefUnProfesseur(departementAR))
                return;
            Entity chefAR = departementAR.m_departmentPersistentData.m_chiefDoctor.GetEntity();
            foreach (var d in Lopital.Hospital.Instance.m_departments)
            {
                if (d == departementAR)
                    continue;
                foreach (var p in d.m_departmentPersistentData.m_doctors)
                {
                    Entity medecin = p.GetEntity();
                    if (medecin == null || medecin == chefAR || !Ids.ASpecialite(medecin, Ids.SpecAR))
                        continue;
                    // Un A/R Professeur chef de son propre service garde ce rôle.
                    if (d.m_departmentPersistentData.m_chiefDoctor.GetEntity() == medecin)
                        continue;
                    var emp = Ids.Employe(medecin);
                    if (emp.IsFired() || emp.m_state.m_supervisor.GetEntity() == chefAR)
                        continue;
                    emp.m_state.m_supervisor = chefAR;
                    emp.CheckBossModifiers();
                }
            }
        }
    }
}

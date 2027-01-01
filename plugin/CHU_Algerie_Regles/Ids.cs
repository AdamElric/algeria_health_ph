using GLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>Identifiants du jeu et du mod XML, et petites fonctions communes.</summary>
    internal static class Ids
    {
        public const string Urgences = "DPT_EMERGENCY";
        public const string ReaAR = "DPT_ICU";                    // réanimation chirurgicale, tenue par les A/R
        public const string ReaMed = "DPT_ALG_REA_MEDICALE";      // créée par le mod XML
        public const string Ctd = "DPT_ALG_CTD";
        public const string ChirurgieGenerale = "DPT_GENERAL_SURGERY_DEPARTMENT";
        public const string Orthopedie = "DPT_ORTHOPAEDICS_AND_TRAUMATOLOGY";
        public const string Traumatologie = "DPT_TRAUMATOLOGY_DEPARTMENT"; // DLC, facultatif

        public const string Radiologie = "DPT_RADIOLOGY";            // service de radiologie (patients hospitalisés)
        public const string RadioUrgences = "DPT_ALG_RADIO_URGENCES"; // unité de radiologie des urgences (mod XML)
        public const string SpecRadio = "SKILL_ALG_DOC_SPEC_RADIOLOGIE"; // radiologue (médecin), mod XML
        public const string SkillMimsp = "SKILL_LAB_SPECIALIST_SPEC_RADIOLOGY"; // manipulateur (MIMSP)
        public const string RxThorax = "EXM_X_RAY_TORSO";

        public const string SalleDeGarde = "ROOM_TYPE_ON_CALL_ROOM";
        public const string SpecAR = "SKILL_DOC_SPEC_ANESTHESIOLOGY";
        public const string SpecReaMed = "SKILL_DOC_SPEC_CRITICAL_CARE";

        public const int Interne = 1;
        public const int Resident = 2;
        public const int MaitreAssistant = 3;
        public const int Professeur = 5;

        public static GameDBDepartment Dpt(string id)
        {
            return Database.Instance.GetEntry<GameDBDepartment>(id);
        }

        public static GameDBSkill Skill(string id)
        {
            return Database.Instance.GetEntry<GameDBSkill>(id);
        }

        /// <summary>Vrai quand la base de données du jeu contient le mod XML (réa médicale).</summary>
        public static bool ModCharge()
        {
            return Database.Instance != null && Dpt(ReaMed) != null;
        }

        public static EmployeeComponent Employe(Entity e)
        {
            return e == null ? null : e.GetComponent<EmployeeComponent>();
        }

        public static bool EstMedecin(Entity e)
        {
            return e != null && e.GetComponent<BehaviorDoctor>() != null;
        }

        public static int Grade(Entity e)
        {
            var emp = Employe(e);
            return emp == null ? 0 : emp.m_state.m_level;
        }

        /// <summary>Compétence réellement acquise (sans l'équivalence A/R = réanimation).</summary>
        public static bool ASpecialite(Entity e, string skillId)
        {
            var emp = Employe(e);
            var s = Skill(skillId);
            return emp != null && s != null && emp.m_state.m_skillSet != null && emp.m_state.m_skillSet.GetSkill(s) != null;
        }

        public static string Texte(string locId, params string[] p)
        {
            return StringTable.GetInstance().GetLocalizedText(locId, p);
        }

        /// <summary>Message dans la barre d'état + son « interdit », comme les refus du jeu.</summary>
        public static void Refuser(string locId, params string[] p)
        {
            try
            {
                MapEditorUIController.Instance.m_buildingPanel.GetComponent<BuildingPanelController>().SetStatusBarTimedText(
                    Texte(locId, p),
                    Database.Instance.GetEntry<GameDBTweakableFloat>("TWEAKABLE_STATUS_BAR_MESSAGE_DURATION").Value,
                    IconManager.ICON_WARNING_YELLOW);
                UISoundManager.sm_instance.PlaySoundEvent("SFX_UI_FORBIDDEN");
            }
            catch (System.Exception ex)
            {
                Plugin.Log.LogWarning("Message de refus non affiché : " + ex.Message);
            }
        }
    }
}

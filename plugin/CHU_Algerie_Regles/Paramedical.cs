using GLib;
using HarmonyLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Corps paramédicaux du CHU (les noms sont dans le mod XML) :
    /// - infirmiers du jeu : ATS (niveau 1, sans spécialisation), ISP (niveaux 2 et 3, avec spécialisations) ;
    /// - équipe du bloc : IBOSP (spécialisation « bloc opératoire » du jeu) et AMAR ;
    /// - MIMSP (imagerie) et LSP (laboratoire) : techniciens du jeu.
    /// Le jeu ne connaît qu'une compétence de bloc pour les infirmiers : un AMAR l'a aussi (il travaille
    /// au bloc), avec en plus la spécialisation AMAR. La moitié des candidats du bloc sont des AMAR.
    /// </summary>
    internal static class Paramedical
    {
        public const string SpecBloc = "SKILL_NURSE_SPEC_MEDICAL_SURGERY";
        public const string SpecAmar = "SKILL_ALG_NURSE_SPEC_AMAR";

        [HarmonyPatch(typeof(LopitalEntityFactory), nameof(LopitalEntityFactory.CreateCharacterNurse))]
        private static class PatchEmbaucheAmar
        {
            private static void Postfix(Entity __result)
            {
                var emp = Ids.Employe(__result);
                if (emp == null || !Ids.ModCharge())
                    return;
                var competences = emp.m_state.m_skillSet;
                var amar = Ids.Skill(SpecAmar);
                if (amar == null || competences == null || competences.m_specialization1 == null || competences.m_specialization2 != null)
                    return;
                if (competences.m_specialization1.m_gameDBSkill.Entry.DatabaseID.ToString() != SpecBloc)
                    return;
                if (UnityEngine.Random.value < 0.5f)
                    competences.m_specialization2 = new Skill(amar, competences.m_specialization1.m_level);
            }
        }

        public static bool EstAmar(Entity e)
        {
            return Ids.ASpecialite(e, SpecAmar);
        }
    }
}

using GLib;
using HarmonyLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Qui peut travailler où, selon le grade et la spécialité.
    /// - Interne : UMC (jour et garde) et gardes de consultation des autres services (la nuit).
    /// - Professeur : pas de garde ; dans les services qui ont une consultation (hors UMC),
    ///   il ne travaille qu'en consultation.
    /// - Hospitalisation des UMC (centre de trauma / déchocage) : médecins A/R uniquement.
    /// - Réanimation A/R : médecins A/R ; réanimation médicale : réanimateurs médicaux.
    /// - Bloc : l'interne n'opère pas ; le résident qui a la spécialité chirurgicale peut opérer.
    /// </summary>
    internal static class RolesParGrade
    {
        /// <summary>Renvoie l'identifiant du texte de refus, ou null si l'affectation est permise.</summary>
        public static string Verifier(Entity perso, Room salle, Shift equipe)
        {
            if (!Ids.ModCharge() || !Ids.EstMedecin(perso) || salle == null)
                return null;
            var service = salle.m_roomPersistentData.m_department.GetEntity();
            var typeSalle = salle.m_roomPersistentData.m_roomType.Entry;
            if (service == null || typeSalle == null)
                return null;
            var t = service.GetDepartmentType();
            string idService = t.DatabaseID.ToString();
            bool hospitalisation = typeSalle.DatabaseID.ToString() == Ids.SalleDeGarde;
            bool consultation = typeSalle.AcceptsOutpatients;
            int grade = Ids.Grade(perso);

            bool radiologie = idService == Ids.Radiologie || idService == Ids.RadioUrgences;
            if (grade <= Ids.Interne && radiologie)
                return "ALG_REGLE_RADIO_INTERNE";
            if (grade <= Ids.Interne && idService != Ids.Urgences && equipe != Shift.NIGHT)
                return "ALG_REGLE_INTERNE";
            if (radiologie && !Ids.ASpecialite(perso, Ids.SpecRadio))
                return "ALG_REGLE_RADIO_RADIOLOGUE";
            if (idService == Ids.RadioUrgences && grade > Ids.MaitreAssistant)
                return "ALG_REGLE_RADIO_URGENCES";

            if (grade >= Ids.Professeur)
            {
                if (equipe == Shift.NIGHT)
                    return "ALG_REGLE_PROFESSEUR_GARDE";
                if (hospitalisation && !t.NoClinic && idService != Ids.Urgences)
                    return "ALG_REGLE_PROFESSEUR_CONSULTATION";
            }

            if (hospitalisation && idService == Ids.Urgences && !Ids.ASpecialite(perso, Ids.SpecAR))
                return "ALG_REGLE_TRAUMA_AR";
            if (hospitalisation && idService == Ids.ReaAR && !Ids.ASpecialite(perso, Ids.SpecAR))
                return "ALG_REGLE_REA_AR";
            if (hospitalisation && idService == Ids.ReaMed && !Ids.ASpecialite(perso, Ids.SpecReaMed))
                return "ALG_REGLE_REA_MED";
            if (consultation && idService == Ids.Ctd && !Ids.ASpecialite(perso, Ids.SpecAR))
                return "ALG_REGLE_CTD_AR";
            return null;
        }

        private static Room SalleDe(TileObject poste)
        {
            return poste == null ? null : MapScriptInterface.Instance.GetRoomAt(poste.m_state.m_position, poste.GetFloorIndex());
        }

        // ------------------------------------------------------------------ affectation par le joueur

        /// <summary>Affectation d'un employé à un poste depuis l'écran de logistique.</summary>
        [HarmonyPatch(typeof(LogisticsUIController), "ManageWorkplace")]
        private static class PatchAffectation
        {
            private static bool Prefix(Entity character, TileObject tileObject, Shift shift)
            {
                var salle = SalleDe(tileObject);
                string refus = Verifier(character, salle, shift);
                if (refus == null && shift == Shift.NIGHT && salle != null)
                    refus = Gardes.VerifierComposition(character, salle.m_roomPersistentData.m_department.GetEntity());
                if (refus == null)
                    return true;
                Ids.Refuser(refus);
                return false;
            }
        }

        /// <summary>Embauche directement sur un poste.</summary>
        [HarmonyPatch(typeof(HiringManager), nameof(HiringManager.Hire))]
        private static class PatchEmbauche
        {
            private static bool Prefix(HiringManager __instance, Floor floor, Vector2i position)
            {
                var perso = __instance.HiredCharacter;
                Room salle = floor == null ? null : MapScriptInterface.Instance.GetRoomAt(position, floor.m_floorIndex);
                string refus = Verifier(perso, salle, __instance.m_shift);
                if (refus == null)
                    return true;
                Ids.Refuser(refus);
                return false;
            }
        }

        /// <summary>Recherche automatique d'un poste libre : on écarte les postes interdits.</summary>
        [HarmonyPatch(typeof(MapScriptInterface), nameof(MapScriptInterface.FindClosestWorkspace))]
        private static class PatchRecherchePoste
        {
            private static void Postfix(Shift shift, EmployeeComponent employeeComponent, ref TileObject __result)
            {
                if (__result == null || employeeComponent == null)
                    return;
                if (Verifier(employeeComponent.m_entity, SalleDe(__result), shift) != null)
                    __result = null;
            }
        }

        // ------------------------------------------------------------------ bloc opératoire

        /// <summary>L'interne ne participe pas aux opérations (ni chirurgien, ni aide, ni anesthésiste).</summary>
        [HarmonyPatch(typeof(EmployeeComponent), nameof(EmployeeComponent.HasSkillForRole))]
        private static class PatchRoleBloc
        {
            private static void Postfix(EmployeeComponent __instance, GameDBEmployeeRole employeeRole, ref bool __result)
            {
                if (!__result || employeeRole == null || __instance.m_state.m_level > Ids.Interne || !Ids.EstMedecin(__instance.m_entity))
                    return;
                string id = employeeRole.DatabaseID.ToString();
                if (id == "EMPL_ROLE_SURGERY" || id == "EMPL_ROLE_SURGERY_ASSIST" || id == "EMPL_ROLE_SURGERY_ANESTHESIOLOGY")
                    __result = false;
            }
        }

        /// <summary>
        /// Candidats chirurgiens : le jeu ne propose que des niveaux 4-5. Au CHU le résident opère :
        /// on ouvre l'embauche de chirurgiens dès le grade de Résident.
        /// </summary>
        [HarmonyPatch(typeof(LopitalEntityFactory), nameof(LopitalEntityFactory.CreateCharacterDoctor))]
        private static class PatchCandidatsChirurgiens
        {
            private static void Prefix(ref int minLevel, GameDBSkill requiredSkill)
            {
                if (requiredSkill != null && minLevel == 4 && Ids.ModCharge())
                    minLevel = Ids.Resident;
            }
        }

        // ------------------------------------------------------------------ A/R = réanimateurs

        /// <summary>Un anesthésiste-réanimateur sait faire les gestes de réanimation (spécialité « Réanimation médicale » du jeu).</summary>
        [HarmonyPatch(typeof(SkillSet), nameof(SkillSet.HasSkill), new[] { typeof(GameDBSkill) })]
        private static class PatchARReanimateur
        {
            private static void Postfix(SkillSet __instance, GameDBSkill gameDBSkill, ref bool __result)
            {
                if (__result || gameDBSkill == null || gameDBSkill.DatabaseID.ToString() != Ids.SpecReaMed || !Ids.ModCharge())
                    return;
                var ar = Ids.Skill(Ids.SpecAR);
                if (ar != null && __instance.GetSkill(ar) != null)
                    __result = true;
            }
        }
    }
}

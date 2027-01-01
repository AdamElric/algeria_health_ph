using HarmonyLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Horaires du CHU : journée de 8 h à 16 h, garde de 16 h à 8 h (mod XML, Horaires_CHU_Algerie.xml).
    /// Le jeu lit ces horaires dans sa base de données, sauf l'heure de départ des employés vers
    /// l'hôpital, écrite en dur (7 h et 20 h) : on la reprend des horaires.
    /// </summary>
    internal static class Horaires
    {
        public static float DebutJournee()
        {
            var s = Database.Instance.GetEntry<GameDBSchedule>("SCHEDULE_OPENING_HOURS_STAFF");
            return s == null ? 7f : s.StartTime;
        }

        public static float DebutGarde()
        {
            var s = Database.Instance.GetEntry<GameDBSchedule>("SCHEDULE_OPENING_HOURS_STAFF_NIGHT");
            return s == null ? 20f : s.StartTime;
        }

        [HarmonyPatch(typeof(EmployeeComponent), nameof(EmployeeComponent.ShouldStartCommuting))]
        private static class PatchDepartPourLHopital
        {
            private static bool Prefix(EmployeeComponent __instance, ref bool __result)
            {
                if (!Ids.ModCharge())
                    return true;
                __result = false;
                float trajet = __instance.m_state.m_commuteTime;
                if (trajet < 0f)
                {
                    float debut = __instance.m_state.m_shift == Shift.DAY ? DebutJournee() : DebutGarde();
                    float h = DayTime.Instance.GetDayTimeHours();
                    __result = h < debut && h > debut + trajet;
                }
                return false;
            }
        }
    }
}

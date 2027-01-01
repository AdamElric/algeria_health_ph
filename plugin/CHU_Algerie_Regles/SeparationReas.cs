using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using GLib;
using HarmonyLib;
using Lopital;

namespace CHU_Algerie
{
    /// <summary>
    /// Deux réanimations :
    /// - DPT_ICU, la réanimation du jeu, devient la réanimation chirurgicale des A/R
    ///   (patients opérés, polytraumatisés, patients des services chirurgicaux) ;
    /// - DPT_ALG_REA_MEDICALE (mod XML) reçoit les patients médicaux.
    ///
    /// Le code du jeu écrit « DPT_ICU » en dur à une soixantaine d'endroits. Au démarrage, on
    /// repère avec Mono.Cecil toutes les méthodes qui contiennent cette chaîne et on les réécrit :
    /// - « GetDepartmentOfType(DPT_ICU) » devient « la réa qui convient à ce patient » ;
    /// - « service == DPT_ICU » devient vrai aussi pour la réanimation médicale, pour qu'elle
    ///   se comporte en tout point comme une réanimation.
    /// </summary>
    internal static class SeparationReas
    {
        [ThreadStatic] internal static Entity t_patient;

        private static GameDBDepartment s_icu, s_med;
        private static Database s_base;

        private static void Cache()
        {
            if (s_base == Database.Instance && s_icu != null)
                return;
            s_base = Database.Instance;
            s_icu = Ids.Dpt(Ids.ReaAR);
            s_med = Ids.Dpt(Ids.ReaMed);
        }

        // ------------------------------------------------------------------ appelées par le code réécrit

        /// <summary>Remplace « a == b » quand b vaut DPT_ICU : la réa médicale compte comme une réa.</summary>
        public static bool EgalIcu(object a, object b)
        {
            if (ReferenceEquals(a, b))
                return true;
            if (a == null || b == null)
                return false;
            Cache();
            if (s_med == null)
                return false;
            return (ReferenceEquals(a, s_med) && ReferenceEquals(b, s_icu)) || (ReferenceEquals(a, s_icu) && ReferenceEquals(b, s_med));
        }

        /// <summary>Remplace « GetDepartmentOfType(DPT_ICU) » : choisit la réanimation selon le patient.</summary>
        public static Department ReaPour(MapScriptInterface msi, GameDBDepartment type, object contexte)
        {
            Department choisi = msi.GetDepartmentOfType(type);
            Cache();
            if (s_med == null || !ReferenceEquals(type, s_icu))
                return choisi;
            try
            {
                Department ar = choisi;
                Department med = msi.GetDepartmentOfType(s_med);
                if (med == null)
                    return ar;
                var dpt = contexte as Department;
                if (dpt == med || dpt == ar)
                    return dpt;
                Entity patient = Patient(contexte) ?? t_patient;
                if (patient == null)
                    return ar; // sans patient (bloc, anesthésistes…) : le département A/R
                return EstChirurgical(patient, ar, med) ? ar : med;
            }
            catch (Exception e)
            {
                Plugin.Log.LogWarning("Choix de la réanimation : " + e.Message);
                return choisi;
            }
        }

        internal static Entity Patient(object contexte)
        {
            Entity e = null;
            var composant = contexte as GLib.Component;
            if (composant != null)
                e = composant.m_entity;
            else if (contexte is ProcedureScript script)
                e = script.m_stateData.m_procedureScene.m_patient.GetEntity();
            return e != null && e.GetComponent<BehaviorPatient>() != null ? e : null;
        }

        /// <summary>Complication chirurgicale : patient opéré ou à opérer, polytraumatisé, ou venant d'un service chirurgical.</summary>
        public static bool EstChirurgical(Entity patient, Department ar, Department med)
        {
            var bp = patient.GetComponent<BehaviorPatient>();
            Department actuel = bp.m_state.m_department.GetEntity();
            if (actuel == ar) return true;
            if (actuel == med) return false;

            var pc = patient.GetComponent<ProcedureComponent>();
            if (pc != null)
            {
                if (pc.DidPatientHaveSurgery() || pc.IsPatientInSurgery())
                    return true;
                foreach (var prevu in pc.m_state.m_procedureQueue.m_plannedTreatmentStates)
                    if (prevu.m_treatment.Entry != null && prevu.m_treatment.Entry.TreatmentType == TreatmentType.SURGERY)
                        return true;
            }
            var hc = patient.GetComponent<HospitalizationComponent>();
            if (hc != null && hc.m_state.m_hospitalizationTreatment != null && hc.m_state.m_hospitalizationTreatment.Entry != null
                && hc.m_state.m_hospitalizationTreatment.Entry.DatabaseID.ToString() == "TRT_HOSPITALIZATION_TRAUMA")
                return true;
            if (EstServiceChirurgical(actuel == null ? null : actuel.GetDepartmentType()))
                return true;
            var diag = bp.m_state.m_medicalCondition.m_diagnosedMedicalCondition;
            if (diag != null && diag.Entry != null && EstServiceChirurgical(diag.Entry.DepartmentRef.Entry))
                return true;
            return false;
        }

        private static bool EstServiceChirurgical(GameDBDepartment t)
        {
            if (t == null) return false;
            string id = t.DatabaseID.ToString();
            return id == Ids.ChirurgieGenerale || id == Ids.Orthopedie || id == Ids.Traumatologie;
        }

        // ------------------------------------------------------------------ contexte patient

        // Department.CanHospitalize ne connaît pas le patient : on le retient pendant ces appels.
        [HarmonyPatch(typeof(ProcedureComponent), "GetHospitalizations")]
        private static class ContexteHospitalisations
        {
            private static void Prefix(BehaviorPatient behaviorPatient) { t_patient = behaviorPatient == null ? null : behaviorPatient.m_entity; }
            private static void Finalizer() { t_patient = null; }
        }

        [HarmonyPatch(typeof(BehaviorPatient), "ObservationCheck")]
        private static class ContexteObservation
        {
            private static void Prefix(BehaviorPatient __instance) { t_patient = __instance.m_entity; }
            private static void Finalizer() { t_patient = null; }
        }

        // ------------------------------------------------------------------ réécriture du code du jeu

        private static readonly MethodInfo s_egal = AccessTools.Method(typeof(SeparationReas), nameof(EgalIcu));
        private static readonly MethodInfo s_reaPour = AccessTools.Method(typeof(SeparationReas), nameof(ReaPour));

        public static int AppliquerTranspileur(Harmony harmony)
        {
            var asm = typeof(Department).Assembly;
            var methodes = new List<MethodBase>();
            using (var def = Mono.Cecil.AssemblyDefinition.ReadAssembly(asm.Location))
            {
                foreach (var type in def.MainModule.GetTypes())
                {
                    foreach (var m in type.Methods)
                    {
                        if (!m.HasBody || m.IsConstructor || m.HasGenericParameters || type.HasGenericParameters)
                            continue;
                        // méthodes qui citent la réa ou la radiologie en dur, ou qui cherchent le service
                        // où se fait un examen (DetachedDepartmentRef : radiologie, laboratoire…)
                        if (!m.Body.Instructions.Any(i =>
                                (i.OpCode.Code == Mono.Cecil.Cil.Code.Ldstr && ((i.Operand as string) == Ids.ReaAR || (i.Operand as string) == Ids.Radiologie))
                                || ((i.OpCode.Code == Mono.Cecil.Cil.Code.Call || i.OpCode.Code == Mono.Cecil.Cil.Code.Callvirt)
                                    && i.Operand is Mono.Cecil.MethodReference r && r.Name == "get_DetachedDepartmentRef")))
                            continue;
                        try
                        {
                            var mb = asm.ManifestModule.ResolveMethod(m.MetadataToken.ToInt32());
                            if (mb != null) methodes.Add(mb);
                        }
                        catch (Exception e)
                        {
                            Plugin.Log.LogWarning("Méthode ignorée " + type.FullName + "." + m.Name + " : " + e.Message);
                        }
                    }
                }
            }
            var transpileur = new HarmonyMethod(AccessTools.Method(typeof(SeparationReas), nameof(Transpileur)));
            int n = 0;
            foreach (var mb in methodes)
            {
                try
                {
                    harmony.Patch(mb, transpiler: transpileur);
                    n++;
                }
                catch (Exception e)
                {
                    Plugin.Log.LogError("Réécriture impossible de " + mb.DeclaringType + "." + mb.Name + " : " + e);
                }
            }
            return n;
        }

        private static bool EstGetEntryDepartement(CodeInstruction ci)
        {
            var mi = ci.operand as MethodInfo;
            return mi != null && (ci.opcode == OpCodes.Call || ci.opcode == OpCodes.Callvirt) && mi.Name == "GetEntry"
                   && mi.IsGenericMethod && mi.GetGenericArguments()[0] == typeof(GameDBDepartment);
        }

        private static readonly MethodInfo s_egalRadio = AccessTools.Method(typeof(Radiologie), nameof(Radiologie.EgalRadio));
        private static readonly MethodInfo s_radioPour = AccessTools.Method(typeof(Radiologie), nameof(Radiologie.RadioPour));

        private static bool EstGetDepartmentOfType(CodeInstruction ci)
        {
            var mi = ci.operand as MethodInfo;
            return mi != null && (ci.opcode == OpCodes.Call || ci.opcode == OpCodes.Callvirt)
                   && mi.Name == "GetDepartmentOfType" && mi.DeclaringType == typeof(MapScriptInterface);
        }

        private static IEnumerable<CodeInstruction> Transpileur(IEnumerable<CodeInstruction> instructions, MethodBase original)
        {
            var codes = new List<CodeInstruction>(instructions);
            var contexte = original.IsStatic ? OpCodes.Ldnull : OpCodes.Ldarg_0;
            bool serviceDExamen = codes.Any(c => (c.operand as MethodInfo) != null && ((MethodInfo)c.operand).Name == "get_DetachedDepartmentRef");
            for (int i = 0; i < codes.Count; i++)
            {
                // 1) GetDepartmentOfType(<service d'un examen>) : la radiologie qui convient au patient
                if (serviceDExamen && EstGetDepartmentOfType(codes[i]) && (i < 2 || !(codes[i - 2].opcode == OpCodes.Ldstr && EstGetEntryDepartement(codes[i - 1]))))
                {
                    var appel = codes[i];
                    var ctx = new CodeInstruction(contexte);
                    ctx.labels.AddRange(appel.labels);
                    appel.labels.Clear();
                    appel.opcode = OpCodes.Call;
                    appel.operand = s_radioPour;
                    codes.Insert(i, ctx);
                    i++;
                    continue;
                }
                if (i + 2 >= codes.Count || codes[i].opcode != OpCodes.Ldstr || !EstGetEntryDepartement(codes[i + 1]))
                    continue;
                string id = codes[i].operand as string;
                MethodInfo pour, egal;
                if (id == Ids.ReaAR) { pour = s_reaPour; egal = s_egal; }
                else if (id == Ids.Radiologie) { pour = s_radioPour; egal = s_egalRadio; }
                else continue;

                var suivante = codes[i + 2];
                if (EstGetDepartmentOfType(suivante))
                {
                    // pile : [msi, service] -> on ajoute le contexte (this, ou null) puis ReaPour / RadioPour
                    suivante.opcode = OpCodes.Call;
                    suivante.operand = pour;
                    codes.Insert(i + 2, new CodeInstruction(contexte));
                    continue;
                }
                var op = suivante.opcode;
                if (op == OpCodes.Ceq)
                {
                    suivante.opcode = OpCodes.Call;
                    suivante.operand = egal;
                }
                else if (op == OpCodes.Beq || op == OpCodes.Beq_S || op == OpCodes.Bne_Un || op == OpCodes.Bne_Un_S)
                {
                    object cible = suivante.operand;
                    bool estEgal = op == OpCodes.Beq || op == OpCodes.Beq_S;
                    suivante.opcode = OpCodes.Call;
                    suivante.operand = egal;
                    codes.Insert(i + 3, new CodeInstruction(estEgal ? OpCodes.Brtrue : OpCodes.Brfalse, cible));
                }
            }
            return codes;
        }
    }
}

using System;
using BepInEx;
using BepInEx.Logging;
using HarmonyLib;
using UnityEngine;

namespace CHU_Algerie
{
    /// <summary>
    /// Règles du CHU algérien qui ne peuvent pas s'écrire en XML :
    /// - un service ne fonctionne pas sans Professeur, qui en devient le chef ;
    /// - réanimation A/R (complications chirurgicales) séparée de la réanimation médicale ;
    /// - les A/R dépendent du département d'anesthésie-réanimation ;
    /// - rôles par grade (interne, résident, professeur) et centre de trauma tenu par les A/R.
    /// Le contenu (services, textes, pathologies) est dans le mod XML CHU_Algerie.
    /// </summary>
    [BepInPlugin(Guid, "CHU Algérie : règles", Version)]
    public class Plugin : BaseUnityPlugin
    {
        public const string Guid = "adamelric.chu_algerie.regles";
        public const string Version = "0.3.1";

        internal static ManualLogSource Log;
        private float m_prochaineVerification;
        private static bool s_patchsPoses;

        private void Awake()
        {
            Log = Logger;
            // Les autres patchs sont posés une fois les mods XML chargés : certaines
            // classes du jeu (HiringManager...) lisent la base de données dès leur
            // création, et elle n'est pas encore chargée quand le plugin démarre.
            var apresMods = AccessTools.Method(typeof(TitleScreenController), "LoadAddons");
            if (apresMods != null)
                new Harmony(Guid + ".demarrage").Patch(apresMods,
                    postfix: new HarmonyMethod(typeof(Plugin), nameof(ApresChargementDesMods)));
        }

        private static void ApresChargementDesMods()
        {
            if (!s_patchsPoses && BaseChargee())
                PoserLesPatchs();
        }

        private static readonly System.Reflection.FieldInfo s_instanceBase =
            AccessTools.Field(typeof(Database), "instance");

        private static bool BaseChargee()
        {
            var db = s_instanceBase == null ? null : s_instanceBase.GetValue(null) as Database;
            return db != null && db.Loaded;
        }

        private static void PoserLesPatchs()
        {
            s_patchsPoses = true;
            var harmony = new Harmony(Guid);
            foreach (var type in AccessTools.GetTypesFromAssembly(typeof(Plugin).Assembly))
            {
                try
                {
                    harmony.CreateClassProcessor(type).Patch();
                }
                catch (Exception e)
                {
                    Log.LogError("Patch " + type.Name + " : " + e);
                }
            }
            int n = 0;
            try
            {
                n = SeparationReas.AppliquerTranspileur(harmony);
            }
            catch (Exception e)
            {
                Log.LogError(e);
            }
            string bilan = "CHU Algérie " + Version + " : règles chargées (" + n + " méthodes du jeu adaptées aux deux réanimations).";
            Log.LogInfo(bilan);
            Debug.Log(bilan); // aussi dans le journal du jeu (output_log.txt)
        }

        private void OnGUI()
        {
            if (!s_patchsPoses || !Ids.ModCharge() || Lopital.Hospital.Instance == null)
                return;
            try
            {
                Gardes.Dessiner();
            }
            catch (Exception e)
            {
                Log.LogError(e);
            }
        }

        private bool m_updateVu;

        private void Update()
        {
            if (!m_updateVu)
            {
                m_updateVu = true;
                Log.LogInfo("Boucle du plugin active.");
            }
            if (s_patchsPoses)
                Gardes.Touches();
            if (Time.unscaledTime < m_prochaineVerification)
                return;
            m_prochaineVerification = Time.unscaledTime + 1f;
            if (!s_patchsPoses)
            {
                if (!BaseChargee())
                    return;
                PoserLesPatchs();
            }
            try
            {
                if (Ids.ModCharge() && Lopital.Hospital.Instance != null && Lopital.Hospital.Instance.m_departments != null)
                {
                    ChefDeService.VerifierTousLesServices();
                    DepartementAR.RattacherLesAR();
                    Radiologie.RattacherLesRadiologues();
                    Gardes.Verifier();
                }
            }
            catch (Exception e)
            {
                Log.LogError(e);
            }
        }
    }
}

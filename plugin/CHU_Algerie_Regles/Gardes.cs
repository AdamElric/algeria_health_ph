using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using GLib;
using Lopital;
using UnityEngine;

namespace CHU_Algerie
{
    /// <summary>
    /// Gardes du CHU.
    /// - Composition d'une garde (équipe de nuit d'un service) : 1 interne (s'il y en a), jusqu'à
    ///   3 résidents, 1 maître-assistant (MAHU) ou maître de conférences (MC). Vérifiée quand le
    ///   joueur affecte un médecin la nuit.
    /// - Liste de garde du mois (touche F8) : pour chaque service, qui est de garde chaque jour.
    ///   Le médecin de garde fait sa journée (8 h - 16 h), prend la garde à 16 h jusqu'au lendemain
    ///   8 h, puis récupère : il revient le surlendemain à 8 h.
    ///   Concrètement, à 16 h le plugin passe les médecins de garde du jour sur un poste de nuit du
    ///   service (salle de garde, UMC…) et remet ceux de la veille sur leur poste de jour.
    /// La liste est enregistrée à côté des sauvegardes du jeu (dossier CHU_Algerie_gardes), un fichier par hôpital.
    /// </summary>
    internal static class Gardes
    {
        public const int Jours = 30;

        // ------------------------------------------------------------------ composition

        public enum Categorie { Aucune, Interne, Resident, Senior }

        public static Categorie CategorieDe(Entity medecin)
        {
            int g = Ids.Grade(medecin);
            if (g == Ids.Interne) return Categorie.Interne;
            if (g == Ids.Resident) return Categorie.Resident;
            if (g == Ids.MaitreAssistant || g == Ids.MaitreAssistant + 1) return Categorie.Senior;
            return Categorie.Aucune;
        }

        public static int Maximum(Categorie c)
        {
            switch (c)
            {
                case Categorie.Interne: return 1;
                case Categorie.Resident: return 3;
                case Categorie.Senior: return 1;
                default: return 0;
            }
        }

        [ThreadStatic] public static bool t_automatique;

        /// <summary>Refus si ce médecin rend la garde du service trop nombreuse dans sa catégorie.</summary>
        public static string VerifierComposition(Entity perso, Department service)
        {
            if (t_automatique || service == null || !Ids.EstMedecin(perso))
                return null;
            var c = CategorieDe(perso);
            if (c == Categorie.Aucune)
                return null;
            int n = 0;
            foreach (var p in service.m_departmentPersistentData.m_doctors)
            {
                Entity m = p.GetEntity();
                if (m == null || m == perso) continue;
                var emp = Ids.Employe(m);
                if (emp.IsFired() || emp.m_state.m_shift != Shift.NIGHT || emp.m_state.m_homeRoom.GetEntity() == null) continue;
                if (CategorieDe(m) == c) n++;
            }
            return n >= Maximum(c) ? "ALG_REGLE_GARDE_COMPOSITION" : null;
        }

        // ------------------------------------------------------------------ données

        private class Donnees
        {
            public string Hopital;
            public bool Automatique = true;
            public int DernierJourApplique = -1;
            // service -> jour -> médecins de garde
            public Dictionary<string, Dictionary<int, List<uint>>> Liste = new Dictionary<string, Dictionary<int, List<uint>>>();
            // médecin de garde -> poste de jour à retrouver après la récupération
            public Dictionary<uint, uint> EnGarde = new Dictionary<uint, uint>();
        }

        private static Donnees s_d;
        private static object s_hopitalCharge;

        private static string Dossier()
        {
            return Path.Combine(Application.persistentDataPath, "CHU_Algerie_gardes");
        }

        private static string Fichier(string hopital)
        {
            var sb = new StringBuilder();
            foreach (char ch in string.IsNullOrEmpty(hopital) ? "hopital_sans_nom" : hopital)
                sb.Append(char.IsLetterOrDigit(ch) ? ch : '_');
            return Path.Combine(Dossier(), sb + ".txt");
        }

        private static string NomHopital()
        {
            return Hospital.Instance.m_state == null ? "" : (Hospital.Instance.m_state.m_hospitalName ?? "");
        }

        /// <summary>Charge la liste de l'hôpital en cours (au chargement d'une partie ou si on la renomme).</summary>
        private static Donnees D()
        {
            string nom = NomHopital();
            if (s_d != null && ReferenceEquals(s_hopitalCharge, Hospital.Instance) && s_d.Hopital == nom)
                return s_d;
            s_hopitalCharge = Hospital.Instance;
            s_d = Lire(nom);
            return s_d;
        }

        private static Donnees Lire(string nom)
        {
            var d = new Donnees { Hopital = nom };
            try
            {
                string f = Fichier(nom);
                if (!File.Exists(f))
                    return d;
                foreach (var ligne in File.ReadAllLines(f))
                {
                    var p = ligne.Split(' ');
                    if (p.Length >= 2 && p[0] == "automatique") d.Automatique = p[1] == "1";
                    else if (p.Length >= 2 && p[0] == "applique") d.DernierJourApplique = int.Parse(p[1]);
                    else if (p.Length >= 3 && p[0] == "engarde") d.EnGarde[uint.Parse(p[1])] = uint.Parse(p[2]);
                    else if (p.Length >= 3 && p[0] == "garde")
                    {
                        var jours = Service(d, p[1]);
                        var ids = new List<uint>();
                        if (p.Length >= 4)
                            foreach (var s in p[3].Split(','))
                                if (s.Length > 0) ids.Add(uint.Parse(s));
                        jours[int.Parse(p[2])] = ids;
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Log.LogWarning("Liste de garde illisible : " + e.Message);
            }
            return d;
        }

        private static void Ecrire()
        {
            try
            {
                var d = D();
                Directory.CreateDirectory(Dossier());
                var sb = new StringBuilder();
                sb.AppendLine("automatique " + (d.Automatique ? "1" : "0"));
                sb.AppendLine("applique " + d.DernierJourApplique);
                foreach (var kv in d.EnGarde)
                    sb.AppendLine("engarde " + kv.Key + " " + kv.Value);
                foreach (var s in d.Liste)
                    foreach (var j in s.Value)
                        sb.AppendLine("garde " + s.Key + " " + j.Key + " " + string.Join(",", j.Value.Select(x => x.ToString()).ToArray()));
                File.WriteAllText(Fichier(d.Hopital), sb.ToString());
            }
            catch (Exception e)
            {
                Plugin.Log.LogWarning("Liste de garde non enregistrée : " + e.Message);
            }
        }

        private static Dictionary<int, List<uint>> Service(Donnees d, string id)
        {
            Dictionary<int, List<uint>> j;
            if (!d.Liste.TryGetValue(id, out j))
                d.Liste[id] = j = new Dictionary<int, List<uint>>();
            return j;
        }

        private static string IdService(Department s)
        {
            return s.GetDepartmentType().DatabaseID.ToString();
        }

        private static Entity Par(uint id)
        {
            return id == 0 ? null : EntityManager.GetInstance().GetEntity(id);
        }

        // ------------------------------------------------------------------ génération

        /// <summary>Médecins qui peuvent prendre des gardes : équipe de jour, Interne à MC (pas de Professeur).</summary>
        private static List<Entity> MedecinsDeGarde(Department s)
        {
            var d = D();
            var liste = new List<Entity>();
            foreach (var p in s.m_departmentPersistentData.m_doctors)
            {
                Entity m = p.GetEntity();
                if (m == null || CategorieDe(m) == Categorie.Aucune) continue;
                var emp = Ids.Employe(m);
                if (emp.IsFired()) continue;
                bool equipeDeJour = emp.m_state.m_shift == Shift.DAY || d.EnGarde.ContainsKey(m.GetEntityID());
                if (equipeDeJour) liste.Add(m);
            }
            return liste;
        }

        public static int PremierJourAPlanifier()
        {
            int jour = DayTime.Instance.GetDay();
            return DayTime.Instance.GetDayTimeHours() < Horaires.DebutGarde() ? jour : jour + 1;
        }

        /// <summary>Répartit les gardes des 30 prochains jours, à tour de rôle, sans deux gardes de suite.</summary>
        public static void Generer(Department s)
        {
            var d = D();
            var jours = Service(d, IdService(s));
            int debut = PremierJourAPlanifier();
            foreach (var k in jours.Keys.Where(k => k >= debut).ToList())
                jours.Remove(k);
            var medecins = MedecinsDeGarde(s);
            var derniere = new Dictionary<uint, int>();
            List<uint> veille;
            foreach (var m in medecins)
                derniere[m.GetEntityID()] = int.MinValue / 2;
            if (jours.TryGetValue(debut - 1, out veille))
                foreach (var id in veille) derniere[id] = debut - 1;
            for (int j = debut; j < debut + Jours; j++)
            {
                var garde = new List<uint>();
                foreach (Categorie c in new[] { Categorie.Senior, Categorie.Resident, Categorie.Interne })
                {
                    var choix = medecins.Where(m => CategorieDe(m) == c && derniere[m.GetEntityID()] < j - 1)
                                        .OrderBy(m => derniere[m.GetEntityID()]).ThenBy(m => m.GetEntityID())
                                        .Take(Maximum(c)).ToList();
                    foreach (var m in choix)
                    {
                        garde.Add(m.GetEntityID());
                        derniere[m.GetEntityID()] = j;
                    }
                }
                jours[j] = garde;
            }
            Ecrire();
        }

        public static void Effacer(Department s)
        {
            var jours = Service(D(), IdService(s));
            int debut = PremierJourAPlanifier();
            foreach (var k in jours.Keys.Where(k => k >= debut).ToList())
                jours.Remove(k);
            Ecrire();
        }

        // ------------------------------------------------------------------ application chaque jour à 16 h

        public static void Verifier()
        {
            var d = D();
            if (!d.Automatique || DayTime.Instance == null)
                return;
            int jour = DayTime.Instance.GetDay();
            if (d.DernierJourApplique >= jour || DayTime.Instance.GetDayTimeHours() < Horaires.DebutGarde())
                return;
            d.DernierJourApplique = jour;
            t_automatique = true;
            try
            {
                // 1) fin de récupération : l'équipe de la veille reprend son poste de jour
                foreach (var kv in d.EnGarde.ToList())
                {
                    RemettreDeJour(Par(kv.Key), Par(kv.Value) as TileObject);
                    d.EnGarde.Remove(kv.Key);
                }
                // 2) l'équipe du jour prend la garde
                foreach (var s in Hospital.Instance.m_departments)
                {
                    Dictionary<int, List<uint>> jours;
                    List<uint> garde;
                    if (!d.Liste.TryGetValue(IdService(s), out jours) || !jours.TryGetValue(jour, out garde))
                        continue;
                    foreach (var id in garde)
                    {
                        Entity m = Par(id);
                        var emp = Ids.Employe(m);
                        if (emp == null || emp.IsFired() || emp.m_state.m_department.GetEntity() != s || emp.m_state.m_shift != Shift.DAY)
                            continue;
                        TileObject posteDeJour = emp.m_state.m_workDesk.GetEntity();
                        TileObject posteDeNuit = PosteDeNuit(s, m);
                        if (posteDeNuit == null)
                        {
                            Plugin.Log.LogWarning("Pas de poste de garde libre pour " + Nom(m) + " (" + IdService(s) + ")");
                            continue;
                        }
                        Affecter(m, posteDeNuit, Shift.NIGHT);
                        d.EnGarde[id] = posteDeJour == null ? 0u : posteDeJour.GetEntityID();
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Liste de garde : " + e);
            }
            finally
            {
                t_automatique = false;
                Ecrire();
            }
        }

        /// <summary>Un poste de nuit libre du service : salle de garde, ou bureau des UMC.</summary>
        private static TileObject PosteDeNuit(Department s, Entity m)
        {
            var msi = MapScriptInterface.Instance;
            TileObject meilleur = null;
            int rang = int.MaxValue;
            foreach (var p in s.m_departmentPersistentData.m_objects)
            {
                TileObject o = p.GetEntity();
                if (o == null || !o.HasTag("pc") || o.IsBroken() || !o.IsValid() || o.GetWorkspaceOwner(Shift.NIGHT) != null)
                    continue;
                Room salle = msi.GetRoomAt(o.m_state.m_position, o.GetFloorIndex());
                if (salle == null || salle.m_roomPersistentData.m_department.GetEntity() != s)
                    continue;
                var type = salle.m_roomPersistentData.m_roomType.Entry;
                if (!type.HasTag("doctor_workspace") || type.NoNightShift)
                    continue;
                if (salle.m_roomPersistentData.m_valid != RoomValidity.OK && salle.m_roomPersistentData.m_valid != RoomValidity.MISSING_STAFF)
                    continue;
                if (type.RequiredSkill != null && !Ids.Employe(m).m_state.m_skillSet.HasSkill(type.RequiredSkill.Entry))
                    continue;
                bool salleDeGarde = type.DatabaseID.ToString() == Ids.SalleDeGarde;
                bool umc = IdService(s) == Ids.Urgences;
                if (type.AcceptsOutpatients && (!umc || salle.GetEmployeeCount(Shift.NIGHT) > 0))
                    continue; // une seule personne par bureau de consultation, et seulement aux UMC la nuit
                if (!type.AcceptsOutpatients && !salleDeGarde)
                    continue;
                if (RolesParGrade.Verifier(m, salle, Shift.NIGHT) != null)
                    continue;
                int r = salleDeGarde ? 0 : 1;
                if (r < rang) { rang = r; meilleur = o; }
            }
            return meilleur;
        }

        private static void RemettreDeJour(Entity m, TileObject posteDeJour)
        {
            var emp = Ids.Employe(m);
            if (emp == null || emp.IsFired() || emp.m_state.m_shift != Shift.NIGHT)
                return;
            if (posteDeJour != null && posteDeJour.GetWorkspaceOwner(Shift.DAY) == null)
                Affecter(m, posteDeJour, Shift.DAY);
            else
                LogisticsUIController.SwitchShift(m, Shift.DAY);
        }

        /// <summary>Même enchaînement que l'affectation d'un poste par le joueur (écran de logistique).</summary>
        private static void Affecter(Entity m, TileObject poste, Shift equipe)
        {
            var h = Hospital.Instance;
            int etage = h.m_currentFloorIndex;
            var etat = MapEditorController.sm_instance.m_mapEditorState;
            var actif = h.m_activeDepartment;
            try
            {
                h.m_currentFloorIndex = poste.GetFloorIndex(); // SetWorkspace cherche la salle sur l'étage affiché
                LogisticsUIController.SetWorkspace(m, poste.m_state.m_position, poste, equipe);
                var emp = Ids.Employe(m);
                emp.FindWorkplace();
                var doc = m.GetComponent<BehaviorDoctor>();
                if (doc != null && doc.IsFree())
                    doc.GoToWorkPlace();
            }
            finally
            {
                h.m_currentFloorIndex = etage;
                MapEditorController.sm_instance.m_mapEditorState = etat;
                h.m_activeDepartment = actif;
            }
        }

        private static string Nom(Entity m)
        {
            var info = m == null ? null : m.GetComponent<CharacterPersonalInfoComponent>();
            return info == null ? "?" : info.m_personalInfo.GetFullName();
        }

        // ------------------------------------------------------------------ fenêtre (F8)

        private static bool s_visible;
        private static Rect s_fenetre = new Rect(80, 80, 620, 560);
        private static Vector2 s_defilement;
        private static int s_service;
        private static int s_jourChoisi = -1;

        public static void Touches()
        {
            if (Input.GetKeyDown(KeyCode.F8))
                s_visible = !s_visible;
        }

        public static void Dessiner()
        {
            if (!s_visible || Hospital.Instance == null || Hospital.Instance.m_departments == null || DayTime.Instance == null)
                return;
            s_fenetre = GUILayout.Window(0x43485541, s_fenetre, Fenetre, "Liste de garde du mois (F8 pour fermer)");
        }

        private static void Fenetre(int id)
        {
            try
            {
                var d = D();
                var services = Hospital.Instance.m_departments.Where(s => s.m_departmentPersistentData.m_doctors.Count > 0).ToList();
                if (services.Count == 0)
                {
                    GUILayout.Label("Aucun service n'a de médecins.");
                    GUI.DragWindow();
                    return;
                }
                s_service = Mathf.Clamp(s_service, 0, services.Count - 1);
                var noms = services.Select(s => Ids.Texte(s.GetDepartmentType().DatabaseID.ToString())).ToArray();
                s_service = GUILayout.SelectionGrid(s_service, noms, 3);
                var service = services[s_service];

                GUILayout.BeginHorizontal();
                if (GUILayout.Button("Générer la liste (30 jours)")) { Generer(service); s_jourChoisi = -1; }
                if (GUILayout.Button("Effacer la liste")) { Effacer(service); s_jourChoisi = -1; }
                bool auto = GUILayout.Toggle(d.Automatique, "Appliquer à 16 h");
                if (auto != d.Automatique) { d.Automatique = auto; Ecrire(); }
                GUILayout.EndHorizontal();

                int aujourdhui = DayTime.Instance.GetDay();
                GUILayout.Label("Garde de 16 h au lendemain 8 h, puis récupération. Garde : 1 interne, jusqu'à 3 résidents, 1 MAHU ou MC. "
                                + "Cliquez sur un jour pour le modifier.");
                var recup = d.EnGarde.Keys.Select(Par).Where(m => m != null && Ids.Employe(m).m_state.m_department.GetEntity() == service).ToList();
                if (recup.Count > 0)
                    GUILayout.Label("De garde ou en récupération : " + string.Join(", ", recup.Select(Nom).ToArray()));

                var jours = Service(d, IdService(service));
                s_defilement = GUILayout.BeginScrollView(s_defilement, GUILayout.Height(250));
                foreach (var j in jours.Keys.Where(k => k >= aujourdhui - 1).OrderBy(k => k))
                {
                    string texte = "Jour " + j + (j == aujourdhui ? " (aujourd'hui)" : "") + " : "
                                   + (jours[j].Count == 0 ? "personne" : string.Join(", ", jours[j].Select(x => Nom(Par(x)) + " (" + Ids.Texte("DOCTOR_LEVEL_" + Ids.Grade(Par(x))) + ")").ToArray()));
                    if (GUILayout.Button(texte, GUI.skin.label))
                        s_jourChoisi = j;
                }
                if (jours.Count == 0)
                    GUILayout.Label("Pas encore de liste pour ce service.");
                GUILayout.EndScrollView();

                if (s_jourChoisi >= 0 && jours.ContainsKey(s_jourChoisi))
                {
                    GUILayout.Label("Jour " + s_jourChoisi + " : cochez les médecins de garde.");
                    var garde = jours[s_jourChoisi];
                    foreach (var m in MedecinsDeGarde(service))
                    {
                        uint mid = m.GetEntityID();
                        bool avant = garde.Contains(mid);
                        bool apres = GUILayout.Toggle(avant, Nom(m) + " (" + Ids.Texte("DOCTOR_LEVEL_" + Ids.Grade(m)) + ")");
                        if (apres == avant) continue;
                        if (apres)
                        {
                            var c = CategorieDe(m);
                            if (garde.Count(x => CategorieDe(Par(x)) == c) >= Maximum(c))
                                Ids.Refuser("ALG_REGLE_GARDE_COMPOSITION");
                            else if (s_jourChoisi == DayTime.Instance.GetDay() && d.DernierJourApplique >= s_jourChoisi)
                                Ids.Refuser("ALG_REGLE_GARDE_COMMENCEE");
                            else
                                garde.Add(mid);
                        }
                        else garde.Remove(mid);
                        Ecrire();
                    }
                }
            }
            catch (Exception e)
            {
                GUILayout.Label("Erreur : " + e.Message);
            }
            GUI.DragWindow();
        }
    }
}

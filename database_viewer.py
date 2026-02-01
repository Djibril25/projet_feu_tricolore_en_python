
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime

class DatabaseViewer:
    """Fenêtre pour consulter la base de données"""

    def __init__(self, database):
        """Initialise la visionneuse"""
        self.database = database

        # Créer la fenêtre
        self.window = tk.Toplevel()
        self.window.title("📊 Visionneuse Base de Données - Simulation Feu Tricolore")
        self.window.geometry("1200x700")

        # Créer l'interface
        self.create_widgets()

        print("📊 Visionneuse de base de données ouverte")

    def create_widgets(self):
        """Crée tous les widgets"""

        # ===== PANNEAU DE FILTRAGE =====
        filter_frame = ttk.LabelFrame(self.window, text="🔍 Filtres et Recherche", padding="10")
        filter_frame.pack(fill="x", padx=10, pady=10)

        # Ligne 1 : Filtres
        ttk.Label(filter_frame, text="Type d'action:").grid(row=0, column=0, sticky="w", padx=5)
        self.type_filter = ttk.Combobox(filter_frame, width=15, state="readonly")
        self.type_filter.set("TOUS")
        self.type_filter['values'] = ("TOUS", "SIMULATION", "FEU", "VOITURE", "SCENARIO", "MANUEL")
        self.type_filter.grid(row=0, column=1, sticky="w", padx=5)
        self.type_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_logs())

        ttk.Label(filter_frame, text="État du feu:").grid(row=0, column=2, sticky="w", padx=5)
        self.state_filter = ttk.Combobox(filter_frame, width=15, state="readonly")
        self.state_filter.set("TOUS")
        self.state_filter['values'] = ("TOUS", "ROUGE", "ORANGE", "VERT")
        self.state_filter.grid(row=0, column=3, sticky="w", padx=5)
        self.state_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_logs())

        ttk.Label(filter_frame, text="Scénario:").grid(row=0, column=4, sticky="w", padx=5)
        self.scenario_filter = ttk.Combobox(filter_frame, width=20, state="readonly")
        self.scenario_filter.set("TOUS")
        self.scenario_filter['values'] = self.get_scenarios()
        self.scenario_filter.grid(row=0, column=5, sticky="w", padx=5)
        self.scenario_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_logs())

        # Ligne 2 : Recherche
        ttk.Label(filter_frame, text="Recherche:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(filter_frame, textvariable=self.search_var, width=40)
        search_entry.grid(row=1, column=1, columnspan=2, sticky="ew", padx=5, pady=5)
        search_entry.bind("<KeyRelease>", lambda e: self.refresh_logs())

        # Boutons
        btn_frame = ttk.Frame(filter_frame)
        btn_frame.grid(row=1, column=3, columnspan=3, sticky="e", padx=5)

        ttk.Button(btn_frame, text="🔄 Actualiser", command=self.refresh_logs).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="🗑️ Effacer les logs", command=self.clear_logs).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="💾 Exporter en CSV", command=self.export_csv).pack(side="left", padx=3)

        # ===== TABLEAU DES LOGS =====
        table_frame = ttk.LabelFrame(self.window, text="📋 Enregistrements", padding="10")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Créer le Treeview
        columns = ("ID", "Timestamp", "Type", "Action", "Feu", "Scénario", "Voiture", "X", "Y", "Vitesse")
        self.tree = ttk.Treeview(table_frame, columns=columns, height=20, show="headings")

        # Configurer les colonnes
        col_config = {
            "ID": 40,
            "Timestamp": 140,
            "Type": 90,
            "Action": 200,
            "Feu": 80,
            "Scénario": 150,
            "Voiture": 60,
            "X": 70,
            "Y": 70,
            "Vitesse": 70
        }

        for col, width in col_config.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        # Pack
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # ===== PANNEAU DE STATISTIQUES =====
        stats_frame = ttk.LabelFrame(self.window, text="📈 Statistiques", padding="10")
        stats_frame.pack(fill="x", padx=10, pady=10)

        self.stats_label = ttk.Label(stats_frame, text="Chargement...", justify="left")
        self.stats_label.pack(anchor="w")

        # Charger les logs au démarrage
        try:
            self.refresh_logs()
        except Exception as e:
            print(f"❌ Erreur lors du chargement: {e}")
            messagebox.showerror("Erreur", f"Erreur: {e}")

    def get_scenarios(self):
        """Récupère la liste des scénarios uniques"""
        try:
            self.database.cursor.execute("SELECT DISTINCT scenario FROM event_logs WHERE scenario != '' ORDER BY scenario")
            scenarios = [row[0] for row in self.database.cursor.fetchall()]
            return ("TOUS",) + tuple(scenarios)
        except Exception as e:
            print(f"⚠️ Erreur get_scenarios: {e}")
            return ("TOUS",)

    def refresh_logs(self):
        """Actualise l'affichage des logs selon les filtres"""
        try:
            # Effacer le tableau
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Construire la requête SQL
            query = "SELECT id, timestamp, type_action, action, etat_feu, scenario, id_voiture, position_x, position_y, vitesse FROM event_logs WHERE 1=1"
            params = []

            # Filtre type
            type_filter = self.type_filter.get()
            if type_filter and type_filter != "TOUS":
                query += " AND type_action = ?"
                params.append(type_filter)

            # Filtre état du feu
            state_filter = self.state_filter.get()
            if state_filter and state_filter != "TOUS":
                query += " AND etat_feu = ?"
                params.append(state_filter)

            # Filtre scénario
            scenario_filter = self.scenario_filter.get()
            if scenario_filter and scenario_filter != "TOUS":
                query += " AND scenario = ?"
                params.append(scenario_filter)

            # Recherche texte
            search = self.search_var.get()
            if search:
                query += " AND (action LIKE ? OR CAST(id_voiture AS TEXT) LIKE ?)"
                search_param = f"%{search}%"
                params.extend([search_param, search_param])

            # Trier par timestamp décroissant et limiter à 1000
            query += " ORDER BY timestamp DESC LIMIT 1000"

            # Exécuter
            self.database.cursor.execute(query, params)
            rows = self.database.cursor.fetchall()

            # Remplir le tableau
            for row in rows:
                # Convertir tous les éléments en strings propres
                display_values = []
                for i, v in enumerate(row):
                    if v is None:
                        display_values.append("-")
                    else:
                        # Convertir en string et limiter la longueur pour les colonnes longues
                        str_val = str(v)
                        if i == 3:  # Colonne Action
                            str_val = str_val[:80]  # Limiter à 80 caractères
                        display_values.append(str_val)

                # Insérer dans le tableau
                self.tree.insert("", "end", values=tuple(display_values[:10]))

            # Mettre à jour les statistiques
            self.update_stats(len(rows))

        except Exception as e:
            print(f"❌ Erreur refresh_logs: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Erreur", f"Erreur lors de la lecture:\n{e}")

    def update_stats(self, filtered_count):
        """Met à jour le panneau de statistiques"""
        try:
            # Compter le total
            self.database.cursor.execute("SELECT COUNT(*) FROM event_logs")
            total_count = self.database.cursor.fetchone()[0]

            stats_text = f"📊 Total: {total_count} logs | Affichés: {filtered_count}\n\n"

            # Répartition par type
            self.database.cursor.execute("""
                SELECT type_action, COUNT(*) as count 
                FROM event_logs 
                GROUP BY type_action 
                ORDER BY count DESC
            """)

            stats_text += "Répartition par type:\n"
            for type_action, count in self.database.cursor.fetchall():
                stats_text += f"  • {type_action}: {count}\n"

            # Voitures créées
            self.database.cursor.execute("""
                SELECT COUNT(DISTINCT id_voiture) FROM event_logs 
                WHERE type_action = 'VOITURE' AND id_voiture IS NOT NULL
            """)
            voiture_result = self.database.cursor.fetchone()
            voiture_count = voiture_result[0] if voiture_result else 0
            stats_text += f"\n🚗 Voitures uniques: {voiture_count}"

            self.stats_label.config(text=stats_text)

        except Exception as e:
            print(f"⚠️ Erreur update_stats: {e}")
            self.stats_label.config(text=f"Erreur: {e}")

    def clear_logs(self):
        """Efface tous les logs après confirmation"""
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir effacer TOUS les logs ?\n\nCette action est irréversible !"):
            try:
                self.database.cursor.execute("DELETE FROM event_logs")
                self.database.connection.commit()
                messagebox.showinfo("Succès", "Tous les logs ont été effacés")
                self.refresh_logs()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'effacement: {e}")

    def export_csv(self):
        """Exporte les logs en CSV"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )

        if not file_path:
            return

        try:
            self.database.cursor.execute("""
                SELECT id, timestamp, type_action, action, etat_feu, scenario, id_voiture, position_x, position_y, vitesse 
                FROM event_logs 
                ORDER BY timestamp DESC 
                LIMIT 10000
            """)
            rows = self.database.cursor.fetchall()

            # En-têtes
            headers = ["ID", "Timestamp", "Type", "Action", "État Feu", "Scénario", "Voiture", "Pos X", "Pos Y", "Vitesse"]

            with open(file_path, 'w', encoding='utf-8') as f:
                # Écrire en-têtes
                f.write(",".join(headers) + "\n")

                # Écrire données
                for row in rows:
                    row_str = []
                    for v in row:
                        if v is None:
                            row_str.append("-")
                        else:
                            # Échapper les guillemets et virgules dans les textes
                            str_v = str(v).replace('"', '""')
                            if ',' in str_v or '"' in str_v:
                                row_str.append(f'"{str_v}"')
                            else:
                                row_str.append(str_v)
                    f.write(",".join(row_str) + "\n")

            messagebox.showinfo("Succès", f"Logs exportés dans:\n{file_path}")
            print(f"📁 Logs exportés: {file_path}")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export: {e}")
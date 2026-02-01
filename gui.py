
import tkinter as tk
from tkinter import ttk
from database_viewer import DatabaseViewer

class ControlPanel:
    """Panneau de contrôle Tkinter"""

    def __init__(self, root, traffic_light, scenario_manager, vehicle_manager, logger):
        """Initialise le panneau de contrôle"""
        self.root = root
        self.traffic_light = traffic_light
        self.scenario_manager = scenario_manager
        self.vehicle_manager = vehicle_manager
        self.logger = logger

        # Variables d'état
        self.simulation_running = False
        self.simulation_paused = False

        # Créer l'interface
        self.create_widgets()

        print("🎛️ Panneau de contrôle initialisé")

    def create_widgets(self):
        """Crée tous les widgets de l'interface"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Titre
        title_label = ttk.Label(
            main_frame,
            text="🚦 Simulation Feu Tricolore - Ville de Thiès",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=4, pady=10)

        # Section 1: Contrôles de simulation
        sim_frame = ttk.LabelFrame(main_frame, text="Contrôles de Simulation", padding="10")
        sim_frame.grid(row=1, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))

        # Boutons de contrôle
        self.play_button = ttk.Button(
            sim_frame,
            text="▶ PLAY",
            command=self.play_simulation,
            width=15
        )
        self.play_button.grid(row=0, column=0, padx=5)

        self.pause_button = ttk.Button(
            sim_frame,
            text="⏸ PAUSE",
            command=self.pause_simulation,
            width=15,
            state="disabled"
        )
        self.pause_button.grid(row=0, column=1, padx=5)

        self.stop_button = ttk.Button(
            sim_frame,
            text="⏹ STOP",
            command=self.stop_simulation,
            width=15,
            state="disabled"
        )
        self.stop_button.grid(row=0, column=2, padx=5)

        self.reset_button = ttk.Button(
            sim_frame,
            text="🔄 RÉINITIALISER",
            command=self.reset_simulation,
            width=15
        )
        self.reset_button.grid(row=0, column=3, padx=5)

        # Section 2: Scénarios
        scenario_frame = ttk.LabelFrame(main_frame, text="Scénarios de Circulation", padding="10")
        scenario_frame.grid(row=2, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))

        # Boutons de scénarios
        scenarios = [
            ("🚗 Circulation normale", "normal"),
            ("🚦 Heure de pointe", "peak"),
            ("🌙 Faible circulation (Nuit)", "night"),
            ("👆 Mode manuel", "manual")
        ]

        for i, (text, key) in enumerate(scenarios):
            btn = ttk.Button(
                scenario_frame,
                text=text,
                command=lambda k=key: self.change_scenario(k),
                width=20
            )
            btn.grid(row=0, column=i, padx=5)

        # Section 3: Contrôle manuel du feu (par direction)
        manual_frame = ttk.LabelFrame(main_frame, text="Contrôle Manuel du Feu (par Direction)", padding="10")
        manual_frame.grid(row=3, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))

        # Info sur le mode manuel
        info_label = ttk.Label(
            manual_frame,
            text="En mode manuel, cliquez sur une direction pour la mettre au VERT (l'autre sera ROUGE)",
            font=("Arial", 9, "italic")
        )
        info_label.grid(row=0, column=0, columnspan=2, pady=5)

        # Boutons de contrôle par direction
        self.horizontal_button = ttk.Button(
            manual_frame,
            text="↔️ ROUTE HORIZONTALE (Est-Ouest) - VERT",
            command=lambda: self.manual_direction_change("horizontal"),
            width=50,
            state="disabled"
        )
        self.horizontal_button.grid(row=1, column=0, padx=5, pady=5, columnspan=2)

        self.vertical_button = ttk.Button(
            manual_frame,
            text="↕️ ROUTE VERTICALE (Nord-Sud) - VERT",
            command=lambda: self.manual_direction_change("vertical"),
            width=50,
            state="disabled"
        )
        self.vertical_button.grid(row=2, column=0, padx=5, pady=5, columnspan=2)

        # Section 4: Informations
        info_frame = ttk.LabelFrame(main_frame, text="Informations", padding="10")
        info_frame.grid(row=4, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))

        # Labels d'information
        self.scenario_label = ttk.Label(
            info_frame,
            text="Scénario: Circulation normale",
            font=("Arial", 10)
        )
        self.scenario_label.grid(row=0, column=0, sticky=tk.W)

        self.phase_label = ttk.Label(
            info_frame,
            text="Phase actuelle: HORIZONTAL ▶️ VERT | VERTICAL ⏹️ ROUGE",
            font=("Arial", 10, "bold")
        )
        self.phase_label.grid(row=1, column=0, sticky=tk.W, pady=5)

        self.h_state_label = ttk.Label(
            info_frame,
            text="Route Horizontale: 🟢 VERT",
            font=("Arial", 9)
        )
        self.h_state_label.grid(row=2, column=0, sticky=tk.W)

        self.v_state_label = ttk.Label(
            info_frame,
            text="Route Verticale: 🔴 ROUGE",
            font=("Arial", 9)
        )
        self.v_state_label.grid(row=3, column=0, sticky=tk.W)

        self.vehicle_label = ttk.Label(
            info_frame,
            text="Véhicules: 0",
            font=("Arial", 10)
        )
        self.vehicle_label.grid(row=4, column=0, sticky=tk.W)

        # Section 5: Journalisation
        log_frame = ttk.LabelFrame(main_frame, text="Journalisation", padding="10")
        log_frame.grid(row=5, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E))

        # Bouton pour afficher les logs
        log_button = ttk.Button(
            log_frame,
            #text="📊 Afficher les derniers logs",
            command=self.show_logs,
            width=20
        )
       # log_button.grid(row=0, column=0, padx=5)

        # Bouton pour ouvrir la visionneuse complète
        viewer_button = ttk.Button(
            log_frame,
            text="🔍 Visionneuse Base de Données",
            command=self.open_database_viewer,
            width=25
        )
        viewer_button.grid(row=0, column=1, padx=5)

        # Bouton pour effacer les logs (débogage)
        clear_logs_button = ttk.Button(
            log_frame,
            text="🗑️ Effacer la console",
            command=self.clear_console,
            width=15
        )
        clear_logs_button.grid(row=0, column=2, padx=5)

        # Console de sortie
        console_frame = ttk.Frame(main_frame)
        console_frame.grid(row=6, column=0, columnspan=4, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))

        console_label = ttk.Label(console_frame, text="Console:")
        console_label.grid(row=0, column=0, sticky=tk.W)

        # Zone de texte pour la console
        self.console_text = tk.Text(
            console_frame,
            height=8,
            width=80,
            bg="black",
            fg="white",
            font=("Courier", 9)
        )
        self.console_text.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E))

        scrollbar = ttk.Scrollbar(console_frame, orient="vertical", command=self.console_text.yview)
        scrollbar.grid(row=1, column=2, sticky=(tk.N, tk.S))
        self.console_text.config(yscrollcommand=scrollbar.set)

        # Configurer les colonnes pour le redimensionnement
        for i in range(4):
            main_frame.columnconfigure(i, weight=1)

        # Mettre à jour périodiquement les informations
        self.update_info()

    def play_simulation(self):
        """Démarre la simulation"""
        self.simulation_running = True
        self.simulation_paused = False

        # Mettre à jour l'état des boutons
        self.play_button.config(state="disabled")
        self.pause_button.config(state="normal")
        self.stop_button.config(state="normal")

        # Journalisation
        self.logger.log_simulation("Démarrage", "Simulation démarrée")
        self.log_to_console("▶ Simulation démarrée")

        print("▶ Simulation démarrée")

    def pause_simulation(self):
        """Met en pause la simulation"""
        self.simulation_paused = not self.simulation_paused

        if self.simulation_paused:
            self.pause_button.config(text="⏸ REPRENDRE")
            self.logger.log_simulation("Pause", "Simulation mise en pause")
            self.log_to_console("⏸ Simulation mise en pause")
            print("⏸ Simulation mise en pause")
        else:
            self.pause_button.config(text="⏸ PAUSE")
            self.logger.log_simulation("Reprise", "Simulation reprise")
            self.log_to_console("▶ Simulation reprise")
            print("▶ Simulation reprise")

    def stop_simulation(self):
        """Arrête la simulation"""
        self.simulation_running = False
        self.simulation_paused = False

        # Mettre à jour l'état des boutons
        self.play_button.config(state="normal")
        self.pause_button.config(state="disabled", text="⏸ PAUSE")
        self.stop_button.config(state="disabled")

        # Journalisation
        self.logger.log_simulation("Arrêt", "Simulation arrêtée")
        self.log_to_console("⏹ Simulation arrêtée")

        print("⏹ Simulation arrêtée")

    def reset_simulation(self):
        """Réinitialise la simulation"""
        # Réinitialiser les véhicules
        self.vehicle_manager.reset()

        # Réinitialiser le feu (sauf en mode manuel)
        if self.scenario_manager.current_scenario != "manual":
            self.traffic_light.current_phase = "red_horizontal_green_vertical"
            self.traffic_light.state_timer = 0
            self.traffic_light.update_lights()

        # Journalisation
        self.logger.log_simulation("Réinitialisation", "Simulation réinitialisée")
        self.log_to_console("🔄 Simulation réinitialisée")

        print("🔄 Simulation réinitialisée")

    def change_scenario(self, scenario_key):
        """Change le scénario actif"""
        success = self.scenario_manager.set_scenario(scenario_key)

        if success:
            # Mettre à jour le label
            scenario_name = self.scenario_manager.get_scenario_name()
            self.scenario_label.config(text=f"Scénario: {scenario_name}")

            # Activer/désactiver les boutons manuels
            if scenario_key == "manual":
                self.horizontal_button.config(state="normal")
                self.vertical_button.config(state="normal")
                self.log_to_console("👆 Mode manuel activé - Contrôle du feu par direction disponible")
            else:
                self.horizontal_button.config(state="disabled")
                self.vertical_button.config(state="disabled")

            # Réinitialiser les véhicules pour le nouveau scénario
            self.vehicle_manager.reset()

            self.log_to_console(f"🔄 Scénario changé: {scenario_name}")

            print(f"🔄 Scénario changé: {scenario_name}")

    def manual_direction_change(self, direction):
        """Change manuellement la direction du feu"""
        success = self.traffic_light.force_direction(direction)

        if success:
            direction_name = "HORIZONTALE (Est-Ouest)" if direction == "horizontal" else "VERTICALE (Nord-Sud)"
            self.log_to_console(f"👆 Direction changée manuellement: {direction_name} - VERT")

    def update_info(self):
        """Met à jour les informations affichées"""
        # État des routes
        h_state = self.traffic_light.get_horizontal_state()
        v_state = self.traffic_light.get_vertical_state()

        state_icons = {"red": "🔴", "orange": "🟠", "green": "🟢"}
        state_names = {"red": "ROUGE", "orange": "ORANGE", "green": "VERT"}

        h_text = f"Route Horizontale: {state_icons.get(h_state, '❓')} {state_names.get(h_state, 'INCONNU')}"
        v_text = f"Route Verticale: {state_icons.get(v_state, '❓')} {state_names.get(v_state, 'INCONNU')}"

        if self.traffic_light.is_night_mode:
            h_text += " (clignotant)" if self.traffic_light.blink_state else ""
            v_text += " (clignotant)" if self.traffic_light.blink_state else ""

        self.h_state_label.config(text=h_text)
        self.v_state_label.config(text=v_text)

        # Phase actuelle du cycle
        phase_display = self.traffic_light.get_phase_display()
        self.phase_label.config(text=f"Phase actuelle: {phase_display}")

        # Nombre de véhicules
        vehicle_count = self.vehicle_manager.get_vehicle_count()
        self.vehicle_label.config(text=f"Véhicules: {vehicle_count}")

        # Planifier la prochaine mise à jour
        self.root.after(500, self.update_info)  # Mise à jour toutes les 500ms

    def show_logs(self):
        """Affiche les derniers logs dans la console"""
        logs = self.logger.database.get_recent_logs(5)

        self.log_to_console("=" * 80)
        self.log_to_console("📊 DERNIERS LOGS (5 plus récents):")

        for log in logs:
            log_id, timestamp, type_action, action, etat_feu, scenario, *rest = log
            self.log_to_console(f"[{timestamp}] {type_action}: {action}")

        self.log_to_console("=" * 80)
        print("📊 Affichage des derniers logs")

    def open_database_viewer(self):
        """Ouvre la visionneuse de base de données complète"""
        try:
            DatabaseViewer(self.logger.database)
            self.log_to_console("🔍 Visionneuse de base de données ouverte")
        except Exception as e:
            self.log_to_console(f"❌ Erreur: {e}")

    def log_to_console(self, message):
        """Ajoute un message à la console"""
        self.console_text.insert(tk.END, message + "\n")
        self.console_text.see(tk.END)  # Défiler vers le bas

    def clear_console(self):
        """Efface le contenu de la console"""
        self.console_text.delete(1.0, tk.END)
        print("🗑️ Console effacée")

class ScenarioManager:


    # Définition des scénarios
    SCENARIOS = {
        "normal": {
            "name": "Circulation normale",
            "light_durations": {"green": 10, "orange": 3, "red": 8},
            "vehicle_count": 5,
            "spawn_rate": 2.0,
            "base_speed": 2.0,
            "acceleration": 0.5,
            "deceleration": 1.0,
            "night_mode": False
        },
        "peak": {
            "name": "Heure de pointe",
            "light_durations": {"green": 15, "orange": 2, "red": 5},
            "vehicle_count": 12,
            "spawn_rate": 0.8,
            "base_speed": 1.5,
            "acceleration": 0.3,
            "deceleration": 0.8,
            "night_mode": False
        },
        "night": {
            "name": "Faible circulation (Nuit)",
            "light_durations": {"green": 0, "orange": 0, "red": 0},
            "vehicle_count": 2,
            "spawn_rate": 5.0,
            "base_speed": 1.0,
            "acceleration": 0.2,
            "deceleration": 0.5,
            "night_mode": True
        },
        "manual": {
            "name": "Mode manuel",
            "light_durations": {"green": 10, "orange": 3, "red": 8},
            "vehicle_count": 3,
            "spawn_rate": 3.0,
            "base_speed": 1.8,
            "acceleration": 0.4,
            "deceleration": 0.9,
            "night_mode": False
        }
    }

    def __init__(self, traffic_light, logger):
        """Initialise le gestionnaire de scénarios"""
        self.traffic_light = traffic_light
        self.logger = logger
        self.current_scenario = "normal"
        self.current_params = self.SCENARIOS["normal"].copy()

        print("🔄 Gestionnaire de scénarios initialisé")

    def set_scenario(self, scenario_key):
        """Change le scénario actif"""
        if scenario_key not in self.SCENARIOS:
            print(f"❌ Scénario '{scenario_key}' non trouvé")
            return False

        old_scenario = self.current_scenario
        self.current_scenario = scenario_key
        self.current_params = self.SCENARIOS[scenario_key].copy()

        # Appliquer les paramètres au feu tricolore
        if scenario_key == "manual":
            self.traffic_light.set_manual_mode(True)
        else:
            self.traffic_light.set_manual_mode(False)

        if scenario_key == "night":
            self.traffic_light.set_night_mode(True)
        else:
            self.traffic_light.set_night_mode(False)
            self.traffic_light.set_durations(
                self.current_params["light_durations"]["green"],
                self.current_params["light_durations"]["orange"],
                self.current_params["light_durations"]["red"]
            )

        # Journalisation
        self.logger.log_scenario(
            f"Changement de scénario: {old_scenario} → {scenario_key}",
            self.current_params["name"]
        )

        print(f"🔄 Scénario changé: {self.current_params['name']}")
        return True

    def get_scenario_params(self):
        """Retourne les paramètres du scénario actuel"""
        return self.current_params

    def get_scenario_name(self):
        """Retourne le nom du scénario actuel"""
        return self.current_params["name"]

    def get_available_scenarios(self):
        """Retourne la liste des scénarios disponibles"""
        return list(self.SCENARIOS.keys())

    def get_scenario_info(self, scenario_key):
        """Retourne les informations d'un scénario spécifique"""
        if scenario_key in self.SCENARIOS:
            return self.SCENARIOS[scenario_key]
        return None

from datetime import datetime

class Logger:
    """Classe de journalisation des événements"""

    def __init__(self, database):
        """Initialise le logger avec la base de données"""
        self.database = database

    def log_simulation(self, action, details=""):
        """Journalise les événements de simulation"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        event_data = (
            timestamp, "SIMULATION", action,
            "", "", None, None, None, None
        )
        self.database.log_event(event_data)
        print(f"📝 [{timestamp}] SIMULATION: {action} - {details}")

    def log_traffic_light(self, action, state, scenario=""):
        """Journalise les changements d'état du feu"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        event_data = (
            timestamp, "FEU", action,
            state, scenario, None, None, None, None
        )
        self.database.log_event(event_data)
        print(f"🚦 [{timestamp}] FEU: {action} - État: {state}")

    def log_vehicle(self, action, vehicle_id, x, y, speed, light_state=""):
        """Journalise les événements liés aux voitures"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        event_data = (
            timestamp, "VOITURE", action,
            light_state, "", vehicle_id, x, y, speed
        )
        self.database.log_event(event_data)
        print(f"🚗 [{timestamp}] VOITURE {vehicle_id}: {action} - Vitesse: {speed:.1f}")

    def log_scenario(self, action, scenario_name):
        """Journalise les changements de scénario"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        event_data = (
            timestamp, "SCENARIO", action,
            "", scenario_name, None, None, None, None
        )
        self.database.log_event(event_data)
        print(f"🔄 [{timestamp}] SCENARIO: {action} - {scenario_name}")

    def log_manual(self, action, details=""):
        """Journalise les actions manuelles"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        event_data = (
            timestamp, "MANUEL", action,
            "", "", None, None, None, None
        )
        self.database.log_event(event_data)
        print(f"👆 [{timestamp}] MANUEL: {action} - {details}")
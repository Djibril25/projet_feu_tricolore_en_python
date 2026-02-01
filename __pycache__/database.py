"""
Gestion de la base de données SQLite pour la journalisation des événements
"""
import sqlite3
from datetime import datetime

class Database:
    """Classe gérant la connexion et les opérations sur la base de données"""

    def __init__(self, db_name="traffic_simulation.db"):
        """Initialise la connexion à la base de données"""
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_tables()
        print(f"📊 Base de données '{db_name}' initialisée")

    def create_tables(self):
        """Crée les tables nécessaires si elles n'existent pas"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS event_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                type_action TEXT NOT NULL,
                action TEXT NOT NULL,
                etat_feu TEXT,
                scenario TEXT,
                id_voiture INTEGER,
                position_x REAL,
                position_y REAL,
                vitesse REAL
            )
        """)
        self.connection.commit()

    def log_event(self, event_data):
        """Enregistre un événement dans la base de données"""
        try:
            self.cursor.execute("""
                INSERT INTO event_logs 
                (timestamp, type_action, action, etat_feu, scenario, id_voiture, position_x, position_y, vitesse)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, event_data)
            self.connection.commit()
            return True
        except Exception as e:
            print(f"❌ Erreur lors de l'enregistrement: {e}")
            return False

    def get_recent_logs(self, limit=10):
        """Récupère les logs récents"""
        self.cursor.execute("""
            SELECT * FROM event_logs 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        return self.cursor.fetchall()

    def close(self):
        """Ferme la connexion à la base de données"""
        self.connection.close()
        print("📊 Connexion à la base de données fermée")
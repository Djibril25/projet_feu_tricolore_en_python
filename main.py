
import tkinter as tk
import time
import sys

# Imports locaux
try:
    from turtle_scene import TurtleScene
    from gui import ControlPanel
    from traffic_light import TrafficLight
    from scenarios import ScenarioManager
    from vehicles import VehicleManager
    from database import Database
    from logger import Logger

    print("✅ Tous les modules importés avec succès")
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    print("\n📁 Fichiers requis dans le même dossier:")
    print("   • main.py")
    print("   • traffic_light.py")
    print("   • vehicles.py")
    print("   • scenarios.py")
    print("   • turtle_scene.py")
    print("   • gui.py")
    print("   • database.py")
    print("   • logger.py")
    input("\n⏎ Appuyez sur Entrée pour quitter...")
    sys.exit(1)


class TrafficSimulation:
    """Classe principale gérant la simulation complète"""

    def __init__(self):
        """Initialise tous les composants de la simulation"""
        self.print_header()

        print("\n🔧 Initialisation des composants...")

        # 1. Base de données et logger
        print("  📊 Création de la base de données...")
        self.database = Database()

        print("  📝 Initialisation du logger...")
        self.logger = Logger(self.database)

        # 2. Interface Tkinter
        print("  🎨 Création de la fenêtre de contrôle...")
        self.root = tk.Tk()
        self.root.title("Simulation Feu Tricolore - Ville de Thiès")

        # Positionner la fenêtre Tkinter à gauche
        self.root.geometry("900x850+10+50")

        # 3. Scène Turtle (après Tkinter pour une meilleure gestion)
        print("  🎨 Création de la scène Turtle (carrefour)...")
        self.scene = TurtleScene()

        # 4. Feu tricolore
        print("  🚦 Initialisation des feux tricolores...")
        self.traffic_light = TrafficLight(self.scene, self.logger)

        # 5. Gestionnaire de scénarios
        print("  📋 Configuration des scénarios...")
        self.scenario_manager = ScenarioManager(self.traffic_light, self.logger)

        # 6. Gestionnaire de véhicules
        print("  🚗 Préparation du gestionnaire de véhicules...")
        self.vehicle_manager = VehicleManager(
            self.scene,
            self.traffic_light,
            self.scenario_manager,
            self.logger
        )

        # 7. Interface de contrôle
        print("  🎛️  Création du panneau de contrôle...")
        self.control_panel = ControlPanel(
            self.root,
            self.traffic_light,
            self.scenario_manager,
            self.vehicle_manager,
            self.logger
        )

        # État de la simulation
        self.last_update_time = time.time()
        self.is_running = True

        # Configuration initiale
        self.scenario_manager.set_scenario("normal")
        self.logger.log_simulation("Initialisation", "Application démarrée")

        self.print_instructions()

    def print_header(self):
        """Affiche l'en-tête du programme"""
        print("\n" + "=" * 70)
        print("🚦 SIMULATION FEU TRICOLORE - VILLE DE THIÈS".center(70))
        print("=" * 70)
        print("📚 Projet POO 2 - Licence 3 INFO/GL - 2025/2026".center(70))
        print("🎓 Université Iba Der Thiam de Thiès".center(70))
        print("=" * 70)

    def print_instructions(self):
        """Affiche les instructions d'utilisation"""
        print("\n" + "=" * 70)
        print("✅ SIMULATION INITIALISÉE AVEC SUCCÈS!".center(70))
        print("=" * 70)

        print("\n📖 GUIDE D'UTILISATION:")
        print("\n🎯 CONTRÔLES DE BASE:")
        print("   ▶️  PLAY         → Démarre la simulation")
        print("   ⏸️  PAUSE        → Met en pause / Reprend")
        print("   ⏹️  STOP         → Arrête la simulation")
        print("   🔄 RÉINITIALISER → Remet à zéro")

        print("\n🎭 SCÉNARIOS DISPONIBLES:")
        print("   🚗 Circulation normale  → Trafic standard")
        print("   🚦 Heure de pointe     → Beaucoup de voitures")
        print("   🌙 Mode nuit           → Feu orange clignotant")
        print("   👆 Mode manuel         → Contrôlez le feu manuellement")

        print("\n🚦 CYCLE DES FEUX (mode automatique):")
        print("   🔴 ROUGE  → Les voitures s'arrêtent")
        print("   🟢 VERT   → Les voitures passent")
        print("   🟠 ORANGE → Les voitures ralentissent")

        print("\n💡 FONCTIONNALITÉS:")
        print("   • Animation continue des voitures")
        print("   • 4 feux tricolores positionnés au carrefour")
        print("   • Détection de collision entre véhicules")
        print("   • Journalisation de tous les événements")
        print("   • Base de données SQLite persistante")

        print("\n" + "=" * 70)
        print("🎬 Cliquez sur ▶️ PLAY pour commencer!".center(70))
        print("=" * 70 + "\n")

    def update(self):
        """Boucle principale de mise à jour"""
        if not self.is_running:
            return

        try:
            # Vérifier l'état de la simulation
            if (self.control_panel.simulation_running and
                    not self.control_panel.simulation_paused):

                current_time = time.time()
                delta_time = current_time - self.last_update_time
                delta_time = min(delta_time, 0.1)  # Limiter pour éviter les sauts

                # Mettre à jour les composants
                self.traffic_light.update(delta_time)
                self.vehicle_manager.update(delta_time)
                self.scene.update()

                self.last_update_time = current_time
            else:
                # Même en pause, mettre à jour le timer
                self.last_update_time = time.time()

            # Planifier la prochaine mise à jour (50ms = ~20 FPS)
            self.root.after(50, self.update)

        except Exception as e:
            print(f"❌ Erreur dans la boucle de mise à jour: {e}")
            import traceback
            traceback.print_exc()

    def run(self):
        """Lance la simulation"""
        print("▶️  Lancement de la boucle principale...\n")

        try:
            # Démarrer la boucle de mise à jour
            self.update()

            # Démarrer la boucle Tkinter
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.root.mainloop()

        except KeyboardInterrupt:
            print("\n⚠️  Interruption par l'utilisateur")
            self.cleanup()
        except Exception as e:
            print(f"\n❌ Erreur: {e}")
            import traceback
            traceback.print_exc()
            self.cleanup()

    def on_closing(self):
        """Gère la fermeture de la fenêtre"""
        print("\n🛑 Fermeture de l'application...")
        self.cleanup()
        self.root.destroy()

    def cleanup(self):
        """Nettoie les ressources"""
        self.is_running = False

        try:
            # Fermer la base de données
            self.database.close()

            # Nettoyer les véhicules
            self.vehicle_manager.remove_all_vehicles()

            # Nettoyer les feux
            self.traffic_light.cleanup()

            print("✅ Nettoyage terminé")

        except Exception as e:
            print(f"⚠️  Erreur lors du nettoyage: {e}")

        print("\n👋 Au revoir! Merci d'avoir utilisé notre simulation.")
        print("=" * 70 + "\n")


def main():
    """Fonction principale"""
    try:
        simulation = TrafficSimulation()
        simulation.run()
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        import traceback
        traceback.print_exc()
        input("\n⏎ Appuyez sur Entrée pour quitter...")
        sys.exit(1)


if __name__ == "__main__":
    main()
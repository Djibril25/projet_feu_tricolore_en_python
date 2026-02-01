
import turtle

class TrafficLight:


    # Durées par défaut (en secondes)
    DEFAULT_DURATIONS = {
        "green": 10,
        "orange": 3,
        "red": 8
    }

    # Couleurs des états
    COLORS = {
        "red": "#FF0000",
        "orange": "#FFA500",
        "green": "#00FF00",
        "off": "#1a1a1a"
    }

    def __init__(self, scene, logger):
        """Initialise le système de feus tricolores"""
        self.scene = scene
        self.logger = logger

        # États principaux de la simulation
        self.current_phase = "red_horizontal_green_vertical"  # Phase actuelle
        self.state_timer = 0
        self.durations = self.DEFAULT_DURATIONS.copy()

        self.is_manual_mode = False
        self.is_night_mode = False
        self.blink_timer = 0
        self.blink_state = True

        # Positions des 4 feux tricolores (2 paires opposées)
        # Paire 1 : Route horizontale (Est-Ouest)
        # Paire 2 : Route verticale (Nord-Sud)
        self.traffic_lights = {
            "horizontal": {
                "east": {"name": "Est (→)", "x": 150, "y": 120, "lights": {}, "direction": "horizontal"},
                "west": {"name": "Ouest (←)", "x": -150, "y": -120, "lights": {}, "direction": "horizontal"}
            },
            "vertical": {
                "north": {"name": "Nord (↑)", "x": -120, "y": 150, "lights": {}, "direction": "vertical"},
                "south": {"name": "Sud (↓)", "x": 120, "y": -150, "lights": {}, "direction": "vertical"}
            }
        }

        # Dessiner les feux
        self.draw_all_traffic_lights()

        print("🚦 Système de feux tricolores initialisé (4 positions - 2 paires opposées)")
        print("   → Paire 1: Route Horizontale (Est-Ouest)")
        print("   → Paire 2: Route Verticale (Nord-Sud)")

    def draw_all_traffic_lights(self):
        """Dessine tous les feux tricolores"""
        # Feux horizontaux
        for position in self.traffic_lights["horizontal"].values():
            self.draw_traffic_light_structure(position)

        # Feux verticaux
        for position in self.traffic_lights["vertical"].values():
            self.draw_traffic_light_structure(position)

        self.update_lights()

    def draw_traffic_light_structure(self, tl_position):
        """Dessine la structure d'un feu tricolore (poteau + boîtier)"""
        x, y = tl_position["x"], tl_position["y"]
        direction = tl_position["direction"]

        # Créer un turtle pour dessiner la structure
        structure = turtle.Turtle()
        structure.hideturtle()
        structure.speed(0)
        structure.penup()

        # Dessiner le poteau
        structure.goto(x, y - 80)
        structure.setheading(0)
        structure.pensize(6)
        structure.color("#404040")
        structure.pendown()
        structure.goto(x, y)
        structure.penup()

        # Dessiner le boîtier du feu
        if direction == "horizontal":
            # Boîtier horizontal (pour routes Est-Ouest)
            structure.goto(x - 45, y - 18)
            structure.pendown()
            structure.fillcolor("#2a2a2a")
            structure.begin_fill()
            for _ in range(2):
                structure.forward(90)  # Largeur (3 cercles alignés)
                structure.left(90)
                structure.forward(36)  # Hauteur
                structure.left(90)
            structure.end_fill()
            structure.penup()

            # Positions des trois lumières (alignées horizontalement)
            tl_position["lights"] = {
                "red": {"x": x - 30, "y": y, "turtle": None},
                "orange": {"x": x, "y": y, "turtle": None},
                "green": {"x": x + 30, "y": y, "turtle": None}
            }
        else:
            # Boîtier vertical (pour routes Nord-Sud)
            structure.goto(x - 18, y - 45)
            structure.pendown()
            structure.fillcolor("#2a2a2a")
            structure.begin_fill()
            for _ in range(2):
                structure.forward(36)   # Largeur
                structure.left(90)
                structure.forward(90)   # Hauteur (3 cercles alignés)
                structure.left(90)
            structure.end_fill()
            structure.penup()

            # Positions des trois lumières (alignées verticalement)
            tl_position["lights"] = {
                "red": {"x": x, "y": y + 30, "turtle": None},
                "orange": {"x": x, "y": y, "turtle": None},
                "green": {"x": x, "y": y - 30, "turtle": None}
            }

    def create_light(self, x, y, color):
        """Crée un cercle lumineux"""
        light = turtle.Turtle()
        light.hideturtle()
        light.speed(0)
        light.penup()
        light.goto(x, y - 12)
        light.pendown()
        light.fillcolor(color)
        light.begin_fill()
        light.circle(12)
        light.end_fill()
        light.penup()
        return light

    def get_state_for_direction(self, direction):
        """Retourne l'état du feu pour une direction donnée"""
        if self.is_night_mode:
            return "orange"  # Mode nuit : orange clignotant partout

        # Déterminer l'état selon la phase actuelle
        if direction == "horizontal":
            if "green_horizontal" in self.current_phase:
                return "green"
            elif "orange_horizontal" in self.current_phase:
                return "orange"
            else:
                return "red"
        else:  # vertical
            if "green_vertical" in self.current_phase:
                return "green"
            elif "orange_vertical" in self.current_phase:
                return "orange"
            else:
                return "red"

    def update_lights(self):
        """Met à jour l'affichage de tous les feux"""
        # Feux horizontaux
        for position in self.traffic_lights["horizontal"].values():
            state = self.get_state_for_direction("horizontal")
            self.update_single_traffic_light(position, state)

        # Feux verticaux
        for position in self.traffic_lights["vertical"].values():
            state = self.get_state_for_direction("vertical")
            self.update_single_traffic_light(position, state)

    def update_single_traffic_light(self, tl_position, state):
        """Met à jour un feu tricolore spécifique"""
        # Effacer les anciennes lumières
        for color_name, light_info in tl_position["lights"].items():
            if light_info["turtle"]:
                try:
                    light_info["turtle"].clear()
                except:
                    pass

        # Mode nuit : orange clignotant
        if self.is_night_mode:
            if self.blink_state:
                orange_info = tl_position["lights"]["orange"]
                orange_info["turtle"] = self.create_light(
                    orange_info["x"],
                    orange_info["y"],
                    self.COLORS["orange"]
                )
            else:
                # Lumières éteintes pendant le clignotement
                for color_name, light_info in tl_position["lights"].items():
                    light_info["turtle"] = self.create_light(
                        light_info["x"],
                        light_info["y"],
                        self.COLORS["off"]
                    )
            return

        # Allumer les lumières selon l'état
        for color_name, light_info in tl_position["lights"].items():
            if color_name == state:
                # Lumière active
                light_info["turtle"] = self.create_light(
                    light_info["x"],
                    light_info["y"],
                    self.COLORS[color_name]
                )
            else:
                # Lumière éteinte
                light_info["turtle"] = self.create_light(
                    light_info["x"],
                    light_info["y"],
                    self.COLORS["off"]
                )

    def get_phase_display(self):
        """Retourne une description lisible de la phase actuelle"""
        if self.current_phase == "green_horizontal_red_vertical":
            return "HORIZONTAL ▶️ VERT | VERTICAL ⏹️ ROUGE"
        elif self.current_phase == "orange_horizontal_red_vertical":
            return "HORIZONTAL 🟠 ORANGE | VERTICAL ⏹️ ROUGE"
        elif self.current_phase == "red_horizontal_green_vertical":
            return "HORIZONTAL ⏹️ ROUGE | VERTICAL ▶️ VERT"
        elif self.current_phase == "red_horizontal_orange_vertical":
            return "HORIZONTAL ⏹️ ROUGE | VERTICAL 🟠 ORANGE"
        return self.current_phase

    def set_durations(self, green_dur, orange_dur, red_dur):
        """Définit les durées des feux"""
        self.durations["green"] = green_dur
        self.durations["orange"] = orange_dur
        self.durations["red"] = red_dur
        print(f"⏱️  Durées: Vert={green_dur}s, Orange={orange_dur}s, Rouge={red_dur}s")

    def set_night_mode(self, enabled):
        """Active/désactive le mode nuit"""
        self.is_night_mode = enabled
        self.blink_timer = 0
        self.blink_state = True

        if enabled:
            print("🌙 Mode nuit activé (feu orange clignotant partout)")
        else:
            self.current_phase = "red_horizontal_green_vertical"
            self.state_timer = 0
            print("☀️  Mode jour activé")

        self.update_lights()

    def set_manual_mode(self, enabled):
        """Active/désactive le mode manuel"""
        self.is_manual_mode = enabled
        mode = "manuel" if enabled else "automatique"
        print(f"👆 Mode {mode} activé")

        if not enabled:
            self.state_timer = 0
            self.current_phase = "red_horizontal_green_vertical"

    def update(self, delta_time):
        """Met à jour l'état du feu selon le temps écoulé"""
        # Mode nuit : gestion du clignotement
        if self.is_night_mode:
            self.blink_timer += delta_time
            if self.blink_timer >= 0.5:  # Clignotement toutes les 0.5s
                self.blink_state = not self.blink_state
                self.blink_timer = 0
                self.update_lights()
            return

        # Mode manuel : pas de changement automatique
        if self.is_manual_mode:
            return

        # Mode automatique : cycle des feux avec alternance 2 à 2
        self.state_timer += delta_time

        # Machine à états : 4 phases
        # 1. HORIZONTAL VERT → VERTICAL ROUGE
        # 2. HORIZONTAL ORANGE → VERTICAL ROUGE
        # 3. HORIZONTAL ROUGE → VERTICAL VERT (changement instantané quand l'orange finit)
        # 4. HORIZONTAL ROUGE → VERTICAL ORANGE
        # Puis retour à 1

        if self.current_phase == "green_horizontal_red_vertical":
            if self.state_timer >= self.durations["green"]:
                # Fin du vert horizontal : passer à orange
                self.current_phase = "orange_horizontal_red_vertical"
                self.state_timer = 0
                self.logger.log_traffic_light(
                    "Horizontal: VERT → ORANGE | Vertical: ROUGE",
                    "ORANGE_H"
                )
                self.update_lights()

        elif self.current_phase == "orange_horizontal_red_vertical":
            if self.state_timer >= self.durations["orange"]:
                # Fin de l'orange horizontal : changer vers vertical VERT
                self.current_phase = "red_horizontal_green_vertical"
                self.state_timer = 0
                self.logger.log_traffic_light(
                    "Horizontal: ORANGE → ROUGE | Vertical: ROUGE → VERT",
                    "GREEN_V"
                )
                print("🔄 CHANGEMENT: HORIZONTAL ROUGE ← | VERTICAL VERT →")
                self.update_lights()

        elif self.current_phase == "red_horizontal_green_vertical":
            if self.state_timer >= self.durations["green"]:
                # Fin du vert vertical : passer à orange
                self.current_phase = "red_horizontal_orange_vertical"
                self.state_timer = 0
                self.logger.log_traffic_light(
                    "Horizontal: ROUGE | Vertical: VERT → ORANGE",
                    "ORANGE_V"
                )
                self.update_lights()

        elif self.current_phase == "red_horizontal_orange_vertical":
            if self.state_timer >= self.durations["orange"]:
                # Fin de l'orange vertical : changer vers horizontal VERT
                self.current_phase = "green_horizontal_red_vertical"
                self.state_timer = 0
                self.logger.log_traffic_light(
                    "Horizontal: ROUGE → VERT | Vertical: ORANGE → ROUGE",
                    "GREEN_H"
                )
                print("🔄 CHANGEMENT: HORIZONTAL VERT → | VERTICAL ROUGE ←")
                self.update_lights()

    def get_state(self):
        """Retourne l'état actuel du feu pour la direction prioritaire"""
        return self.get_state_for_direction("horizontal")

    def get_horizontal_state(self):
        """Retourne l'état du feu pour la direction horizontale"""
        return self.get_state_for_direction("horizontal")

    def get_vertical_state(self):
        """Retourne l'état du feu pour la direction verticale"""
        return self.get_state_for_direction("vertical")

    def force_direction(self, direction):
        """Force une direction (pour le mode manuel)"""
        if not self.is_manual_mode:
            return False

        if direction == "horizontal":
            self.current_phase = "green_horizontal_red_vertical"
            self.logger.log_manual(f"Direction forcée: HORIZONTAL VERT")
            print(f"👆 HORIZONTAL: VERT ▶️ | VERTICAL: ROUGE ⏹️")
        elif direction == "vertical":
            self.current_phase = "red_horizontal_green_vertical"
            self.logger.log_manual(f"Direction forcée: VERTICAL VERT")
            print(f"👆 VERTICAL: VERT ▶️ | HORIZONTAL: ROUGE ⏹️")
        else:
            return False

        self.state_timer = 0
        self.update_lights()
        return True

    def cleanup(self):
        """Nettoie les ressources graphiques"""
        for direction_key, directions in self.traffic_lights.items():
            for position in directions.values():
                for color_name, light_info in position["lights"].items():
                    if light_info["turtle"]:
                        try:
                            light_info["turtle"].clear()
                            light_info["turtle"].hideturtle()
                        except:
                            pass
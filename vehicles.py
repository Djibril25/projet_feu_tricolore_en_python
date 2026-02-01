
import turtle
import random

class Vehicle:


    # Types de véhicules avec leurs couleurs
    VEHICLE_COLORS = [
        "#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A",
        "#98D8C8", "#F7DC6F", "#BB8FCE", "#85C1E2",
        "#F8B739", "#52B788"
    ]

    def __init__(self, vehicle_id, lane, scenario_params, logger):
        """Initialise un véhicule"""
        self.id = vehicle_id
        self.lane = lane  # 0: Est→Ouest, 1: Ouest→Est, 2: Sud→Nord, 3: Nord→Sud
        self.logger = logger
        self.scenario_params = scenario_params

        # Propriétés physiques
        self.color = random.choice(self.VEHICLE_COLORS)
        self.length = 35  # Longueur du véhicule (dans le sens du mouvement)
        self.width = 18   # Largeur du véhicule (perpendiculaire au mouvement)

        # Position et mouvement
        self.x, self.y = self.get_start_position()
        self.base_speed = scenario_params["base_speed"]
        self.target_speed = self.base_speed * random.uniform(0.85, 1.15)
        self.current_speed = self.target_speed
        self.acceleration = scenario_params["acceleration"]
        self.deceleration = scenario_params["deceleration"]

        # Distances de sécurité
        self.safe_distance = 30
        self.stop_distance = 120  # Distance pour s'arrêter au feu

        # État
        self.is_stopped = False
        self.has_logged_stop = False

        # Création de l'objet Turtle
        self.turtle = turtle.Turtle()
        self.turtle.hideturtle()
        self.turtle.speed(0)
        self.turtle.penup()

        # Dessiner le véhicule
        self.draw()

        print(f"🚗 Véhicule {self.id} créé - Lane {self.lane} - Couleur {self.color}")

    def get_start_position(self):
        """Retourne la position de départ selon la voie"""
        offset = random.randint(50, 150)  # Variation aléatoire

        if self.lane == 0:  # Est → Ouest (droite vers gauche)
            return (450, -25)
        elif self.lane == 1:  # Ouest → Est (gauche vers droite)
            return (-450, 25)
        elif self.lane == 2:  # Sud → Nord (bas vers haut)
            return (-25, -450)
        elif self.lane == 3:  # Nord → Sud (haut vers bas)
            return (25, 450)
        return (450, -25)

    def draw(self):
        """Dessine le véhicule avec un style amélioré - orienté correctement"""
        self.turtle.clear()
        self.turtle.goto(self.x, self.y)

        # Orienter selon la direction
        if self.lane == 0:  # Est → Ouest
            angle = 180
        elif self.lane == 1:  # Ouest → Est
            angle = 0
        elif self.lane == 2:  # Sud → Nord
            angle = 90
        else:  # Nord → Sud
            angle = 270

        self.turtle.setheading(angle)

        # Dessiner le corps de la voiture (rectangle allongé)
        self.turtle.pendown()
        self.turtle.fillcolor(self.color)
        self.turtle.begin_fill()

        # Rectangle: longueur (direction) x largeur (perpendiculaire)
        for _ in range(2):
            self.turtle.forward(self.length)
            self.turtle.left(90)
            self.turtle.forward(self.width)
            self.turtle.left(90)

        self.turtle.end_fill()
        self.turtle.penup()

    def get_distance_to_stop_line(self):
        """Calcule la distance à la ligne d'arrêt de l'intersection"""
        if self.lane == 0:  # Est → Ouest
            return max(0, self.x - 110)
        elif self.lane == 1:  # Ouest → Est
            return max(0, -110 - self.x)
        elif self.lane == 2:  # Sud → Nord
            return max(0, -110 - self.y)
        elif self.lane == 3:  # Nord → Sud
            return max(0, self.y - 110)
        return 1000

    def is_before_intersection(self):
        """Vérifie si le véhicule est avant l'intersection"""
        distance = self.get_distance_to_stop_line()
        return distance > 0 and distance < self.stop_distance

    def is_in_intersection(self):
        """Vérifie si le véhicule est dans l'intersection"""
        return abs(self.x) < 110 and abs(self.y) < 110

    def get_light_state_for_lane(self, traffic_light):
        """Retourne l'état du feu applicable à cette voie"""
        if self.lane in [0, 1]:  # Voies horizontales (Est-Ouest)
            return traffic_light.get_horizontal_state()
        else:  # Voies verticales (Nord-Sud)
            return traffic_light.get_vertical_state()

    def check_vehicle_in_front(self, all_vehicles):
        """Vérifie s'il y a une voiture devant"""
        min_distance = float('inf')
        vehicle_in_front = None

        for other in all_vehicles:
            if other.id == self.id or other.lane != self.lane:
                continue

            distance = 0
            is_in_front = False

            if self.lane == 0:  # Est → Ouest
                if other.x < self.x:
                    distance = self.x - other.x
                    is_in_front = True
            elif self.lane == 1:  # Ouest → Est
                if other.x > self.x:
                    distance = other.x - self.x
                    is_in_front = True
            elif self.lane == 2:  # Sud → Nord
                if other.y > self.y:
                    distance = other.y - self.y
                    is_in_front = True
            elif self.lane == 3:  # Nord → Sud
                if other.y < self.y:
                    distance = self.y - other.y
                    is_in_front = True

            if is_in_front and distance < min_distance:
                min_distance = distance
                vehicle_in_front = other

        return min_distance, vehicle_in_front

    def update(self, delta_time, traffic_light, all_vehicles):
        """Met à jour la position et l'état du véhicule"""
        # Obtenir l'état du feu approprié pour cette voie
        traffic_light_state = self.get_light_state_for_lane(traffic_light)

        distance_to_stop = self.get_distance_to_stop_line()
        distance_to_vehicle, vehicle_in_front = self.check_vehicle_in_front(all_vehicles)

        # Vitesse cible initiale
        target_speed = self.base_speed

        # 1. Gestion du feu tricolore
        if self.is_before_intersection():
            if traffic_light_state == "red":
                # Feu rouge : s'arrêter progressivement
                if distance_to_stop < 20:
                    target_speed = 0
                    if not self.is_stopped:
                        self.logger.log_vehicle(
                            "Arrêt au feu rouge",
                            self.id, self.x, self.y, 0, "ROUGE"
                        )
                        self.is_stopped = True
                else:
                    # Ralentir progressivement
                    target_speed = self.base_speed * (distance_to_stop / 80)

            elif traffic_light_state == "orange":
                # Feu orange : ralentir
                if distance_to_stop < 30:
                    target_speed = self.base_speed * 0.3
                else:
                    target_speed = self.base_speed * 0.6

            elif traffic_light_state == "green":
                # Feu vert : vitesse normale
                target_speed = self.base_speed
                if self.is_stopped:
                    self.logger.log_vehicle(
                        "Démarrage au feu vert",
                        self.id, self.x, self.y, target_speed, "VERT"
                    )
                    self.is_stopped = False

        # 2. Gestion de la voiture devant
        if vehicle_in_front and distance_to_vehicle < self.safe_distance * 2:
            if distance_to_vehicle < self.safe_distance:
                # Trop proche : adapter à la vitesse de devant
                safety_factor = max(0.3, distance_to_vehicle / self.safe_distance)
                target_speed_vehicle = vehicle_in_front.current_speed * safety_factor * 0.9
                target_speed = min(target_speed, target_speed_vehicle)
            else:
                # Distance modérée
                safety_factor = distance_to_vehicle / (self.safe_distance * 2)
                target_speed_vehicle = vehicle_in_front.current_speed * (0.5 + safety_factor * 0.5)
                target_speed = min(target_speed, target_speed_vehicle)

        # Ajuster la vitesse progressivement
        if self.current_speed < target_speed:
            self.current_speed = min(
                self.current_speed + self.acceleration * delta_time * 60,
                target_speed
            )
        elif self.current_speed > target_speed:
            self.current_speed = max(
                self.current_speed - self.deceleration * delta_time * 60,
                max(0, target_speed)
            )

        # Mettre à jour la position
        speed_pixels = self.current_speed * 45

        if self.lane == 0:  # Est → Ouest
            self.x -= speed_pixels * delta_time
        elif self.lane == 1:  # Ouest → Est
            self.x += speed_pixels * delta_time
        elif self.lane == 2:  # Sud → Nord
            self.y += speed_pixels * delta_time
        elif self.lane == 3:  # Nord → Sud
            self.y -= speed_pixels * delta_time

        # Redessiner
        self.draw()

    def is_out_of_bounds(self):
        """Vérifie si le véhicule est sorti de l'écran"""
        return abs(self.x) > 500 or abs(self.y) > 500

    def remove(self):
        """Supprime le véhicule"""
        try:
            self.turtle.clear()
            self.turtle.hideturtle()
        except:
            pass


class VehicleManager:
    """Classe gérant l'ensemble des véhicules"""

    def __init__(self, scene, traffic_light, scenario_manager, logger):
        """Initialise le gestionnaire de véhicules"""
        self.scene = scene
        self.traffic_light = traffic_light
        self.scenario_manager = scenario_manager
        self.logger = logger

        self.vehicles = []
        self.next_vehicle_id = 1
        self.spawn_timer = 0

        # Créer des véhicules initiaux
        self.reset()

        print("🚗 Gestionnaire de véhicules initialisé")

    def create_vehicle(self):
        """Crée un nouveau véhicule"""
        scenario_params = self.scenario_manager.get_scenario_params()

        # Choisir une voie aléatoire
        lane = random.randint(0, 3)

        # Vérifier qu'il n'y a pas déjà trop de voitures dans cette voie
        vehicles_in_lane = [v for v in self.vehicles if v.lane == lane]
        if len(vehicles_in_lane) >= 3:
            # Trop de voitures, choisir une autre voie
            available_lanes = [l for l in range(4) if len([v for v in self.vehicles if v.lane == l]) < 3]
            if available_lanes:
                lane = random.choice(available_lanes)

        vehicle = Vehicle(
            self.next_vehicle_id,
            lane,
            scenario_params,
            self.logger
        )

        self.vehicles.append(vehicle)
        self.next_vehicle_id += 1

        self.logger.log_vehicle(
            "Création",
            vehicle.id, vehicle.x, vehicle.y,
            vehicle.current_speed, ""
        )

        return vehicle

    def update(self, delta_time):
        """Met à jour tous les véhicules"""
        scenario_params = self.scenario_manager.get_scenario_params()
        vehicle_count = scenario_params["vehicle_count"]
        spawn_rate = scenario_params["spawn_rate"]

        # Créer de nouveaux véhicules
        self.spawn_timer += delta_time

        if len(self.vehicles) < vehicle_count and self.spawn_timer >= spawn_rate:
            self.create_vehicle()
            self.spawn_timer = 0

        # Mettre à jour chaque véhicule
        vehicles_to_remove = []
        for vehicle in self.vehicles:
            vehicle.update(delta_time, self.traffic_light, self.vehicles)

            if vehicle.is_out_of_bounds():
                vehicles_to_remove.append(vehicle)

        # Supprimer les véhicules sortis
        for vehicle in vehicles_to_remove:
            self.logger.log_vehicle(
                "Sortie de l'écran",
                vehicle.id, vehicle.x, vehicle.y,
                vehicle.current_speed, ""
            )
            vehicle.remove()
            self.vehicles.remove(vehicle)

    def remove_all_vehicles(self):
        """Supprime tous les véhicules"""
        for vehicle in self.vehicles:
            vehicle.remove()
        self.vehicles.clear()
        print("🗑️  Tous les véhicules supprimés")

    def reset(self):
        """Réinitialise tous les véhicules"""
        self.remove_all_vehicles()
        self.next_vehicle_id = 1
        self.spawn_timer = 0

        # Créer quelques véhicules initiaux
        scenario_params = self.scenario_manager.get_scenario_params()
        initial_count = min(3, scenario_params["vehicle_count"])

        for _ in range(initial_count):
            self.create_vehicle()

        print(f"🔄 {initial_count} véhicules initiaux créés")

    def get_vehicle_count(self):
        """Retourne le nombre de véhicules actifs"""
        return len(self.vehicles)
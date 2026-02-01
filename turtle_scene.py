
import turtle

class TurtleScene:


    def __init__(self):
        """Initialise la scène Turtle"""
        # Configuration de la fenêtre
        self.screen = turtle.Screen()
        self.screen.title("Simulation Feu Tricolore - Ville de Thiès")
        self.screen.setup(width=900, height=900)
        self.screen.bgcolor("#1a1a1a")  # Fond noir/gris foncé
        self.screen.tracer(0)  # Désactive l'animation automatique

        # Positionner la fenêtre Turtle à droite de l'écran
        try:
            canvas = self.screen.getcanvas()
            canvas.master.geometry("+920+50")  # Position à droite
        except:
            pass

        # Création du turtle principal pour le dessin
        self.artist = turtle.Turtle()
        self.artist.hideturtle()
        self.artist.speed(0)
        self.artist.penup()

        # Dessiner les éléments statiques
        self.draw_background()
        self.draw_intersection()
        self.draw_road_markings()
        self.draw_crosswalks()

        print("🎨 Scène Turtle initialisée avec carrefour amélioré")

    def draw_background(self):
        """Dessine le fond avec zones vertes (trottoirs/espaces verts)"""
        # Zones vertes autour du carrefour
        self.draw_filled_rectangle(-450, -450, 900, 900, "#2d5016")  # Vert foncé

    def draw_intersection(self):
        """Dessine le carrefour avec routes perpendiculaires"""
        road_color = "#3a3a3a"  # Gris asphalte
        border_color = "#1a1a1a"  # Bordure sombre

        # Route horizontale (plus large)
        self.draw_filled_rectangle(-450, -80, 900, 160, road_color)

        # Route verticale (plus large)
        self.draw_filled_rectangle(-80, -450, 160, 900, road_color)

        # Bordures des routes (trottoirs)
        border_width = 8

        # Bordures horizontales
        self.draw_filled_rectangle(-450, -80 - border_width, 900, border_width, border_color)
        self.draw_filled_rectangle(-450, 80, 900, border_width, border_color)

        # Bordures verticales
        self.draw_filled_rectangle(-80 - border_width, -450, border_width, 900, border_color)
        self.draw_filled_rectangle(80, -450, border_width, 900, border_color)

        # Carré central de l'intersection (zone commune)
        self.draw_filled_rectangle(-80, -80, 160, 160, "#4a4a4a")

        print("🛣️  Carrefour dessiné")

    def draw_road_markings(self):
        """Dessine les marquages au sol (lignes médianes et bordures)"""
        # Ligne médiane horizontale (pointillée blanche)
        self.artist.color("white")
        self.artist.pensize(3)

        # Segments de gauche
        for x in range(-400, -100, 30):
            self.artist.goto(x, 0)
            self.artist.pendown()
            self.artist.goto(x + 15, 0)
            self.artist.penup()

        # Segments de droite
        for x in range(100, 400, 30):
            self.artist.goto(x, 0)
            self.artist.pendown()
            self.artist.goto(x + 15, 0)
            self.artist.penup()

        # Ligne médiane verticale (pointillée blanche)
        # Segments du bas
        for y in range(-400, -100, 30):
            self.artist.goto(0, y)
            self.artist.pendown()
            self.artist.goto(0, y + 15)
            self.artist.penup()

        # Segments du haut
        for y in range(100, 400, 30):
            self.artist.goto(0, y)
            self.artist.pendown()
            self.artist.goto(0, y + 15)
            self.artist.penup()

        # Lignes de bordure jaunes (continues)
        self.artist.color("yellow")
        self.artist.pensize(2)

        # Bordures horizontales (voies)
        segments = [
            ((-400, -40), ((-100, -40))),
            ((100, -40), ((400, -40))),
            ((-400, 40), ((-100, 40))),
            ((100, 40), ((400, 40)))
        ]

        for start, end in segments:
            self.artist.goto(start)
            self.artist.pendown()
            self.artist.goto(end)
            self.artist.penup()

        # Bordures verticales (voies)
        segments = [
            ((-40, -400), ((-40, -100))),
            ((-40, 100), ((-40, 400))),
            ((40, -400), ((40, -100))),
            ((40, 100), ((40, 400)))
        ]

        for start, end in segments:
            self.artist.goto(start)
            self.artist.pendown()
            self.artist.goto(end)
            self.artist.penup()

        # Lignes d'arrêt (stop lines) avant l'intersection
        self.artist.color("white")
        self.artist.pensize(4)

        # Ligne d'arrêt horizontale gauche
        self.artist.goto(-110, -40)
        self.artist.pendown()
        self.artist.goto(-110, 40)
        self.artist.penup()

        # Ligne d'arrêt horizontale droite
        self.artist.goto(110, -40)
        self.artist.pendown()
        self.artist.goto(110, 40)
        self.artist.penup()

        # Ligne d'arrêt verticale bas
        self.artist.goto(-40, -110)
        self.artist.pendown()
        self.artist.goto(40, -110)
        self.artist.penup()

        # Ligne d'arrêt verticale haut
        self.artist.goto(-40, 110)
        self.artist.pendown()
        self.artist.goto(40, 110)
        self.artist.penup()

        print("📏 Marquages routiers dessinés")

    def draw_crosswalks(self):
        """Dessine les passages piétons (zebra crossings)"""
        self.artist.color("white")
        stripe_width = 8
        stripe_length = 30

        # Passage piéton sud (bas)
        for i in range(-40, 41, stripe_width * 2):
            self.draw_filled_rectangle(i, -100, stripe_width, -stripe_length, "white")

        # Passage piéton nord (haut)
        for i in range(-40, 41, stripe_width * 2):
            self.draw_filled_rectangle(i, 100, stripe_width, stripe_length, "white")

        # Passage piéton ouest (gauche)
        for i in range(-40, 41, stripe_width * 2):
            self.draw_filled_rectangle(-100, i, -stripe_length, stripe_width, "white")

        # Passage piéton est (droite)
        for i in range(-40, 41, stripe_width * 2):
            self.draw_filled_rectangle(100, i, stripe_length, stripe_width, "white")

        print("🚶 Passages piétons dessinés")

    def draw_filled_rectangle(self, x, y, width, height, color):
        """Dessine un rectangle rempli"""
        self.artist.goto(x, y)
        self.artist.setheading(0)
        self.artist.color(color)
        self.artist.pendown()
        self.artist.fillcolor(color)
        self.artist.begin_fill()

        for _ in range(2):
            self.artist.forward(width)
            self.artist.left(90)
            self.artist.forward(height)
            self.artist.left(90)

        self.artist.end_fill()
        self.artist.penup()

    def draw_rectangle(self, x, y, width, height, color):
        """Dessine un rectangle (sans remplissage)"""
        self.artist.goto(x, y)
        self.artist.setheading(0)
        self.artist.color(color)
        self.artist.pendown()

        for _ in range(2):
            self.artist.forward(width)
            self.artist.left(90)
            self.artist.forward(height)
            self.artist.left(90)

        self.artist.penup()

    def draw_circle(self, x, y, radius, color):
        """Dessine un cercle rempli"""
        self.artist.goto(x, y - radius)
        self.artist.setheading(0)
        self.artist.color(color)
        self.artist.pendown()
        self.artist.fillcolor(color)
        self.artist.begin_fill()
        self.artist.circle(radius)
        self.artist.end_fill()
        self.artist.penup()

    def update(self):
        """Met à jour l'affichage de la scène"""
        self.screen.update()

    def clear(self):
        """Efface la scène et redessine les éléments statiques"""
        self.artist.clear()
        self.draw_background()
        self.draw_intersection()
        self.draw_road_markings()
        self.draw_crosswalks()
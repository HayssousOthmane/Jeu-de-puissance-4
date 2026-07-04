# settings.py
import pymysql

connection = pymysql.connect(
    host     = "localhost",
    user     = "root",
    password = "othmane",
    database = "puissance4"
)

LIGNES   = 6
COLONNES = 7
LARGEUR  = 750
HAUTEUR  = 700
CARRE    = 90
RAYON    = 36
FPS      = 60

# Couleurs (thème vert forêt)
FOND          = (10,  31,  18)
PLATEAU       = (6,  120,  70)
PLATEAU_OMBRE = (4,   90,  52)
VIDE          = (10,  31,  18)
ORANGE        = (251, 130,  31)
ORANGE_OMBRE  = (194,  88,  10)  
BLANC         = (248, 250, 252)   
BLANC_OMBRE   = (180, 190, 195)   
ROUGE        = (255, 0, 0)   
ROUGE_OMBRE  = (180, 0, 0)   
BLEU         = (0, 150, 255)   
BLEU_OMBRE   = (0, 80, 180)   
VERT          = (52,  211, 105)
ROUGE         = (239,  68,  68)
GRIS          = (30,   70,  45)
GRIS_CLAIR    = (134, 179, 150)
BTN           = (6,  120,  70)
BTN_HOVER     = (16, 160,  95)
BTN_OFF       = (40,  80,  55)
NOIR          = (5,   15,   8)

NIVEAU_DEBUTANT      = "debutant"
NIVEAU_INTERMEDIAIRE = "intermediaire"
NIVEAU_AVANCE        = "avance"
PROFONDEUR = {NIVEAU_DEBUTANT: 0, NIVEAU_INTERMEDIAIRE: 3, NIVEAU_AVANCE: 6}

VITESSE_CHUTE = 25
DELAI_IA      = 400

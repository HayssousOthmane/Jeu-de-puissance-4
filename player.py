# player.py
from settings import LIGNES, COLONNES

def creer_grille():
    return [[0] * COLONNES for _ in range(LIGNES)]

def ligne_vide(grille, col):
    for l in range(LIGNES - 1, -1, -1):
        if grille[l][col] == 0: return l
    return -1

def colonnes_dispo(grille):
    return [c for c in range(COLONNES) if ligne_vide(grille, c) != -1]

def placer(grille, col, joueur):
    l = ligne_vide(grille, col)
    if l != -1: grille[l][col] = joueur
    return l

def retirer(grille, ligne, col):
    grille[ligne][col] = 0

def grille_pleine(grille):
    return all(grille[0][c] != 0 for c in range(COLONNES))

def verifier_victoire(grille, j):
    g = grille
    for l in range(LIGNES):
        for c in range(COLONNES - 3):
            if all(g[l][c+i] == j for i in range(4)): return True
    for l in range(LIGNES - 3):
        for c in range(COLONNES):
            if all(g[l+i][c] == j for i in range(4)): return True
    for l in range(LIGNES - 3):
        for c in range(COLONNES - 3):
            if all(g[l+i][c+i] == j for i in range(4)): return True
    for l in range(3, LIGNES):
        for c in range(COLONNES - 3):
            if all(g[l-i][c+i] == j for i in range(4)): return True
    return False

def pions_gagnants(grille, j):
    g = grille
    for l in range(LIGNES):
        for c in range(COLONNES - 3):
            p = [(l, c+i) for i in range(4)]
            if all(g[r][cc] == j for r, cc in p): return p
    for l in range(LIGNES - 3):
        for c in range(COLONNES):
            p = [(l+i, c) for i in range(4)]
            if all(g[r][cc] == j for r, cc in p): return p
    for l in range(LIGNES - 3):
        for c in range(COLONNES - 3):
            p = [(l+i, c+i) for i in range(4)]
            if all(g[r][cc] == j for r, cc in p): return p
    for l in range(3, LIGNES):
        for c in range(COLONNES - 3):
            p = [(l-i, c+i) for i in range(4)]
            if all(g[r][cc] == j for r, cc in p): return p
    return []

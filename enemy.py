# enemy.py
import math, random
from settings import LIGNES, COLONNES, PROFONDEUR, NIVEAU_DEBUTANT, NIVEAU_AVANCE
from player import ligne_vide, colonnes_dispo, verifier_victoire, grille_pleine, placer, retirer

IA, ADV = 2, 1

def choisir_coup(grille, niveau):
    cols = colonnes_dispo(grille)
    if not cols: return -1
    if niveau == NIVEAU_DEBUTANT: return random.choice(cols)
    return _meilleur(grille, PROFONDEUR[niveau], niveau == NIVEAU_AVANCE)

def _meilleur(grille, prof, ab):
    best, cols = -math.inf, []
    for col in colonnes_dispo(grille):
        l = ligne_vide(grille, col); placer(grille, col, IA)
        s = _mm(grille, prof-1, -math.inf, math.inf, False, ab)
        retirer(grille, l, col)
        if s > best: best, cols = s, [col]
        elif s == best: cols.append(col)
    return random.choice(cols)

def _mm(grille, prof, alpha, beta, maximise, ab):
    if verifier_victoire(grille, IA):  return  1000000 + prof
    if verifier_victoire(grille, ADV): return -1000000 - prof
    if grille_pleine(grille) or prof == 0: return _eval(grille)
    cols = colonnes_dispo(grille)
    val = -math.inf if maximise else math.inf
    for col in cols:
        l = ligne_vide(grille, col)
        placer(grille, col, IA if maximise else ADV)
        s = _mm(grille, prof-1, alpha, beta, not maximise, ab)
        retirer(grille, l, col)
        if maximise:
            val = max(val, s); alpha = max(alpha, val)
        else:
            val = min(val, s); beta = min(beta, val)
        if ab and alpha >= beta: break
    return val

def _eval(grille):
    score = [grille[l][COLONNES//2] for l in range(LIGNES)].count(IA) * 3
    for f in _fenetres(grille):
        ia, adv, vide = f.count(IA), f.count(ADV), f.count(0)
        if ia==4: score+=100
        elif ia==3 and vide==1: score+=5
        elif ia==2 and vide==2: score+=2
        if adv==3 and vide==1: score-=4
    return score

def _fenetres(grille):
    g, f = grille, []
    for l in range(LIGNES):
        for c in range(COLONNES-3): f.append([g[l][c+i] for i in range(4)])
    for l in range(LIGNES-3):
        for c in range(COLONNES): f.append([g[l+i][c] for i in range(4)])
    for l in range(LIGNES-3):
        for c in range(COLONNES-3): f.append([g[l+i][c+i] for i in range(4)])
    for l in range(3, LIGNES):
        for c in range(COLONNES-3): f.append([g[l-i][c+i] for i in range(4)])
    return f

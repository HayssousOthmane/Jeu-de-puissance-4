# main.py
import pygame, sys, time, math, matplotlib.pyplot as plt
from settings import *
from player import creer_grille, ligne_vide, colonnes_dispo, placer, verifier_victoire, grille_pleine, pions_gagnants
from enemy import choisir_coup
from database import initialiser_db, creer_joueur, get_joueur, get_classement, enregistrer_partie, get_stats

pygame.init()
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.RESIZABLE)
pygame.display.set_caption("Puissance 4")
clock  = pygame.time.Clock()
surf   = pygame.Surface((LARGEUR, HAUTEUR))
F_GRD  = pygame.font.SysFont("segoeui", 38, bold=True)
F_NOR  = pygame.font.SysFont("segoeui", 26)
F_PET  = pygame.font.SysFont("segoeui", 20)



def fond():
    surf.fill(FOND)

def txt(texte, font, couleur, x, y, ancre="center"):
    r = font.render(str(texte), True, couleur)
    rc = r.get_rect(**{ancre: (x, y)})
    surf.blit(r, rc)

def btn(rect, label, hover=False, off=False):
    pygame.draw.rect(surf, BTN_OFF if off else (BTN_HOVER if hover else BTN), rect, border_radius=10)
    pygame.draw.rect(surf, BLANC, rect, 2, border_radius=10)
    txt(label, F_NOR, BLANC, rect.centerx, rect.centery)

def mx_log():
    mx, my = pygame.mouse.get_pos()
    w, h = ecran.get_size()
    return int(mx * LARGEUR / w), int(my * HAUTEUR / h)
    
def flip():
    ecran.blit(pygame.transform.scale(surf, ecran.get_size()), (0, 0))
    pygame.display.flip()

def ox(c): return 30 + c * CARRE + CARRE // 2
def oy(l): return 140 + l * CARRE + CARRE // 2

# ── Dessin plateau ────────────────────────────────────────────────────────────

def dessiner(grille, gagnants=None, acol=None, ay=None, ajoueur=None):
    gagnants = gagnants or []
    pygame.draw.rect(surf, PLATEAU, (20, 130, COLONNES*CARRE+20, LIGNES*CARRE+20), border_radius=12)
    t = pygame.time.get_ticks()
    for l in range(LIGNES):
        for c in range(COLONNES):
            cx, cy, v = ox(c), oy(l), grille[l][c]
            if v == 0:
                pygame.draw.circle(surf, VIDE, (cx, cy), RAYON)
            else:
                col, omb = (ROUGE, ROUGE_OMBRE) if v == 1 else (ORANGE, ORANGE_OMBRE)
                if (l, c) in gagnants:
                    p = int(abs(math.sin(t/200)) * 6)
                    pygame.draw.circle(surf, VERT, (cx, cy), RAYON + p + 4)
                pygame.draw.circle(surf, omb, (cx+3, cy+3), RAYON)
                pygame.draw.circle(surf, col, (cx, cy), RAYON)
    if acol is not None:
        col, omb = (ROUGE, ROUGE_OMBRE) if ajoueur == 1 else (BLANC, BLANC_OMBRE)
        pygame.draw.circle(surf, omb, (ox(acol)+3, int(ay)+3), RAYON)
        pygame.draw.circle(surf, col, (ox(acol), int(ay)), RAYON)

def animer(grille, col, ligne_c, joueur, gagnants=None):
    cible = oy(ligne_c)
    ay = 60
    while ay < cible:
        ay = min(ay + VITESSE_CHUTE, cible)
        fond(); dessiner(grille, gagnants, col, ay, joueur); flip(); clock.tick(FPS)

def col_souris(mx):
    for c in range(COLONNES):
        if 30 + c*CARRE <= mx < 30 + (c+1)*CARRE: return c
    return -1

# ── Graphiques Matplotlib ─────────────────────────────────────────────────────

def afficher_graphiques(joueur_id):
    s = get_stats(joueur_id)
    if not s: return
    j = s["joueur"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    fig.suptitle(f"Stats de {j['nom']}", fontweight="bold")
    vals = [j["victoires"], j["defaites"], j["nuls"]]
    labs = ["Victoires", "Défaites", "Nuls"]
    cols = ["#34d399", "#f87171", "#94a3b8"]
    nz   = [(v, l, c) for v, l, c in zip(vals, labs, cols) if v > 0]
    if nz:
        v, l, c = zip(*nz)
        axes[0].pie(v, labels=l, colors=c, autopct="%1.0f%%", startangle=90)
    else:
        axes[0].text(0.5, 0.5, "Aucune partie", ha="center", va="center")
    axes[0].set_title("Résultats")
    niveaux_db = {r["niveau_ia"]: r["nb"] for r in s["niveaux"]}
    noms_niv   = [NIVEAU_DEBUTANT, NIVEAU_INTERMEDIAIRE, NIVEAU_AVANCE]
    vals_niv   = [niveaux_db.get(n, 0) for n in noms_niv]
    axes[1].bar(noms_niv, vals_niv, color=["#34d399", "#fbbf24", "#f87171"])
    axes[1].set_title("Parties par niveau IA")
    axes[1].set_xlabel(f"Durée moy : {s['duree_moy']}s")
    plt.tight_layout(); plt.show()

# ── Écran saisie texte ────────────────────────────────────────────────────────

def saisir_nom(titre, sous_titre=""):
    champ, erreur = "", ""
    b_ok  = pygame.Rect(LARGEUR//2 - 130, 380, 120, 44)
    b_new = pygame.Rect(LARGEUR//2 +  10, 380, 120, 44)
    b_ret = pygame.Rect(20, 20, 100, 36)
    while True:
        mx, my = mx_log()
        fond()
        txt(titre,     F_GRD, VERT,      LARGEUR//2, 140)
        txt(sous_titre, F_PET, GRIS_CLAIR, LARGEUR//2, 185)
        r = pygame.Rect(LARGEUR//2-160, 230, 320, 49)
        pygame.draw.rect(surf, GRIS, r, border_radius=8)
        pygame.draw.rect(surf, VERT, r, 2, border_radius=8)
        txt(champ + "|", F_NOR, BLANC, r.centerx, r.centery)
        joueurs = get_classement()
        noms = "  ".join(j["nom"] for j in joueurs[:7])
        txt("Joueurs existants : " + (noms or "—"), F_PET, GRIS_CLAIR, LARGEUR//2, 310)
        btn(b_ok,  "Connexion", hover=b_ok.collidepoint(mx, my))
        btn(b_new, "Créer",     hover=b_new.collidepoint(mx, my))
        btn(b_ret, "← Retour", hover=b_ret.collidepoint(mx, my))
        if erreur: txt(erreur, F_PET, ROUGE, LARGEUR//2, 445)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_BACKSPACE: champ = champ[:-1]
                elif ev.key == pygame.K_RETURN:
                    j = get_joueur(champ)
                    if j: return j
                    else: erreur = "Joueur introuvable."
                elif len(champ) < 20: champ += ev.unicode
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if b_ret.collidepoint(mx, my): return None
                if b_ok.collidepoint(mx, my):
                    j = get_joueur(champ)
                    if j: return j
                    else: erreur = "Joueur introuvable."
                if b_new.collidepoint(mx, my):
                    if champ.strip():
                        creer_joueur(champ.strip())
                        j = get_joueur(champ.strip())
                        if j: return j
                    else: erreur = "Entrez un nom."
        flip(); clock.tick(FPS)

# ── Menu principal ────────────────────────────────────────────────────────────

def menu():
    b = [pygame.Rect(LARGEUR//2 - 140, 220 + i*75, 280, 55) for i in range(5)]
    labels = ["  Joueur vs Joueur", "  Joueur vs IA", "  Classement", "  Mes statistiques", "  Quitter"]
    while True:
        mx, my = mx_log()
        fond()
        t = pygame.time.get_ticks()
        txt("PUISSANCE 4", F_GRD, VERT, LARGEUR//2, 100 + int(abs(math.sin(t/900))*6))
        txt("Édition Pro", F_PET, GRIS_CLAIR, LARGEUR//2, 150)
        for i, (r, l) in enumerate(zip(b, labels)):
            btn(r, l, hover=r.collidepoint(mx, my))
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, r in enumerate(b):
                    if r.collidepoint(mx, my): return i
        flip(); clock.tick(FPS)

# ── Menu niveau IA ────────────────────────────────────────────────────────────

def choisir_niveau():
    niveaux = [NIVEAU_DEBUTANT, NIVEAU_INTERMEDIAIRE, NIVEAU_AVANCE]
    labels  = ["  Débutant", "  Intermédiaire", "  Avancé"]
    bs = [pygame.Rect(LARGEUR//2 - 130, 250 + i*80, 260, 55) for i in range(3)]
    b_ret = pygame.Rect(20, 20, 10, 15)
    while True:
        mx, my = mx_log()
        fond()
        txt("Niveau de l'IA", F_GRD, VERT, LARGEUR//2, 160)
        for r, l in zip(bs, labels): btn(r, l, hover=r.collidepoint(mx, my))
        btn(b_ret, "← Retour", hover=b_ret.collidepoint(mx, my))
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if b_ret.collidepoint(mx, my): return None
                for i, r in enumerate(bs):
                    if r.collidepoint(mx, my): return niveaux[i]
        flip(); clock.tick(FPS)

# ── Classement ────────────────────────────────────────────────────────────────

def ecran_classement():
    b_ret = pygame.Rect(20, 20, 100, 36)
    while True:
        mx, my = mx_log()
        fond()
        txt("🏆  Classement", F_GRD, VERT, LARGEUR//2, 60)
        joueurs = get_classement()
        entetes = ["#", "Nom", "Parties", "V", "D", "N", "Score"]
        xs      = [40, 90, 250, 360, 420, 475, 550]
        for i, (e, x) in enumerate(zip(entetes, xs)): txt(e, F_PET, GRIS_CLAIR, x, 120, "topleft")
        pygame.draw.line(surf, GRIS, (30, 140), (680, 140), 1)
        for rang, j in enumerate(joueurs[:10], 1):
            y  = 140 + rang * 32
            cl = VERT if rang == 1 else BLANC
            for val, x in zip([rang, j["nom"], j["parties"], j["victoires"], j["defaites"], j["nuls"], j["score"]], xs):
                txt(val, F_PET, cl, x, y, "topleft")
        btn(b_ret, "← Retour", hover=b_ret.collidepoint(mx, my))
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if b_ret.collidepoint(mx, my): return
        flip(); clock.tick(FPS)

# ── Partie ────────────────────────────────────────────────────────────────────

def jouer(j1, j2, mode, niveau):
    grille  = creer_grille()
    actuel  = 1
    noms    = {1: j1["nom"], 2: j2["nom"] if j2 else f"IA ({niveau})"}
    score   = {1: 0, 2: 0}
    gagnants_pos = []
    attente_ia   = False
    t_ia         = 0
    debut        = time.time()
    b_rejouer    = pygame.Rect(LARGEUR//2 - 200, HAUTEUR - 65, 175, 48)
    b_menu       = pygame.Rect(LARGEUR//2 + 25,  HAUTEUR - 65, 175, 48)
    termine, gagnant = False, None

    while True:
        mx, my = mx_log()
        cs     = col_souris(mx)
        fond()
        txt("PUISSANCE 4", F_GRD, VERT, LARGEUR//2, 35)
        txt(f"{noms[1]} : {score[1]}", F_NOR, ORANGE, 80,             75)
        txt(f"{noms[2]} : {score[2]}", F_NOR, BLANC,  LARGEUR - 80,   75, ancre="topright" if False else "center")
        if not termine:
            cl  = ORANGE if actuel == 1 else BLANC
            msg = "L'IA réfléchit…" if attente_ia else f"Tour de {noms[actuel]}"
            txt(msg, F_PET, cl, LARGEUR//2, 110)
            if cs >= 0 and not attente_ia and not (mode == "JVI" and actuel == 2):
                pygame.draw.circle(surf, ORANGE if actuel == 1 else BLANC, (ox(cs), 110), RAYON - 6)
        dessiner(grille, gagnants_pos)
        if termine:
            msg = f"  {noms[gagnant]} gagne !" if gagnant else "Match nul !"
            txt(msg, F_GRD, VERT if not gagnant else (ORANGE if gagnant == 1 else BLANC), LARGEUR//2, HAUTEUR - 95)
            btn(b_rejouer, "↺  Rejouer", hover=b_rejouer.collidepoint(mx, my))
            btn(b_menu,    "☰  Menu",    hover=b_menu.collidepoint(mx, my))

        # IA
        if not termine and mode == "JVI" and actuel == 2:
            if not attente_ia:
                attente_ia, t_ia = True, pygame.time.get_ticks() + DELAI_IA
            elif pygame.time.get_ticks() >= t_ia:
                col = choisir_coup(grille, niveau)
                if col >= 0:
                    l = ligne_vide(grille, col)
                    animer(grille, col, l, actuel, gagnants_pos)
                    placer(grille, col, actuel)
                    if verifier_victoire(grille, actuel):
                        gagnant, termine = actuel, True
                        gagnants_pos = pions_gagnants(grille, actuel)
                        _sauver(j1, j2, mode, niveau, gagnant, debut, score)
                    elif grille_pleine(grille):
                        gagnant, termine = None, True
                        _sauver(j1, j2, mode, niveau, gagnant, debut, score)
                    else: actuel = 2 if actuel == 1 else 1
                attente_ia = False

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if termine:
                    if b_rejouer.collidepoint(mx, my):
                        grille = creer_grille(); actuel = 1
                        termine = False; gagnant = None; gagnants_pos = []; debut = time.time()
                    if b_menu.collidepoint(mx, my): return
                elif not attente_ia and not (mode == "JVI" and actuel == 2):
                    col = col_souris(mx)
                    if col >= 0 and ligne_vide(grille, col) != -1:
                        l = ligne_vide(grille, col)
                        animer(grille, col, l, actuel, gagnants_pos)
                        placer(grille, col, actuel)
                        if verifier_victoire(grille, actuel):
                            gagnant, termine = actuel, True
                            gagnants_pos = pions_gagnants(grille, actuel)
                            _sauver(j1, j2, mode, niveau, gagnant, debut, score)
                        elif grille_pleine(grille):
                            gagnant, termine = None, True
                            _sauver(j1, j2, mode, niveau, gagnant, debut, score)
                        else: actuel = 2 if actuel == 1 else 1
        flip(); clock.tick(FPS)

def _sauver(j1, j2, mode, niveau, gagnant, debut, score):
    if gagnant == 1: score[1] += 1; res = "victoire_j1"
    elif gagnant == 2: score[2] += 1; res = "victoire_j2"
    else: res = "nul"
    enregistrer_partie(j1["id"], j2["id"] if j2 else None, mode, niveau, res, int(time.time()-debut))

# ── Lancement ─────────────────────────────────────────────────────────────────

def main():
    initialiser_db()
    while True:
        choix = menu()
        if choix == 0:
            j1 = saisir_nom("Joueur 1", "Entrez votre nom")
            if not j1: continue
            j2 = saisir_nom("Joueur 2", "Entrez votre nom")
            if not j2: continue
            jouer(j1, j2, "JVJ", None)
        elif choix == 1:
            j1 = saisir_nom("Joueur", "Entrez votre nom")
            if not j1: continue
            niv = choisir_niveau()
            if not niv: continue
            jouer(j1, None, "JVI", niv)
        elif choix == 2:
            ecran_classement()
        elif choix == 3:
            j = saisir_nom("Statistiques", "Entrez votre nom")
            if j: afficher_graphiques(j["id"])
        elif choix == 4:
            pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()

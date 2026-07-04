# database.py
from settings import connection

def get_cursor():
    """Retourne un curseur DictCursor depuis la connexion globale."""
    connection.ping(reconnect=True)   # reconnecte si la connexion est tombée
    return connection.cursor(pymysql.cursors.DictCursor)

import pymysql

def initialiser_db():
    cur = connection.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS joueurs (
        id INT AUTO_INCREMENT PRIMARY KEY, nom VARCHAR(50) UNIQUE,
        parties INT DEFAULT 0, victoires INT DEFAULT 0,
        defaites INT DEFAULT 0, nuls INT DEFAULT 0, score INT DEFAULT 0)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS parties (
        id INT AUTO_INCREMENT PRIMARY KEY, date_partie DATETIME DEFAULT NOW(),
        joueur1_id INT, joueur2_id INT NULL, mode VARCHAR(5),
        niveau_ia VARCHAR(20) NULL, resultat VARCHAR(20), duree INT DEFAULT 0,
        FOREIGN KEY (joueur1_id) REFERENCES joueurs(id))""")
    connection.commit()

def creer_joueur(nom):
    try:
        cur = connection.cursor()
        cur.execute("INSERT INTO joueurs (nom) VALUES (%s)", (nom,))
        connection.commit()
        return cur.lastrowid
    except: return None

def get_joueur(nom):
    cur = connection.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM joueurs WHERE nom=%s", (nom,))
    return cur.fetchone()

def get_classement():
    cur = connection.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM joueurs ORDER BY score DESC")
    return cur.fetchall()

def enregistrer_partie(j1_id, j2_id, mode, niveau, resultat, duree):
    cur = connection.cursor()
    cur.execute("INSERT INTO parties (joueur1_id,joueur2_id,mode,niveau_ia,resultat,duree) VALUES (%s,%s,%s,%s,%s,%s)",
                (j1_id, j2_id, mode, niveau, resultat, duree))
    if resultat == "victoire_j1":
        cur.execute("UPDATE joueurs SET victoires=victoires+1,score=score+3,parties=parties+1 WHERE id=%s", (j1_id,))
        if j2_id: cur.execute("UPDATE joueurs SET defaites=defaites+1,parties=parties+1 WHERE id=%s", (j2_id,))
    elif resultat == "victoire_j2":
        cur.execute("UPDATE joueurs SET defaites=defaites+1,parties=parties+1 WHERE id=%s", (j1_id,))
        if j2_id: cur.execute("UPDATE joueurs SET victoires=victoires+1,score=score+3,parties=parties+1 WHERE id=%s", (j2_id,))
    else:
        cur.execute("UPDATE joueurs SET nuls=nuls+1,score=score+1,parties=parties+1 WHERE id=%s", (j1_id,))
        if j2_id: cur.execute("UPDATE joueurs SET nuls=nuls+1,score=score+1,parties=parties+1 WHERE id=%s", (j2_id,))
    connection.commit()

def get_stats(joueur_id):
    cur = connection.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM joueurs WHERE id=%s", (joueur_id,))
    j = cur.fetchone()
    cur.execute("SELECT niveau_ia, COUNT(*) nb FROM parties WHERE joueur1_id=%s AND mode='JVI' GROUP BY niveau_ia", (joueur_id,))
    niveaux = cur.fetchall()
    cur.execute("SELECT AVG(duree) moy FROM parties WHERE joueur1_id=%s OR joueur2_id=%s", (joueur_id, joueur_id))
    moy = (cur.fetchone() or {}).get("moy") or 0
    return {"joueur": j, "niveaux": niveaux, "duree_moy": round(float(moy), 1)}

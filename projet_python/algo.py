import os

class pion:
    def __init__(self, etat = 0):
        self.__etat = 0
        self.set_etat(etat)

    def get_etat(self):
        return self.__etat

    def set_etat(self, nv_etat):
        if nv_etat in [0, 1, 2, 3]:
            self.__etat = nv_etat

    def symbole(self):
        if self.get_etat() == 0:
            return " "
        elif self.get_etat() == 1:
            return "O"
        elif self.get_etat() == 2:
            return "X"
        elif self.get_etat() == 3:
            return "P"
        else:
            return "commande incorrect"
    #permet de mettre le symbole lier au joueur


class plateau:
    def __init__(self, ligne = 10, colonnes = 10):
        self.__set_ligne(ligne)
        self.__set_colonnes(colonnes)
    #permet de retourner le tableau 10*10

        self.__initialiser_grille()

    def __initialiser_grille(self):
        self.__grille = []
        self.__historique = {}
        self.__position_actuelle = None
        self.__egalite = False # passe a True quand un joueur obtient l'egalite par repetition
        for i in range(self.get_ligne()):
            ligne_plateau = []
            for j in range(self.get_colonnes()):
                ligne_plateau.append(pion(0))
            self.__grille.append(ligne_plateau)
            #permet de trouver une coordonnée précise

    def get_ligne(self):
        return self.__ligne

    def __set_ligne(self, ligne):
        self.__ligne = ligne

    def get_colonnes(self):
        return self.__colonnes

    def __set_colonnes(self, colonnes):
        self.__colonnes = colonnes

    def get_etat(self, i, j):
        if 0 <= i < self.__ligne and 0 <= j < self.__colonnes:
            return self.__grille[i][j].get_etat()
        return None

    def placer_pion(self, i, j, etat=1):
        if 0 <= i < self.get_ligne() and 0 <= j < self.get_colonnes():
            self.__grille[i][j].set_etat(etat)
            #regarde si les futur coordonnées ordonner par le joueur existe ou si elles sont dans la grille ou non

    def __placer_pions_depart(self):
        di = self.__ligne - 1
        dj = self.__colonnes - 1
        self.placer_pion(0, 0, 2)
        self.placer_pion(di, dj, 2)
        self.placer_pion(0, dj, 1)
        self.placer_pion(di, 0, 1)

    def charger_config(self, chemin_fichier):
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), chemin_fichier)
        lignes_utiles = []
        with open(chemin, "r", encoding="utf-8") as fichier:
            for ligne in fichier:
                ligne = ligne.strip()
                if ligne and not ligne.startswith("#"):
                    lignes_utiles.append([int(caractere) for caractere in ligne])

        if not lignes_utiles:
            return

        self.__set_ligne(len(lignes_utiles))
        self.__set_colonnes(len(lignes_utiles[0]))
        self.__initialiser_grille()

        for i in range(self.__ligne):
            for j in range(self.__colonnes):
                self.placer_pion(i, j, lignes_utiles[i][j])

    def mods(self, mods):
        if mods == "classic":
            self.__initialiser_grille()
            self.__placer_pions_depart()
        elif mods.endswith(".txt"):
            self.charger_config(mods)
        else:
            self.__initialiser_grille()
            self.__placer_pions_depart()
        self.__enregistrer_position(1) #le joueur commence a 1


    def __cle_position(self, joueur_au_trait):
        etat = tuple(
            self.__grille[i][j].get_etat()
            for i in range(self.__ligne)
            for j in range(self.__colonnes)
        )
        return (etat, joueur_au_trait)

    def __enregistrer_position(self, joueur_au_trait):
        cle = self.__cle_position(joueur_au_trait)
        self.__historique[cle] = self.__historique.get(cle, 0) + 1
        self.__position_actuelle = cle

    def __egalite_demande(self):
        #True si la position actuelle a été rencontrée 3 fois, sinon False
        return self.__historique.get(self.__position_actuelle, 0) >= 3

    def demander_egalite(self):
        # un des deux joueurs peut demander l'égalité si la position actuelle a été rencontrée 3 fois
        if self.__egalite_demande():
            self.__egalite = True
            return True
        return False

    def egalite_confirmer(self):
        return self.__egalite

    def passer_tour(self, joueur):
        # le joueur au trait est bloqué : c'est maintenant "joueur" qui est au trait.
        # on corrige la position enregistrée après le dernier coup (elle avait l'autre joueur au trait)
        cle = self.__position_actuelle
        self.__historique[cle] -= 1
        if self.__historique[cle] == 0:
            del self.__historique[cle]
        self.__enregistrer_position(joueur)


    def coup_valide(self, i1, j1, i2, j2, joueur):
        # regarde si les coordonnées sont présent dans la grille
        if not (0 <= i1 < self.__ligne and 0 <= j1 < self.__colonnes):
            return False
        if not (0 <= i2 < self.__ligne and 0 <= j2 < self.__colonnes):
            return False

        if self.__grille[i1][j1].get_etat() != joueur or self.__grille[i2][j2].get_etat() != 0:
            return False
        #Check si le départ appartient au jouer et que l'arriver est vide (0)

        distance = max(abs(i2 - i1), abs(j2 - j1))
        #case d'arriver - case de départ l'inverse est possible grace a abs
        if distance not in (1, 2):
            return False

        self.__grille[i2][j2].set_etat(joueur)
        if distance == 2:
            self.__grille[i1][j1].set_etat(0)
        # mouvement

        adversaire = 2 if joueur == 1 else 1
        for dl in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nl, nc = i2 + dl, j2 + dc
                if 0 <= nl < self.__ligne and 0 <= nc < self.__colonnes:
                    if self.__grille[nl][nc].get_etat() == adversaire:
                        self.__grille[nl][nc].set_etat(joueur)
        self.__enregistrer_position(adversaire)
        return True

    def deplacement_possible(self, i1, j1, i2, j2, joueur):
        if not (0 <= i1 < self.__ligne and 0 <= j1 < self.__colonnes):
            return False
        if not (0 <= i2 < self.__ligne and 0 <= j2 < self.__colonnes):
            return False
        if self.__grille[i1][j1].get_etat() != joueur or self.__grille[i2][j2].get_etat() != 0:
            return False
        distance = max(abs(i2 - i1), abs(j2 - j1))
        return distance in (1, 2)

    def coup_possible(self, joueur):
        for i1 in range(self.__ligne):
            for j1 in range(self.__colonnes):
                # on regarde toute la grille
                if self.__grille[i1][j1].get_etat() == joueur:
                    #on regarde les pions des joueurs pour pouvoir partir de la, si c'est vide on ne peut pas partir de la

                    for dl in range(-2, 3):
                        for dc in range(-2, 3):
                            #pour chacun des pions on test les déplacement autour de lui de (-2, -1, 0, 1, 2)
                            #la case d'arriver est i1 + dl et j1 + dc

                            if self.deplacement_possible(i1, j1, i1 + dl, j1 + dc, joueur):
                                return True
                            #une fois qu'on trouve un coup valide, distance de 1 ou 2 il renvoie True sinon il retourne False
        return False

    def case_atteignable(self, i, j, joueur):
        case = []
        for dl in range(-2, 3):
            for dc in range(-2, 3):
                if self.deplacement_possible(i, j, i + dl, j + dc, joueur):
                    case.append((i + dl, j + dc))
        return case

    def cases_vides(self):
        for i in range(self.__ligne):
            for j in range(self.__colonnes):
                if self.__grille[i][j].get_etat() == 0:
                    return True
        return False

    def p_fini(self):
        j1, j2 = self.compter_pions()
        if j1 == 0 or j2 == 0:
            return True
        if not self.cases_vides():
            return True
        if not self.coup_possible(1) and not self.coup_possible(2):
            return True
        return False

    def gagnant(self):
        j1, j2 = self.compter_pions()
        if j1 > j2:
            return 1
        elif j2 > j1:
            return 2
        else:
            return 0

    def compter_pions(self):
        j1 = 0
        j2 = 0
        for i in range(self.__ligne):
            for j in range(self.__colonnes):
                etat = self.__grille[i][j].get_etat()
                if etat == 1:
                    j1 += 1
                elif etat == 2:
                    j2 += 1
        return j1, j2


    def affichage(self):
        entete_col = "   " + " | ".join(f"{j}" for j in range(self.__colonnes))
        print(entete_col)
        for i in range (self.__ligne):
            ligne_str = " | ".join(self.__grille[i][j].symbole() for j in range(self.__colonnes))
            print(f"{i:2d} : {ligne_str}")
        j1, j2 = self.compter_pions()
        print(f"Score -> joueur 1 (0) : {j1} | joueur 2 (X) : {j2}\n")

def choisir_taille():
        taille = {
            "1": (7, 7),
            "2": (8, 8),
            "3": (9, 9),
            "4": (10, 10)

        }
        print("=== choisis la taille ===")
        print("1 - 7*7")
        print("2 - 8*8")
        print("3 - 9*9")
        print("4 - 10*10")

        while True:
            #lance une boucle qui s'arrete avec un return ou un break
            choix = input("choix (1-4) : ").strip()
            #demande l'utilisateur de choisir entre 1-4
            if choix in taille:
                #check si le choix choisie existe dans le dictionnaire
                return taille[choix]
            print("Choix invalide, essaie encore.")

def choisir_mode(nb_ligne=None, nb_colonnes=None):
        mods = {
            "0": "classic",
            "1": "config1.txt",
            "2": "config2.txt",
            "3": "config3.txt",
            "4": "config4.txt",
            "5": "config5.txt",
            "6": "config6.txt",
            "7": "config7.txt",
            "8": "config8.txt",
        }
        print("=== choisi le mod ===")
        print("0 - classic")
        for k in range(1, 9):
            print(f"{k} - {mods[str(k)]}")

        while True:
            choix = input("choix (0-8) : ").strip()
            if choix in mods:
                return mods[choix]
            print("Choix invalide, essaie encore.")

def demander_coup(joueur):
        print(f"C'est au tour du joueur {joueur}")
        while True:
            s1 = input("ligne de départ (appuyer sur 'w' pour quitter): ").strip().lower()
            #lit la première réponse en forme de text et enlève les espace avec .strip et met tout en minuscule avec .lower
            if s1 == "w":
                return None
            #si le joueur tape"w" alors le jeu s'arrete
            try:
                i1 = int(s1)
                j1 = int(input("colonne de départ : ").strip())
                i2 = int(input("ligne d'arriver : ").strip())
                j2 = int(input("colonne d'arriver :").strip())
                return i1, j1, i2, j2
            except ValueError:
                print("Entrée invalide, mets des nombres.")
            #try va essayer de mettre les 4 saisies en entiers (i1, i2, j1, j2) pour les renvoyer
            #ValueError si on tape "dhei" ou laisser vide au lieu d'un nombre,int(...) lève une Error, au lieu de faire planter le programme on affiche "entrée invalide, met un nombre" 

def jouer(m_plateau):
        joueur = 1
        while True:
            m_plateau.affichage()

            if m_plateau.p_fini():
                g = m_plateau.gagnant()
                if g == 1:
                    print("Victoire du joueur 1 (O) ")
                elif g == 2:
                    print("Victoire du joueur 2 (X)")
                else:
                    print("Egalité")
                break

            if not m_plateau.coup_possible(joueur):
                print(f"Joueur{joueur} n'a plus de coup possible, il passe son tour.")
                joueur = 2 if joueur == 1 else 1
                m_plateau.passer_tour(joueur)
                continue

            coup = demander_coup(joueur)
            if coup is None:
                print("Partie arreter")
                break

            i1, j1, i2, j2 = coup
            if m_plateau.coup_valide(i1, j1, i2, j2, joueur):
                joueur = 2 if joueur == 1 else 1
            else:
                print("Coup impossible, retry")

if __name__ == "__main__":
    mode_choisi = choisir_mode()
    if mode_choisi == "classic":
        nb_l, nb_c = choisir_taille()
        p = plateau(nb_l, nb_c)
    else:
        p = plateau()
    p.mods(mode_choisi)
    jouer(p)
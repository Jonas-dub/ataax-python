import tkinter as tk
from tkinter import messagebox
from algo import plateau
import os
try:
    import winsound  # n'existe que sous Windows
except ImportError:
    winsound = None  # sous Mac / Linux le jeu se lance quand même, sans le son

# couleurs du jeu
FOND = "#FAF6EE"          # fond de la fenêtre (crème)
CASE = "#E8D5B0"          # cases du plateau (beige)
TRAIT = "#A68B5B"         # quadrillage (brun clair)
OBSTACLE = "#7A6A55"      # cases bloquées (taupe)
TEXTE = "#3B2F2F"         # texte du menu
SELECTION = "#2E7D32"     # cercle et cases atteignables (vert)
COULEUR_JOUEUR = {1: "#C62828", 2: "#191970"}  # joueur 1 rouge, joueur 2 bleu nuit

class Jeu:
    def __init__(self, taille_case=50):
        self.__taille = taille_case
        self.__marge = 40

        self.__fenetre = tk.Tk()
        self.__fenetre.configure(bg=FOND)

        self.__afficher_menu()  #la partie démarre qu'après le choix du plateau

    def __afficher_menu(self):
        self.__menu = tk.Frame(self.__fenetre, bg=FOND)
        self.__menu.pack(padx=40, pady=30)

        tk.Label(self.__menu, text="Choisis un plateau", bg=FOND, fg=TEXTE,font=("Arial", 16, "bold")).pack(pady=(0, 15))
        tk.Label(self.__menu, text="Taille (classique):", bg=FOND, fg=TEXTE).pack()

        self.__choix_taille = tk.Spinbox(self.__menu, from_=7, to=10, width=5, state="readonly")
        self.__choix_taille.pack(pady=(0, 10))

        modes = ["classic"] + [f"config{k}.txt" for k in range(1, 9)]
        for mode in modes:
            tk.Button(self.__menu,text=f"Jouer en mode {mode}", command=lambda m=mode: self.__lancer_partie(m), width=20).pack(pady=5)

        self.__jouer_son("menu-gotaga", boucle=True)

    def __lancer_partie(self, mode):
        n = int(self.__choix_taille.get())
        self.__menu.destroy()
        self.__arreter_son()

        self.__plateau = plateau(n, n)
        self.__plateau.mods(mode)  # place les pions de départ et les obstacles selon le mode
        self.__mode = mode

        self.__joueur = 1
        self.__selection = None

        largeur = self.__plateau.get_colonnes() * self.__taille + 2 * self.__marge
        hauteur = self.__plateau.get_ligne() * self.__taille + 2 * self.__marge
        self.__canvas = tk.Canvas(self.__fenetre, width=largeur, height=hauteur, bg=FOND, highlightthickness=0)
        self.__canvas.pack()

        self.__label = tk.Label(self.__fenetre, text=f"Joueur {self.__joueur} à jouer", bg=FOND, font=("Arial", 14, "bold"))
        self.__label.pack(pady=(0, 15))

        tk.Button(self.__fenetre, text="Demander l'égalité", command=self.__demander_egalite, width=20).pack(pady=(0, 15))

        self.__canvas.bind("<Button-1>", self.__clic)

        self.__dessiner()  # à la fin : le canvas et le label doivent déjà exister

    def __dessiner(self):
        self.__canvas.delete("all")
        t = self.__taille
        m = self.__marge

        for i in range(self.__plateau.get_ligne()):
            for j in range(self.__plateau.get_colonnes()):
                x0 = m + j * t
                y0 = m + i * t
                x1 = x0 + t
                y1 = y0 + t

                etat = self.__plateau.get_etat(i, j)

               
                if etat == 3:
                    fond = OBSTACLE
                else:
                    fond = CASE
                self.__canvas.create_rectangle(x0, y0, x1, y1, fill=fond, outline=TRAIT)

                
                if etat == 1 or etat == 2:
                    self.__canvas.create_oval(x0 + 8, y0 + 8, x1 - 8, y1 - 8, fill=COULEUR_JOUEUR[etat], outline="")

        # sélection : dessinée une seule fois, après toute la grille (donc par-dessus)
        if self.__selection is not None:
            si, sj = self.__selection
            # cercle autour du pion sélectionné (retrait de 3 : un peu plus grand que le pion)
            self.__canvas.create_oval(m + sj * t + 3, m + si * t + 3, m + sj * t + t - 3, m + si * t + t - 3, outline=SELECTION, width=3)

            # un petit rond au centre de chaque case où le pion peut aller
            for (ci, cj) in self.__plateau.case_atteignable(si, sj, self.__joueur):
                cx = m + cj * t + t // 2   # centre de la case en x
                cy = m + ci * t + t // 2   # centre de la case en y
                self.__canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, outline=SELECTION, width=3)

        j1, j2 = self.__plateau.compter_pions()
        self.__canvas.create_text(m, m // 2, text=f"Joueur 1 : {j1} pions", anchor="w", fill=COULEUR_JOUEUR[1], font=("Arial", 12, "bold"))
        self.__canvas.create_text(m + self.__plateau.get_colonnes() * t, m // 2, text=f"Joueur 2 : {j2} pions", anchor="e", fill=COULEUR_JOUEUR[2], font=("Arial", 12, "bold"))

        self.__label.config(text=f"Joueur {self.__joueur} à jouer", fg=COULEUR_JOUEUR[self.__joueur])

    def __case_cliquee(self, x, y):
        t = self.__taille
        m = self.__marge

        # clic en dehors de la grille (dans la marge ou après la dernière case)
        if x < m or x >= m + self.__plateau.get_colonnes() * t or y < m or y >= m + self.__plateau.get_ligne() * t:
            return None

        i = (y - m) // t
        j = (x - m) // t

        return (i, j)

    def __clic(self, event):
        case = self.__case_cliquee(event.x, event.y)
        if case is None:
            return
        i, j = case

        # 1er clic, ou clic sur un autre de ses pions : on (re)sélectionne ce pion
        pion_jouable = self.__plateau.get_etat(i, j) == self.__joueur and len(self.__plateau.case_atteignable(i, j, self.__joueur)) > 0
        if self.__selection is None or (pion_jouable and (i, j) != self.__selection):
            if pion_jouable:
                self.__selection = (i, j)
                if self.__joueur == 1:
                    self.__jouer_son("selection-orange")
                else:
                    self.__jouer_son("selection-bleu")
                self.__dessiner()
        elif (i, j) == self.__selection:
            # reclic sur le pion sélectionné : on annule la sélection
            self.__selection = None
            self.__dessiner()
        else:
            si, sj = self.__selection
            avant = self.__plateau.compter_pions()
            if self.__plateau.coup_valide(si, sj, i, j, self.__joueur):
                apres = self.__plateau.compter_pions()
                adversaire = 3 - self.__joueur
                if apres[adversaire - 1] < avant[adversaire - 1]:
                    if self.__joueur == 2:
                        self.__jouer_son("capture-bleu")
                    else:
                        self.__jouer_son("je-suis-mort-tk")
                elif max(abs(i - si), abs(j - sj)) == 2:
                    self.__jouer_son("anime-ahh")
                else:
                    self.__jouer_son("uwu")

                self.__joueur = 3 - self.__joueur  # changement de joueur

                if self.__plateau.p_fini():
                    self.__selection = None
                    self.__fin_partie()
                    return
                elif not self.__plateau.coup_possible(self.__joueur):
                    self.__jouer_son("m-e-o-w")
                    messagebox.showinfo("Tour passé", f"Le joueur {self.__joueur} est bloqué, il passe son tour.")
                    self.__joueur = 3 - self.__joueur
                    self.__plateau.passer_tour(self.__joueur)
            else:
                self.__jouer_son("rizz-sound-effect")

            self.__selection = None
            self.__dessiner()

    def __demander_egalite(self):
        self.__selection = None
        if self.__plateau.demander_egalite():
            self.__fin_partie()
        else:
            self.__jouer_son("rizz-sound-effect")
            messagebox.showinfo("Égalité refusée", "L'égalité n'est possible que si la même position est apparue 3 fois.")
            self.__dessiner()

    def __fin_partie(self):
        self.__jouer_son("hub-intro")
        self.__dessiner()
        g = self.__plateau.gagnant()
        if self.__plateau.egalite_confirmer():
            texte = "Égalité par répétition !"
        elif g == 0:
            texte = "Égalité !"
        else:
            texte = f"Le joueur {g} a gagné !"
        messagebox.showinfo("Fin de partie", texte)
        if messagebox.askyesno("Rejouer", "Voulez-vous rejouer ?"):
            self.__plateau.mods(self.__mode)
            self.__joueur = 1
            self.__selection = None
            self.__dessiner()
        else:
            self.__fenetre.destroy()

    def __jouer_son(self, nom, boucle=False):
        if winsound is None:
            return
        dossier = os.path.dirname(os.path.abspath(__file__))
        chemin = os.path.join(dossier, "son", nom + ".wav")
        options = winsound.SND_FILENAME | winsound.SND_ASYNC
        if boucle:
            options = options | winsound.SND_LOOP
        winsound.PlaySound(chemin, options)

    def __arreter_son(self):
        if winsound is None:
            return
        winsound.PlaySound(None, 0)

    def run(self):
        self.__fenetre.mainloop()


if __name__ == "__main__":
    Jeu().run()

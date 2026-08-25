## -*- coding: utf-8 -*-
from random import seed, shuffle
from time import time
from sys import argv
import os
import webbrowser as _wb
from ctypes import windll
from tkinter import *
from tkinter import filedialog as _fd
from tkinter import colorchooser as _clrc
from tkinter import font

# permet de régler les problèmes de flou
windll.shcore.SetProcessDpiAwareness(1)

LOCALAPPDATA = os.getenv('LOCALAPPDATA')

# version
VERSION = 0.3

# importation des ressources
try:
    from sys import _MEIPASS
    ICO1 = _MEIPASS+"\\vocicone_princ.ico"
    ICO2 = _MEIPASS+"\\vocicone_croix.ico"
    ICO3 = _MEIPASS+"\\vocicone_info.ico"
    ICO4 = _MEIPASS+"\\vocicone_ptint.ico"
    AIDE = _MEIPASS+"\\AIDE.html"
except ImportError:
    # _MEIPASS n'existe pas
    ICO1 = "vocicone_princ.ico"
    ICO2 = "vocicone_croix.ico"
    ICO3 = "vocicone_info.ico"
    ICO4 = "vocicone_ptint.ico"
    AIDE = "AIDE.html"

class App():
    # classe principale de l'aplication
    def __init__(self):
        # création des variables
        self.etatactuel = None
        self.fichieractuel = None
        self.fichiersouverts = []
        self.text_focus = None
        
        # ouverture des fichiers utilisateurs
        try:
            try:
                fichier_parametres = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "rt", encoding="utf-8")
                fichier_recents = open(LOCALAPPDATA+"\\app_vocabulaire\\recents.dat", "rt", encoding="utf-8")
                fichier_caracteres = open(LOCALAPPDATA+"\\app_vocabulaire\\caracteres.dat", "rt", encoding="utf-8")
                fichier_commentaires = open(LOCALAPPDATA+"\\app_vocabulaire\\commentaires.dat", "rt", encoding="utf-8")

                try:
                    # chargement des paramètres
                    self.theme, self.couleur3, self.police, self.taillepolice, self.interlgn, self.taillebarrelat = fichier_parametres.read().split(";")
                    if self.theme == "0":
                        self.theme = "Clair"
                    elif self.theme == "1":
                        self.theme = "Sombre"
                    else:
                        raise ValueError
                    if len(self.couleur3) != 7 or self.couleur3[0] != "#":
                        raise ValueError
                    for e in self.couleur3[1:7]:
                        if not e in "1234567890abcdefABCDEF":
                            raise ValueError
                    self.taillepolice = int(self.taillepolice)
                    self.interlgn = float(self.interlgn)
                    self.taillebarrelat = int(self.taillebarrelat)

                    self.liste_recents = fichier_recents.read().split("\n")
                    if len(self.liste_recents) > 10:
                        self.liste_recents = self.liste_recents[0:10]
                    while "" in self.liste_recents:
                        self.liste_recents.remove("")
                        
                    self.liste_caracteres = fichier_caracteres.read().split("\n")
                    while "" in self.liste_caracteres:
                        self.liste_caracteres.remove("")

                    self.commentaires = tuple(fichier_commentaires.read().split("\n"))
                    if len(self.commentaires) > 5:
                        self.commentaires = self.commentaires[0:5]
                    
                except ValueError:
                    self.etatactuel = "erreur donnees"
                    raise ErreurDonnees

            except FileNotFoundError, UnicodeError:
                self.etatactuel = "erreur fichiers"
                raise ErreurDonnees

            finally:
                try:
                    fichier_parametres.close()
                    fichier_recents.close()
                    fichier_caracteres.close()
                    fichier_commentaires.close()
                except NameError:
                    # survient si la variable n'existe pas
                    # càd si le fichier n'a pas été ouvert
                    pass

        except ErreurDonnees:
            # création de nouveaux fichiers
            try:
                os.makedirs(LOCALAPPDATA+"\\app_vocabulaire")
            except FileExistsError:
                # survient si le répertoire existe déjà
                pass
            
            fichier_parametres = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "wt", encoding="utf-8")
            fichier_recents = open(LOCALAPPDATA+"\\app_vocabulaire\\recents.dat", "wt", encoding="utf-8")
            fichier_caracteres = open(LOCALAPPDATA+"\\app_vocabulaire\\caracteres.dat", "wt", encoding="utf-8")
            fichier_commentaires = open(LOCALAPPDATA+"\\app_vocabulaire\\commentaires.dat", "wt", encoding="utf-8")

            # écriture de parametres par défaut
            fichier_parametres.write("0;#A7917B;Segoe UI;10;0.0;20")
            fichier_recents.write("")
            fichier_caracteres.write("ß")
            fichier_commentaires.write("Dommage\nRéessaye\nBien\nSuper\nExcelent")

            fichier_parametres.close()
            fichier_recents.close()
            fichier_caracteres.close()
            fichier_commentaires.close()

            # parametres par défaut
            self.theme = "Clair"
            self.couleur3 = "#A7917B"
            self.police = "Segoe UI"
            self.taillepolice = 10
            self.interlgn = 0.0
            self.taillebarrelat = 20
            self.liste_recents = []
            self.liste_caracteres = ["ß"]
            self.commentaires = ("Dommage", "Réessaye", "Bien", "Super", "Excelent")

        # palette de couleurs
        if self.theme=="Clair":
            self.couleur1 = "#eeeeee"
            self.couleur2 = "#dddddd"
            self.couleurP = "#000000"
        if self.theme=="Sombre":
            self.couleur1 = "#333333"
            self.couleur2 = "#555555"
            self.couleurP = "#eeeeee"
        if luminosite(self.couleur3)>=50:
            self.couleurP2 = "#000000"
        else:
            self.couleurP2 = "#ffffff"

        # création de la fenêtre
        self.fnt = Tk()
        self.fnt.title("Vocabulaire")
        self.fnt.iconbitmap(ICO1)
        self.fnt.minsize(400, 200)
        self.fnt.geometry("800x500")
        self.fnt.state("zoomed")

        # liste des polices disponibles
        self.FONTS = list(font.families())
        for i, e in enumerate(self.FONTS):
            self.FONTS[i] = e.lstrip("@")
        self.FONTS.sort()

        # création de la barre de menu
        self.barremenu = Frame(self.fnt, bd=3)
        self.barremenu.pack(side=TOP, fill=X)
        
        self.menubtn_fichier = Menubutton(self.barremenu, text="Fichier", width=10, bd=0)
        self.menubtn_fichier.grid(row=0, column=0)
        self.menu_fichier = Menu(self.menubtn_fichier, tearoff=0)
        self.menu_fichier.add_command(label="Nouveau", accelerator="Ctrl+N", command=self.nouveau)
        self.menu_fichier.add_command(label="Ouvrir...", accelerator="Ctrl+O", command=self.ouvrir)
        self.menu_fichier.add_cascade(label="Récents")
        self.menu_fichier.add_separator()
        self.menu_fichier.add_command(label="Enregistrer", accelerator="Ctrl+S", command=self.enregistrer)
        self.menu_fichier.add_command(label="Enregistrer sous...", accelerator="Ctrl+Maj+S", command=self.enregistrersous)
        self.menu_fichier.add_separator()
        self.menu_fichier.add_command(label="Fermer", accelerator="Ctrl+W", command=self.fermer)
        self.menu_fichier.add_command(label="Quitter", accelerator="Alt+F4", command=self.destroyProto)
        self.menubtn_fichier.configure(menu=self.menu_fichier)
        
        self.menubtn_edit = Menubutton(self.barremenu, text="Édition", width=10, bd=0)
        self.menubtn_edit.grid(row=0, column=1)
        self.menu_edit = Menu(self.menubtn_edit, tearoff=0)
        self.menu_edit.add_command(label="Annuler", accelerator="Ctrl+Z", command=self.annuler)
        self.menu_edit.add_command(label="Rétablir", accelerator="Ctrl+Y", command=self.retablir)
        self.menu_edit.add_separator()
        self.menu_edit.add_command(label="Copier", accelerator="Ctrl+C", command=self.copier)
        self.menu_edit.add_command(label="Coller", accelerator="Ctrl+V", command=self.coller)
        self.menu_edit.add_command(label="Couper", accelerator="Ctrl+X", command=self.couper)
        self.menu_edit.add_separator()
        self.menu_edit.add_command(label="Inverser les colonnes", command=self.inverser)
        self.menu_edit.add_separator()
        self.menu_edit.add_command(label="Caractères spéciaux")
        self.menubtn_edit.configure(menu=self.menu_edit)

        self.menubtn_tester = Menubutton(self.barremenu, text="Tester", width=10, bd=0)
        self.menubtn_tester.grid(row=0, column=2)
        self.menu_tester = Menu(self.menubtn_tester, tearoff=0)
        self.menu_tester.add_command(label="Test dans l'ordre", accelerator="F5", command=self.testrapide)
        self.menu_tester.add_command(label="Test au hasard", command=self.testhasard)
        self.menu_tester.add_separator()
        self.menu_tester.add_command(label="Test personnalisé", command=self.optionstest)
        self.menubtn_tester.configure(menu=self.menu_tester)

        self.menubtn_affich = Menubutton(self.barremenu, text="Affichage", width=10, bd=0)
        self.menubtn_affich.grid(row=0, column=3)
        self.menu_affich = Menu(self.menubtn_affich, tearoff=0)
        self.menu_affich.add_command(label="Plein écran", accelerator="F11", command=lambda:self.fnt.attributes(fullscreen=True))
        self.menu_affich.add_command(label="Fenêtre", accelerator="Échap", command=lambda:self.fnt.attributes(fullscreen=False))
        self.menu_affich.add_separator()
        self.menu_affich.add_command(label="Agrandir la barre latérale", command=self.barreLatPlus)
        self.menu_affich.add_command(label="Réduire la barre latérale", command=self.barreLatMoins)
        self.menu_affich.add_separator()
        self.menu_affich.add_command(label="Modifier l'interligne...", command=lambda:self.toplevel_rotatif("Modifier l'interligne", "Valeur de l'interligne :", self.modif_interlgn, ICO1))
        self.menubtn_affich.configure(menu=self.menu_affich)

        self.menubtn_options = Menubutton(self.barremenu, text="Aide", width=10, bd=0)
        # le menu s'appelait "options" avant
        # mais le nom a été changé en "aide" sans
        # que le nom de la variable soit modifié
        self.menubtn_options.grid(row=0, column=4)
        self.menu_options = Menu(self.menubtn_options, tearoff=0)
        self.menu_options.add_command(label="Aide", accelerator="F1", command=self.ouvrirAide)
        self.menu_options.add_command(label="À propos...", command=lambda: _wb.open("https://github.com/Timothee-C/Vocabulaire"))
        self.menu_options.add_separator()
        self.menu_options.add_command(label="Versions et mises à jour...", command=lambda: _wb.open("https://github.com/Timothee-C/Vocabulaire/releases"))
        self.menu_options.add_command(label="Voir la dernière version...", command=lambda: _wb.open("https://github.com/Timothee-C/Vocabulaire/releases/latest"))
        self.menu_options.add_separator()
        self.menu_options.add_command(label="Paramètres...", command=self.parametres)
        self.menubtn_options.configure(menu=self.menu_options)

        self.sousMenuRecents()
        self.sousMenuCara()

        # création de la barre latérale
        self.barrelat = Frame(self.fnt, width=100)
        self.barrelat.pack(side=LEFT, fill=Y)
        self.partiehaut = Frame(self.barrelat, width=100)
        
        self.partiebas = Frame(self.barrelat, width=100, height=100)
        self.partiebas.pack(side=BOTTOM, fill=X)
        self.btn_menu = Button(self.partiebas, text="Menu", width=self.taillebarrelat, bd=0, cursor="hand2", command=lambda: self.changement(self.menu))
        self.btn_menu.pack(padx=10, pady=5)
        self.btn_para = Button(self.partiebas, text="Paramètres", width=self.taillebarrelat, bd=0, cursor="hand2", command=self.parametres)
        self.btn_para.pack(padx=10, pady=5)
        self.partiehaut.pack(expand=True, fill=BOTH, padx=5, pady=5)

        # création de l'interface principale
        self.framePrinc = Frame(self.fnt)
        self.framePrinc.pack(side=LEFT, expand=True, fill=BOTH)
                
        #--interface fichier
        self.frameTitres = Frame(self.framePrinc)
        self.strVar1 = StringVar()
        self.strVar2 = StringVar()
        self.entryTitre1 = Entry(self.frameTitres, bd=3, width=1, cursor="xterm", justify=CENTER, textvariable=self.strVar1, exportselection=0)
        self.entryTitre2 = Entry(self.frameTitres, bd=3, width=1, cursor="xterm", justify=CENTER, textvariable=self.strVar2, exportselection=0)
        self.text1 = Text(self.framePrinc, bd=1, width=1, wrap="none", cursor="xterm", undo=True, autoseparators=False, yscrollcommand=self.scrollText1)
        self.text2 = Text(self.framePrinc, bd=1, width=1, wrap="none", cursor="xterm", undo=True, autoseparators=False, yscrollcommand=self.scrollText2)
        
        #--interface parametres et options
        self.labelOP = Label(self.framePrinc, anchor=W)
        
        self.frameOP1 = Frame(self.framePrinc)
        self.labelOP1_1 = Label(self.frameOP1)
        self.menuchoixOP1_1 = MenuChoix(self.frameOP1, 50)
        self.btnOP1_1 = Button(self.frameOP1, bd=0)

        self.frameOP2 = Frame(self.framePrinc)
        self.labelOP2_1 = Label(self.frameOP2)
        self.menuchoixOP2_1 = MenuChoix(self.frameOP2, 50)
        self.btnOP2_1 = Button(self.frameOP2, bd=0)
        
        self.frameOP3 = Frame(self.framePrinc)
        self.frameOP3_1 = Frame(self.frameOP3)
        self.labelOP3_1 = Label(self.frameOP3)
        self.labelOP3_2 = Label(self.frameOP3)
        self.labelOP3_3 = Label(self.frameOP3)
        self.menuchoixOP3_1 = MenuChoix(self.frameOP3_1, 50)
        self.btnOP3_1 = Button(self.frameOP3_1, bd=0)
        self.btnOP3_2 = Button(self.frameOP3_1, bd=0)
        self.btnOP3_3 = Button(self.frameOP3_1, bd=0)
        self.btnOP3_4 = Button(self.frameOP3, bd=0)
        self.spinboxOP3_1 = Spinbox(self.frameOP3_1, bd=0, state="readonly", cursor="arrow", width=20, justify=CENTER)
        self.spinboxOP3_2 = Spinbox(self.frameOP3_1, bd=0, state="readonly", cursor="arrow", width=20, justify=CENTER)
        self.listboxOP3_1 = Listbox(self.frameOP3, height=6, width=5, selectmode="single", activestyle="none", bd=2, exportselection=0, highlightthickness=0)
        
        self.frameOP4 = Frame(self.framePrinc)
        self.btnOP4_1 = Button(self.frameOP4, command=self.commandOptions4_1, relief="sunken", width=3)
        self.labelOP4_1 = Label(self.frameOP4)
        
        self.frameOP5 = Frame(self.framePrinc)
        self.btnOP5_1 = Button(self.frameOP5, bd=0, width=20)

        #--interface test
        self.labelTest = Label(self.framePrinc, anchor=W)
        self.labelQues = Label(self.framePrinc, height=5)
        self.entryRep = Entry(self.framePrinc, bd=3, width=30, cursor="xterm", justify=CENTER)
        self.btnRep = Button(self.framePrinc, width=20, cursor="hand2", bd=0)
        self.barreProg = BarreProg(self.framePrinc)

        # raccourcis clavier
        self.fnt.bind("<Control-KeyRelease-n>", self.nouveau)
        self.fnt.bind("<Control-KeyRelease-N>", self.nouveau)
        self.fnt.bind("<Control-KeyPress-o>", self.ouvrir)
        self.fnt.bind("<Control-KeyPress-O>", self.ouvrir)
        self.fnt.bind("<Control-KeyPress-s>", self.enregistrer)
        self.fnt.bind("<Lock-Control-KeyPress-S>", self.enregistrer)
        self.fnt.bind("<Shift-Control-KeyPress-S>", self.enregistrersous)
        self.fnt.bind("<Lock-Shift-Control-KeyPress-s>", self.enregistrersous)
        self.fnt.bind("<Control-KeyRelease-w>", self.fermer)
        self.fnt.bind("<Control-KeyRelease-W>", self.fermer)

        self.fnt.bind("<KeyPress-F5>",  self.testrapide)

        self.fnt.bind("<KeyPress-F11>", lambda x:self.fnt.attributes(fullscreen=True))
        self.fnt.bind("<KeyPress-Escape>", lambda x:self.fnt.attributes(fullscreen=False))

        self.fnt.bind("<KeyPress-F1>", self.ouvrirAide)
        # autres gestions d'evenements
        self.partiehaut.bind("<Configure>", self.actualiser_barreLat)

        self.text1.bind("<<Modified>>", self.actualiserText1)
        self.text2.bind("<<Modified>>", self.actualiserText2)
        self.strVar1.trace_add("write", self.actualiserTitre1)
        self.strVar2.trace_add("write", self.actualiserTitre2)

        for x in (self.entryTitre1, self.entryTitre2, self.text1, self.text2, self.entryRep):
            x.bind("<FocusIn>", lambda evt, w=x:self.maj_text_focus_in(w))
            x.bind("<FocusOut>", self.maj_text_focus_out)

        self.entryRep.bind("<KeyRelease-Return>", self.testSuivant)
        
        self.fnt.protocol("WM_DELETE_WINDOW", self.destroyProto)

        self.style()
        
        if self.etatactuel == "erreur fichiers":
            self.toplevel_info("Bienvenue", "Aucune donnée d'utilisateur trouvée, de nouvelles ont été créées.", ICO3)
        if self.etatactuel == "erreur donnees":
            self.toplevel_info("Bienvenue", "Les données utilisateur sont corrompues ou illisibles, de nouvelles ont été créées.", ICO3)
        
        self.menu()

        if len(argv) > 1:
            for arg in argv[1:len(argv)]:
                self.ouvrirFichier(arg)
        
        self.fnt.mainloop()

    # définition des sous menus
    def sousMenuRecents(self):
        sous_menu = Menu(self.menu_fichier, tearoff=0,
                         background=self.couleur1, activebackground=self.couleur3,
                         font=(self.police, self.taillepolice-1), foreground=self.couleurP, activeforeground=self.couleurP2)
        for x in self.liste_recents:
            sous_menu.add_command(label=x, command=lambda arg=x:self.ouvrirFichier(arg))
        self.menu_fichier.delete(2)
        self.menu_fichier.insert_cascade(2, label="Récents", menu=sous_menu)

    def sousMenuCara(self):
        sous_menu = Menu(self.menu_fichier, tearoff=0,
                         background=self.couleur1, activebackground=self.couleur3,
                         font=(self.police, self.taillepolice-1), foreground=self.couleurP, activeforeground=self.couleurP2)
        for y, x in enumerate(self.liste_caracteres, start=1):
            if y < 10:
                sous_menu.add_command(label=x, accelerator=f"Alt+{y}", command=lambda arg=x:self.caractere(arg))
                self.fnt.bind(f"<Alt-KeyPress-{y}>", lambda evt, arg=x:self.caractere(arg))
            elif y == 10:
                sous_menu.add_command(label=x, accelerator="Alt+0", command=lambda arg=x:self.caractere(arg))
                self.fnt.bind("<Alt-KeyPress-0>", lambda evt, arg=x:self.caractere(arg))
            else:
                sous_menu.add_command(label=x, command=lambda arg=x:self.caractere(x))
            self.menu_edit.delete(9)
            self.menu_edit.insert_cascade(9, label="Caractères spéciaux", menu=sous_menu)

    def listeOptions1(self):
        gauche = self.fichieractuel.modifs[0]
        droite = self.fichieractuel.modifs[1]
        try:
            while gauche[0] == " ":
                gauche = gauche[1:len(gauche)]
            while gauche[-1] == " ":
                gauche = gauche[0:-1]
        except IndexError: pass # survient si la chaine est vide
        try:
            while droite[0] == " ":
                droite = droite[1:len(droite)]
            while droite[-1] == " ":
                droite = droite[0:-1]
        except IndexError: pass
        if gauche == "":
            gauche = "Colonne de gauche"
        if droite == "":
            droite = "Colonne de droite"
        return (gauche, droite)

    def style(self):
        # définit les options
        # graphiques des widgets
        
        self.fnt.configure(bg=self.couleur1)

        # barre de menu
        self.barremenu.configure(bg=self.couleur3)
        
        for w in (self.menubtn_fichier, self.menubtn_edit, self.menubtn_tester, self.menubtn_affich, self.menubtn_options):
            w.configure(background=self.couleur1, activebackground=self.couleur2,
                        font=(self.police, self.taillepolice), foreground=self.couleurP, activeforeground=self.couleurP)
        
        for w in (self.menu_fichier, self.menu_edit, self.menu_tester, self.menu_affich, self.menu_options):
            w.configure(background=self.couleur1, activebackground=self.couleur3,
                        font=(self.police, self.taillepolice-1), foreground=self.couleurP, activeforeground=self.couleurP2)

        # barre latérale
        self.barrelat.configure(bg=self.couleur2)
        self.partiehaut.configure(bg=self.couleur2)
        self.partiebas.configure(bg=self.couleur3)
        
        for w in (self.btn_menu, self.btn_para):
            w.configure(background=self.couleur1, activebackground=self.couleur2,
                        font=(self.police, self.taillepolice), foreground=self.couleurP, activeforeground=self.couleurP)
        
        for f in self.fichiersouverts:
            f.style_btn(self.couleur1, self.couleur3, self.couleurP, self.couleurP2, self.police, self.taillepolice)

        # interface principale
        self.framePrinc.configure(bg=self.couleur1)
        
        # - éditeur
        for w in (self.text1, self.text2, self.entryTitre1, self.entryTitre2, self.entryRep):
            w.configure(background=self.couleur1, selectbackground=self.couleur3,
                        font=(self.police, int(1.5*self.taillepolice)), foreground=self.couleurP, insertbackground=self.couleurP, selectforeground=self.couleurP2)
        
        self.entryRep.configure(bg=self.couleur2, disabledbackground=self.couleur2, disabledforegroun="#ff2020")
        self.text1.configure(spacing3=self.interlgn)
        self.text2.configure(spacing3=self.interlgn)
        self.entryTitre1.configure(font=(self.police, 2*self.taillepolice))
        self.entryTitre2.configure(font=(self.police, 2*self.taillepolice))

        # - options et paramètres
        self.labelOP.configure(bg=self.couleur1, fg=self.couleurP, font=(self.police, 2*self.taillepolice))

        for w in (self.frameOP1, self.frameOP2, self.frameOP3, self.frameOP3_1, self.frameOP4):
            w.configure(bg=self.couleur2)
        
        for w in (self.labelOP1_1, self.labelOP2_1, self.labelOP3_1, self.labelOP3_2, self.labelOP3_3, self.labelOP4_1):
            w.configure(bg=self.couleur2, fg=self.couleurP, font=(self.police, int(1.5*self.taillepolice)))
        
        for w in (self.menuchoixOP1_1, self.menuchoixOP2_1, self.menuchoixOP3_1, self.btnOP1_1, self.btnOP2_1, self.btnOP3_1, self.btnOP3_2, self.btnOP3_3, self.btnOP3_4, self.btnOP4_1):
            w.configure(background=self.couleur1, activebackground=self.couleur1,
                        font=(self.police, int(1.2*self.taillepolice)), foreground=self.couleurP, activeforeground=self.couleurP, disabledforeground=self.couleur2)

        for w in (self.menuchoixOP1_1.menu, self.menuchoixOP2_1.menu, self.menuchoixOP3_1.menu):
            w.configure(background=self.couleur1, activebackground=self.couleur3,
                        font=(self.police, int(1.2*self.taillepolice)), foreground=self.couleurP, activeforeground=self.couleurP2)

        for w in (self.spinboxOP3_1, self.spinboxOP3_2):
            w.configure(background=self.couleur1, activebackground=self.couleur1, readonlybackground=self.couleur1, selectbackground=self.couleur3,
                        font=(self.police, int(1.2*self.taillepolice)), foreground=self.couleurP, selectforeground=self.couleurP2,
                        highlightthickness=0, buttonbackground=self.couleur1)

        self.listboxOP3_1.configure(bg=self.couleur1, selectbackground=self.couleur3,
                                    fg=self.couleurP, selectforeground=self.couleurP2, font=(self.police, self.taillepolice*2))
        self.btnOP4_1.configure(font=("andika", int(0.7*self.taillepolice)), foreground=self.couleurP2, activeforeground=self.couleurP2)
        self.frameOP5.configure(bg=self.couleur3)
        self.btnOP5_1.configure(bg=self.couleur1, activebackground=self.couleur2,
                                   fg=self.couleurP, activeforeground=self.couleurP, font=(self.police, self.taillepolice))

        # - les tests
        self.labelTest.configure(bg=self.couleur1, fg=self.couleurP, font=(self.police, int(1.5*self.taillepolice)))
        self.labelQues.configure(bg=self.couleur1, fg=self.couleurP, font=(self.police, 2*self.taillepolice))
        self.btnRep.configure(bg=self.couleur2, activebackground=self.couleur3,
                              fg=self.couleurP, activeforeground=self.couleurP2, font=(self.police, self.taillepolice))
        self.barreProg.configure(bg=self.couleur2)
        self.barreProg.couleur(self.couleur3, self.couleurP)

    # fonctions du menu
    def nouveau(self, event=None):
        def f():
            fichier = Fichier(self, None, "Nouvelle fiche")
            fichier.charger()
            fichier.style_btn(self.couleur1, self.couleur3, self.couleurP, self.couleurP2, self.police, self.taillepolice)
            self.afficherFichier(fichier)
        self.changement(f)
    
    def ouvrir(self, event=None):
        def f():
            cheminouverture = _fd.askopenfilename(title="Ouvrir un fichier",
                                                  filetypes=(("Fiches de vocabulaire", "*.fvoc"), ("Tous les fichiers", "*.*")))
            if cheminouverture != "":
                self.ouvrirFichier(cheminouverture)
        self.changement(f)

    def enregistrer(self, event=None):
        if self.etatactuel == "edit":
            if self.fichieractuel.chemin == None:
                self.enregistrersous()
            elif "§§§" in self.fichieractuel.modifs[0] or "§§§" in self.fichieractuel.modifs[1] or "§§§" in self.fichieractuel.modifs[2] or "§§§" in self.fichieractuel.modifs[3]:
                self.toplevel_info("Enregistrement impossible", "Impossible d'enregistrer avec \" §§§ \" : Cela risque de corrompre le fichier.", ICO3)
            else:
                self.fichieractuel.enregistrer()

    def enregistrersous(self, event=None):
        if self.etatactuel == "edit":
            if "§§§" in self.fichieractuel.modifs[0] or "§§§" in self.fichieractuel.modifs[1] or "§§§" in self.fichieractuel.modifs[2] or "§§§" in self.fichieractuel.modifs[3]:
                self.toplevel_info("Enregistrement impossible", "Impossible d'enregistrer avec \" §§§ \" : Cela risque de corrompre le fichier.", ICO3)
            else:
                cheminsauve = _fd.asksaveasfilename(title="Enregistrer sous", initialfile=self.fichieractuel.nom+".fvoc", defaultextension=".fvoc")
                if cheminsauve != "":
                    self.fichieractuel.chemin = cheminsauve
                    self.fichieractuel.nom = cheminsauve.split("/")[-1].split(".")[0]
                    self.fichieractuel.enregistrer()

    def fermer(self, event=None):
        if self.etatactuel == "edit":
            def f():
                i = self.fichiersouverts.index(self.fichieractuel)
                self.fichieractuel.fermer()
                self.actualiser_barreLat()
                if self.fichiersouverts != []:
                    if i >= len(self.fichiersouverts):
                        self.afficherFichier(self.fichiersouverts[-1])
                    else:
                        self.afficherFichier(self.fichiersouverts[i])
                else:
                    self.menu()
            if not self.fichieractuel.sauve():
                self.toplevel_confirm("Fermer", f"Fermer le fichier {self.fichieractuel.nom} sans le sauvergarder ?", f, ICO4)
            else:
                f()

    def annuler(self):
        try:
            self.text_focus.edit_undo()
        except AttributeError, TclError:
            # AttributeError levée si text_focus est None ou
            # un des deux widgets Entry
            # _tkinter.TclError levée si il n'y a rien à annuler
            pass
    def retablir(self):
        try:
            self.text_focus.edit_redo()
        except AttributeError, TclError:
            # idem
            pass

    def copier(self):
        if type(self.text_focus) == Text:
            try:
                t = self.text_focus.get("sel.first", "sel.last")
                self.fnt.clipboard_clear()
                self.fnt.clipboard_append(t)
            except TclError:
                # survient si aucune sélection
                pass
        if type(self.text_focus) == Entry:
            if self.text_focus.select_present():
                self.fnt.clipboard_clear()
                tpl = (self.text_focus.index("anchor"), self.text_focus.index("insert"))
                self.fnt.clipboard_append(self.text_focus.get()[min(tpl):max(tpl)])
    def coller(self):
        if not self.text_focus == None:
            self.text_focus.insert("insert", self.fnt.clipboard_get())
    def couper(self):
        if type(self.text_focus) == Text:
            try:
                t = self.text_focus.get("sel.first", "sel.last")
                self.text_focus.delete("sel.first", "sel.last")
                self.fnt.clipboard_clear()
                self.fnt.clipboard_append(t)
            except TclError:
                # survient si aucune sélection
                pass
        if type(self.text_focus) == Entry:
            if self.text_focus.select_present():
                self.fnt.clipboard_clear()
                tpl = (self.text_focus.index("anchor"), self.text_focus.index("insert"))
                self.fnt.clipboard_append(self.text_focus.get()[min(tpl):max(tpl)])
                self.text_focus.delete("anchor", "insert")
    
    def inverser(self):
        if self.etatactuel == "edit":
            x1 = self.entryTitre1.get()
            x2 = self.entryTitre2.get()
            x3 = self.text1.get(0.0, "end")
            x4 = self.text2.get(0.0, "end")

            self.strVar1.set(x2)
            self.strVar2.set(x1)

            self.text1.delete(0.0, "end")
            self.text2.delete(0.0, "end")
            self.text1.insert(0.0, x4)
            self.text2.insert(0.0, x3)

    def caractere(self, x):
        if not self.text_focus == None:
            self.text_focus.insert("insert", x)

    # change la largeur de la barre latérale
    def barreLatPlus(self):
        if self.taillebarrelat < 50:
            self.taillebarrelat += 5
        self.actu_barreLat()
        self.sauvegarder_barreLat()
    def barreLatMoins(self):
        if self.taillebarrelat > 10:
            self.taillebarrelat -= 5
        self.actu_barreLat()
        self.sauvegarder_barreLat()

    def actu_barreLat(self):
        self.btn_menu.configure(width=self.taillebarrelat)
        self.btn_para.configure(width=self.taillebarrelat)
        for x in self.partiehaut.winfo_children():
            x.configure(width=self.taillebarrelat)
    def sauvegarder_barreLat(self):
        fichier = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "rt", encoding="utf-8")
        cont = fichier.read()
        fichier.close()
        fichier = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "wt", encoding="utf-8")
        fichier.write(cont[0:len(cont)-2] + str(self.taillebarrelat))
        fichier.close()

    def modif_interlgn(self, arg):
        self.interlgn = arg
        self.text1.configure(spacing3=self.interlgn)
        self.text2.configure(spacing3=self.interlgn)
        fichier_parametres = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "wt", encoding="utf-8")
        if self.theme == "Clair":
            t = "0"
        elif self.theme == "Sombre":
            t = "1"
        fichier_parametres.write(t+";"+self.couleur3+";"+self.police+";"+str(self.taillepolice)+";"+str(self.interlgn)+";"+str(self.taillebarrelat))
        fichier_parametres.close()
    #======

    def ouvrirFichier(self, chemin):
        fichier = Fichier(self, chemin)
        try:
            fichier.charger()
            fichier.style_btn(self.couleur1, self.couleur3, self.couleurP, self.couleurP2, self.police, self.taillepolice)
            self.afficherFichier(fichier)

            if chemin in self.liste_recents:
                self.liste_recents.remove(chemin)
            self.liste_recents.insert(0, chemin)
            if len(self.liste_recents) > 10:
                self.liste_recents = self.liste_recents[0:10]
            fichier_recents = open(LOCALAPPDATA+"\\app_vocabulaire\\recents.dat", "wt", encoding="utf-8")
            c = ""
            for x in self.liste_recents:
                c = c + x + "\n"
            fichier_recents.write(c)
            fichier_recents.close()
            self.sousMenuRecents()
        except FileNotFoundError:
            self.toplevel_info("Fichier introuvable", f"\"{fichier.chemin}\" Ce fichier n'existe pas", ICO2)
            fichier.fermer()
        except UnicodeError, ErreurFichierInc:
            self.toplevel_info("Fichier incompatible", f"Echec de l'ouverture du fichier {fichier.chemin} : fichier incompatible", ICO2)
            fichier.fermer()
        except ErreurFichierIlisible:
            self.toplevel_info("Ouverture impossible", f"Echec de l'ouverture du fichier {fichier.chemin} : le fichier est ilisible ou corrompu", ICO2)
            fichier.fermer()
    
    def ouvrirAide(self, event=None):
        # guide d'aide du logiciel
        os.startfile(AIDE)

    def destroyProto(self, event=None):
        # fermeture du logiciel
        def test_sauvegarde():
            liste = []
            for f in self.fichiersouverts:
                if not f.sauve():
                    liste.append(f.nom)
            if len(liste) == 0:
                self.fnt.destroy()
            elif len(liste) == 1:
                self.toplevel_confirm("Fichier non enregistré", f"Le fichier\n{liste[0]}\nn'a pas été enregistré.\nQuitter sans enregistrer ?", self.fnt.destroy, ICO4)
            else:
                self.toplevel_confirm("Fichiers non enregistrés", "Plusieurs fichiers n'ont pas été enregistrés.\nQuitter sans enregistrer ?", self.fnt.destroy, ICO4)
        if self.etatactuel == "test":
            self.toplevel_confirm("Quitter le test ?", "Quitter le test en cours ?\nLa progression sera perdue.", test_sauvegarde, ICO4)
        elif self.etatactuel == "parametres perso" and not self.parametres_perso_sauve():
            self.toplevel_confirm("Modifications non enregistrées", "Des modifications non enregistrées ont été apportées aux paramètres.\nQuitter sans enregistrer ?", test_sauvegarde, ICO3)
        else:
            test_sauvegarde()

    # fonctions pour la synchronisation
    # des deux widgets Text
    def scrollText1(self, *args):
        self.text2.yview("moveto", float(args[0]) *self.calculCoefs()[0])
    def scrollText2(self, *args):
        self.text1.yview("moveto", float(args[0]) *self.calculCoefs()[1])

    def calculCoefs(self):
        # revoie deux coefs pour la synchronisation des
        # widgets Text
        nblignes1 = len(self.text1.get(0.0, "end").splitlines())
        nblignes2 = len(self.text2.get(0.0, "end").splitlines())
        coef1 = nblignes1 / nblignes2
        coef2 = nblignes2 / nblignes1
        return coef1, coef2

    def maj_text_focus_in(self, w):
        self.text_focus = w
    def maj_text_focus_out(self, evt):
        self.text_focus = None

    def actualiser_barreLat(self, event=None):
        # pack et éventuel redimensionnement
        # des widgets de la barre latérale
        if self.fichiersouverts != []:
            for w in self.partiehaut.winfo_children():
                w.pack_forget()
            place = self.partiehaut.winfo_height() - len(self.fichiersouverts)* self.fichiersouverts[0].btn.winfo_height()
            pad = max(1, min(5, place // (len(self.fichiersouverts)*2)))
            for e in self.fichiersouverts:
                e.btn.pack(padx=pad, pady=pad, fill=X)

    # fonctions d'actualisation des widgets Text
    def actualiserText1(self, event=None):
        if self.text1.edit_modified() == 1:
            self.fichieractuel.modifs[2] = self.text1.get(0.0, "end")[0:len(self.text1.get(0.0, "end"))-1]
            self.text1.edit_separator()
            self.text1.edit_modified(False)
            self.fichieractuel.evidence()
    def actualiserText2(self, event=None):
        if self.text2.edit_modified() == 1:
            self.fichieractuel.modifs[3] = self.text2.get(0.0, "end")[0:len(self.text2.get(0.0, "end"))-1]
            self.text2.edit_separator()
            self.text2.edit_modified(False)
            self.fichieractuel.evidence()

    # fonctions d'actualisation des widgets Entry
    def actualiserTitre1(self, *args):
        self.fichieractuel.modifs[0] = self.entryTitre1.get()
        self.fichieractuel.evidence()
    def actualiserTitre2(self, *args):
        self.fichieractuel.modifs[1] = self.entryTitre2.get()
        self.fichieractuel.evidence()

    def vider(self):
        self.fnt.focus_set()
        for x in self.fichiersouverts:
            x.btn.configure(state="normal", bg=self.couleur1)
        def vider_widget(w):
            for c in w.winfo_children():
                if c.winfo_children() != ():
                    vider_widget(c)
                c.pack_forget()
        vider_widget(self.framePrinc)
        self.btnOP2_1.configure(background=self.couleur1, activebackground=self.couleur1, foreground=self.couleurP, activeforeground=self.couleurP)
        self.btnOP3_1.configure(state="normal")
        self.btnOP3_2.configure(state="normal")

    def changement(self, fonction):
        if self.etatactuel == "test":
            self.toplevel_confirm("Quitter le test ?", "Quitter le test en cours ?\nLa progression sera perdue.", fonction, ICO4)
        elif self.etatactuel == "parametres perso" and not self.parametres_perso_sauve():
            self.toplevel_confirm("Modifications non enregistrées", "Des modifications non enregistrées ont été apportées aux paramètres.\nQuitter sans enregistrer ?", fonction, ICO3)
        else:
            fonction()

    def afficherFichier(self, fichier):
        self.vider()
        self.etatactuel = "edit"
        self.fichieractuel = fichier
        self.fnt.title("Vocabulaire - Editeur: "+fichier.btn["text"])
        
        fichier.btn.configure(state="disabled", bg=self.couleur3)
        self.frameTitres.pack(side=TOP, fill=X)
        self.entryTitre1.pack(side=LEFT, expand=True, fill=X)
        self.entryTitre2.pack(side=LEFT, expand=True, fill=X)
        self.text1.pack(side=LEFT, expand=True, fill=BOTH)
        self.text2.pack(side=LEFT, expand=True, fill=BOTH)

        for i, e in enumerate((self.text1, self.text2)):
            e.delete(0.0, "end")
            e.insert(0.0, fichier.modifs[i+2])
        self.strVar1.set(fichier.modifs[0])
        self.strVar2.set(fichier.modifs[1])

        self.text1.edit_reset()
        self.text2.edit_reset()

    def menu(self):
        if self.etatactuel != "menu":
            self.vider()
            self.etatactuel = "menu"
            self.fichieractuel = None
            self.fnt.title("Vocabulaire - Menu")

    # toutes les fonctions relatives aux paramètres
    def parametres(self):
        def f():
            self.vider()
            self.etatactuel = "parametres"
            self.fichieractuel = None
            self.fnt.title("Vocabulaire - Paramètres")

            self.labelOP.configure(text="Paramètres")
            self.labelOP.pack(padx=20, pady=20, fill=X)

            self.frameOP1.pack(padx=10, pady=5, fill=X)
            self.btnOP1_1.configure(text="Personnalisation", command=self.personnalisation, width=20)
            self.btnOP1_1.pack(padx=10, pady=10, side=LEFT)

            self.frameOP2.pack(padx=10, pady=5, fill=X)
            self.btnOP2_1.configure(text="Caractères spéciaux", command=self.caracteres_spe, width=20)
            self.btnOP2_1.pack(padx=10, pady=10, side=LEFT)

            self.frameOP3.pack(padx=10, pady=5, fill=X)
            self.btnOP3_4.configure(text="Stockage des données", command=self.stockage_donnees, width=20)
            self.btnOP3_4.pack(padx=10, pady=10, side=LEFT)
            
        self.changement(f)

    def personnalisation(self):
        self.vider()
        self.etatactuel = "parametres perso"
        self.labelOP.configure(text="Paramètres > Personnalisation")
        self.labelOP.pack(padx=20, pady=20, fill=X)

        self.frameOP1.pack(padx=10, pady=5, fill=X)
        self.labelOP1_1.configure(text="Thème :")
        self.labelOP1_1.pack(padx=10, pady=10, side=LEFT)
        self.menuchoixOP1_1.config_menu("Clair", "Sombre")
        if self.theme == "Sombre":
            self.menuchoixOP1_1.set(1)
        self.menuchoixOP1_1.pack(padx=15, side=RIGHT)

        self.frameOP2.pack(padx=10, pady=5, fill=X)
        self.labelOP2_1.configure(text="Couleur d'accentuation :")
        self.labelOP2_1.pack(padx=10, side=LEFT)
        self.btnOP2_1.configure(bg=self.couleur3, activebackground=self.couleur3, fg=self.couleurP2, activeforeground=self.couleurP2,
                                text=self.couleur3, command=self.commandPer2_1)
        self.btnOP2_1.pack(padx=15, pady=20, side=RIGHT)

        self.frameOP3.pack(padx=10, pady=5, fill=X)
        self.frameOP3_1.pack(side=RIGHT)
        self.labelOP3_1.configure(text="Police du texte :", anchor=W)
        self.labelOP3_2.configure(text="Taille de la police :", anchor=W)
        self.labelOP3_3.configure(text="Taille de l'interligne :", anchor=W)
        self.labelOP3_1.pack(padx=10, pady=10, fill=X)
        self.labelOP3_2.pack(padx=10, pady=10, fill=X)
        self.labelOP3_3.pack(padx=10, pady=10, fill=X)
        self.btnOP3_1.configure(text=self.police, command=self.commandPer3_1, width=30)
        self.btnOP3_1.pack(padx=50, pady=10)
        self.spinboxOP3_1.configure(from_=5, to=20, increment=1, state="normal")
        self.spinboxOP3_2.configure(from_=0.0, to=30.0, increment=0.5, state="normal")
        self.spinboxOP3_1.delete(0, "end")
        self.spinboxOP3_2.delete(0, "end")
        self.spinboxOP3_1.insert(0, str(self.taillepolice))
        self.spinboxOP3_2.insert(0, str(self.interlgn))
        self.spinboxOP3_1.configure(state="readonly")
        self.spinboxOP3_2.configure(state="readonly")
        self.spinboxOP3_1.pack(pady=10)
        self.spinboxOP3_2.pack(pady=10)

        self.frameOP5.pack(side=BOTTOM, fill=X)
        self.btnOP5_1.configure(text="Enregistrer", command=self.commandPer5_1)
        self.btnOP5_1.pack(pady=10)

    def commandPer2_1(self):
        clr = _clrc.askcolor(color=self.btnOP2_1['bg'])[1]
        if clr != None:
            if luminosite(clr)>=50:
                clr2 = "#000000"
            else:
                clr2 = "#ffffff"
            self.btnOP2_1.configure(bg=clr, activebackground=clr, fg=clr2, activeforeground=clr2, text=clr)

    def commandPer3_1(self):
        self.toplevel_choix(titre="Police de texte", texte="Choisir une nouvelle police", fonction=self.retourPer3_1, choix=tuple(self.FONTS), icone=ICO1)
    def retourPer3_1(self, arg):
        arg = self.FONTS[arg]
        self.btnOP3_1.configure(text=arg)

    def commandPer5_1(self):
        self.theme = self.menuchoixOP1_1.get()
        self.couleur3 = self.btnOP2_1["text"]
        self.police = self.btnOP3_1["text"]
        self.taillepolice = int(self.spinboxOP3_1.get())
        self.interlgn = float(self.spinboxOP3_2.get())
        fichier_parametres = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "wt", encoding="utf-8")
        fichier_parametres.write(str(self.theme)+";"+self.couleur3+";"+self.police+";"+str(self.taillepolice)+";"+str(self.interlgn)+";"+str(self.taillebarrelat))
        fichier_parametres.close()
        if self.theme == 0:
            self.theme = "Clair"
            self.couleur1 = "#eeeeee"
            self.couleur2 = "#dddddd"
            self.couleurP = "#000000"
        elif self.theme == 1:
            self.theme = "Sombre"
            self.couleur1 = "#333333"
            self.couleur2 = "#555555"
            self.couleurP = "#eeeeee"
        if luminosite(self.couleur3)>=50:
            self.couleurP2 = "#000000"
        else:
            self.couleurP2 = "#ffffff"
        self.style()
        self.sousMenuRecents()
        self.sousMenuCara()
        self.btnOP2_1.configure(bg=self.couleur3, activebackground=self.couleur3, fg=self.couleurP2, activeforeground=self.couleurP2,
                                text=self.couleur3, command=self.commandPer2_1)
        self.toplevel_info("Paramètres sauvegardés", "Les paramètres ont été sauvegardés !", ICO3)

    def parametres_perso_sauve(self):
        if self.menuchoixOP1_1.get() == 0 and self.theme == "Sombre":
            return False
        if self.menuchoixOP1_1.get() == 1 and self.theme == "Clair":
            return False
        if self.btnOP2_1["text"] != self.couleur3:
            return False
        if self.btnOP3_1["text"] != self.police:
            return False
        if int(self.spinboxOP3_1.get()) != self.taillepolice:
            return False
        if float(self.spinboxOP3_2.get()) != self.interlgn:
            return False
        return True

    def caracteres_spe(self):
        self.vider()
        self.etatactuel = "parametres cara"
        self.labelOP.configure(text="Paramètres > Caractères spéciaux")
        self.labelOP.pack(padx=20, pady=20, fill=X)

        self.frameOP1.pack(padx=10, pady=5, fill=X)
        self.labelOP1_1.configure(text="Vous pouvez créer ici des raccourcis vers des caractères spéciaux pour y accéder facilement depuis le menu Édition. Utilisez cette option pour simplifier la rédaction dans des langues étrangères !", wraplength=1000)
        self.labelOP1_1.pack(padx=10, pady=10, fill=X)

        self.frameOP3.pack(padx=10, pady=5, fill=X)
        self.listboxOP3_1.delete(0, "end")
        self.listboxOP3_1.insert("end", *self.liste_caracteres)
        self.listboxOP3_1.pack(padx=30, pady=15, side=LEFT, fill=X, expand=True)
        self.frameOP3_1.pack(padx=10, pady=5, side=RIGHT)
        self.btnOP3_1.configure(text="Ajouter", command=self.commandCara3_1, width=30)
        self.btnOP3_1.pack(pady=5)
        self.btnOP3_2.configure(text="Supprimer", command=self.commandCara3_2, width=30)
        self.btnOP3_2.pack(pady=5)
        self.btnOP3_3.configure(text="Déplacer >", command=self.commandCara3_3, width=30)
        self.btnOP3_3.pack(pady=5)

    def commandCara3_1(self):
        if self.btnOP3_1["text"] == "Ajouter":
            self.toplevel_entree("Nouveau caractère", "Ajouter un caractère", self.retourCara3_1, ICO1)
        elif self.btnOP3_1["text"] == "Vers le haut":
            if self.listboxOP3_1.curselection() != ():
                i = self.listboxOP3_1.curselection()[0]
                if i != 0:
                    self.liste_caracteres.insert(i-1, self.liste_caracteres.pop(i))
                    self.listboxOP3_1.delete(0, "end")
                    self.listboxOP3_1.insert("end", *self.liste_caracteres)
                    self.listboxOP3_1.selection_set(i-1)
                    self.listboxOP3_1.see(i-1)
                    self.enregistrerCara()
    def retourCara3_1(self, arg):
        self.liste_caracteres.append(arg)
        self.listboxOP3_1.insert("end", arg)
        self.listboxOP3_1.selection_clear(0, "end")
        self.listboxOP3_1.selection_set("end")
        self.listboxOP3_1.see("end")
        self.enregistrerCara()

    def commandCara3_2(self):
        if self.btnOP3_2["text"] == "Supprimer":
            if self.listboxOP3_1.curselection() != ():
                i = self.listboxOP3_1.curselection()[0]
                self.liste_caracteres.pop(i)
                self.listboxOP3_1.delete(i)
                self.listboxOP3_1.selection_clear(0, "end")
                self.enregistrerCara()
        elif self.btnOP3_2["text"] == "Vers le bas":
            if self.listboxOP3_1.curselection() != ():
                i = self.listboxOP3_1.curselection()[0]
                if i != len(self.liste_caracteres)-1:
                    self.liste_caracteres.insert(i+1, self.liste_caracteres.pop(i))
                    self.listboxOP3_1.delete(0, "end")
                    self.listboxOP3_1.insert("end", *self.liste_caracteres)
                    self.listboxOP3_1.selection_set(i+1)
                    self.listboxOP3_1.see(i+1)
                    self.enregistrerCara()

    def commandCara3_3(self):
        if self.btnOP3_3["text"] == "Déplacer >":
            if self.listboxOP3_1.curselection() != ():
                self.btnOP3_1.configure(text="Vers le haut")
                self.btnOP3_2.configure(text="Vers le bas")
                self.btnOP3_3.configure(text="< Retour")
        elif self.btnOP3_3["text"] == "< Retour":
            self.btnOP3_1.configure(text="Ajouter")
            self.btnOP3_2.configure(text="Supprimer")
            self.btnOP3_3.configure(text="Déplacer >")

    def enregistrerCara(self):
        c = ""
        for x in self.liste_caracteres:
            c = c + x + "\n"
        f = open(LOCALAPPDATA+"\\app_vocabulaire\\caracteres.dat", "wt", encoding="utf-8")
        f.write(c)
        f.close()
        self.sousMenuCara()

    def stockage_donnees(self):
        self.vider()
        self.etatactuel = "parametres donnees"
        self.labelOP.configure(text="Paramètres > Stockage des données")
        self.labelOP.pack(padx=20, pady=20, fill=X)

        self.frameOP1.pack(padx=10, pady=5, fill=X)
        self.labelOP1_1.configure(text="Effacer toutes les données utilisateur dans ce PC.\nUtile pour la désinstallation du logiciel.")
        self.labelOP1_1.pack(padx=10, pady=10, side=LEFT)
        self.btnOP1_1.configure(text="Effacer les données", command=lambda: self.toplevel_confirm("Suppression des données", "Voulez vous supprimer toutes les données du logiciel ?\nVous allez quitter le logiciel.", self.commandDon1_1, ICO4), width=30)
        self.btnOP1_1.pack(padx=20, side=RIGHT)

        self.frameOP2.pack(padx=10, pady=5, fill=X)
        self.labelOP2_1.configure(text="Réinitialiser les données utilisateur\nvers les paramètres par défaut.")
        self.labelOP2_1.pack(padx=10, pady=10, side=LEFT)
        self.btnOP2_1.configure(text="Réinitialiser les données", command=lambda: self.toplevel_confirm("Réinitialiser", "Réinitialiser tous les paramètres et autres données ?", self.commandDon2_1, ICO4), width=30)
        self.btnOP2_1.pack(padx=20, side=RIGHT)

    def commandDon1_1(self):               
        def suppr_donnees():
            for x in ("parametres.dat", "recents.dat", "caracteres.dat", "commentaires.dat"):
                try:
                    os.remove(LOCALAPPDATA+"\\app_vocabulaire\\"+x)
                except OSError as e:
                    print(e)
                    print("\n")
            try:
                os.rmdir(LOCALAPPDATA+"\\app_vocabulaire")
            except OSError as e:
                print(e)
                print("\n")
            finally:
                self.fnt.destroy()

        liste = []
        for f in self.fichiersouverts:
            if not f.sauve():
                liste.append(f.nom)
        if len(liste) == 0:
            suppr_donnees()
        elif len(liste) == 1:
            self.toplevel_confirm("Fichier non enregistré", f"Le fichier\n{liste[0]}\nn'a pas été enregistré.\nQuitter sans enregistrer ?", suppr_donnees, ICO4)
        else:
            self.toplevel_confirm("Fichiers non enregistrés", "Plusieurs fichiers n'ont pas été enregistrés.\nQuitter sans enregistrer ?", suppr_donnees, ICO4)

    def commandDon2_1(self):
        if not os.path.exists(LOCALAPPDATA+"\\app_vocabulaire"):
            os.makedirs(LOCALAPPDATA+"\\app_vocabulaire")
        fichier_parametres = open(LOCALAPPDATA+"\\app_vocabulaire\\parametres.dat", "wt", encoding="utf-8")
        fichier_recents = open(LOCALAPPDATA+"\\app_vocabulaire\\recents.dat", "wt", encoding="utf-8")
        fichier_caracteres = open(LOCALAPPDATA+"\\app_vocabulaire\\caracteres.dat", "wt", encoding="utf-8")
        fichier_commentaires = open(LOCALAPPDATA+"\\app_vocabulaire\\commentaires.dat", "wt", encoding="utf-8")
        fichier_parametres.write("0;#A7917B;Segoe UI;10;0.0;20")
        fichier_recents.write("")
        fichier_caracteres.write("ß")
        fichier_commentaires.write("Dommage\nRéessaye\nBien\nSuper\nExcelent")
        fichier_parametres.close()
        fichier_recents.close()
        fichier_caracteres.close()
        fichier_commentaires.close()

        self.theme = "Clair"
        self.couleur1 = "#eeeeee"
        self.couleur2 = "#dddddd"
        self.couleur3 = "#A7917B"
        self.couleurP = "#000000"
        self.couleurP2 = "#000000"
        self.police = "Segoe UI"
        self.taillepolice = 10
        self.interlgn = 0.0
        self.taillebarrelat = 20
        self.style()
        self.actu_barreLat()
        self.sousMenuRecents()
        self.sousMenu_Cara()
    
    # toutes les fonctions relatives aux tests
    def testrapide(self, event=None):
        if self.etatactuel == "edit":
            if self.verifRedac():
                self.tester("tout", "gd", "ordre", False)

    def testhasard(self):
        if self.etatactuel == "edit":
            if self.verifRedac():
                self.tester("tout", "gd", "hasard", False)

    def verifRedac(self):
        liste1 = self.fichieractuel.modifs[2].split("\n")
        liste2 = self.fichieractuel.modifs[3].split("\n")
        for liste in (liste1, liste2):
            for i, e in enumerate(liste):
                try:
                    while e[0] == " ":
                        e = e[1:len(e)]
                        liste[i] = e
                    while e[-1] == " ":
                        e = e[0:-1]
                        liste[i] = e
                except IndexError: pass # <= survient si l'élément est vide,donc on s'en fiche
        for n, liste in enumerate((liste1, liste2)):
            if n == 0:
                listeB = liste2
            elif n == 1:
                listeB = liste1
            while "" in liste:
                i = liste.index("")
                try:
                    if listeB[i] == "":
                        liste.pop(i)
                        listeB.pop(i)
                    else:
                        self.toplevel_info("Test impossible", "Certaines lignes sont incomplètes", ICO3)
                        return False
                except IndexError:
                    liste.pop(i)
        if liste1 == [] and liste2 == []:
            self.toplevel_info("Test impossible", "Le fichier est vide, ajoutez-y quelque chose !", ICO3)
            return False
        elif len(liste1) != len(liste2):
            self.toplevel_info("Test impossible", "Certaines lignes sont incomplètes", ICO3)
            return False
        self.liste1 = liste1
        self.liste2 = liste2
        return True

    def optionstest(self):
        if self.etatactuel == "edit":
            if self.verifRedac():
                self.vider()
                self.etatactuel = "test"
                self.fnt.title("Vocabulaire - Test personnalisé")
                
                self.labelOP.configure(text="Test personnalisé")
                self.labelOP.pack(padx=20, pady=20, fill=X)
                
                self.frameOP1.pack(padx=10, pady=5, fill=X)
                self.labelOP1_1.configure(text="Sens :")
                self.labelOP1_1.pack(padx=10, pady=10, side=LEFT)
                l = self.listeOptions1()
                self.menuchoixOP1_1.config_menu(l[0]+" vers "+l[1], l[1]+" vers "+l[0])
                self.menuchoixOP1_1.pack(padx=15, side=RIGHT)
                
                self.frameOP2.pack(padx=10, pady=5, fill=BOTH)
                self.labelOP2_1.configure(text="Ordre :")
                self.labelOP2_1.pack(padx=10, pady=10, side=LEFT)
                self.menuchoixOP2_1.config_menu("Dans l'ordre", "Dans l'ordre inversé", "Aléatoire")
                self.menuchoixOP2_1.pack(padx=15, side=RIGHT)
                
                self.frameOP3.pack(padx=10, pady=5, fill=X)
                self.frameOP3_1.pack(side=RIGHT)
                self.labelOP3_1.configure(text="Liste :", anchor=W)
                self.labelOP3_2.configure(text='de', anchor=E)
                self.labelOP3_3.configure(text='à', anchor=E)
                self.labelOP3_1.pack(padx=10, pady=10, fill=X)
                self.labelOP3_2.pack(pady=10, fill=X)
                self.labelOP3_3.pack(pady=10, fill=X)
                self.menuchoixOP3_1.config_menu("En entier", "Personnalisé")
                self.menuchoixOP3_1.config_fonction(self.commandOptions3_1)
                self.menuchoixOP3_1.pack(padx=15, pady=10)
                self.debutListe = 0
                self.finListe = len(self.liste1)
                self.btnOP3_1.configure(text=self.liste1[0], state="disabled", command=self.commandOptions3_2, width=30)
                self.btnOP3_2.configure(text=self.liste1[-1], state="disabled", command=self.commandOptions3_3, width=30)
                self.btnOP3_1.pack(padx=25, pady=10)
                self.btnOP3_2.pack(padx=25, pady=10)
                
                self.frameOP4.pack(padx=10, pady=5, fill=X)
                self.etat_btnOP4_1 = 0
                self.btnOP4_1.configure(text="", bg=self.couleur1, activebackground=self.couleur1)
                self.btnOP4_1.pack(padx=10, pady=10, side=LEFT)
                self.labelOP4_1.configure(text="Test infini")
                self.labelOP4_1.pack(side=LEFT)

                self.frameOP5.pack(side=BOTTOM, fill=X)
                self.btnOP5_1.configure(text="Ok", command=self.validTest)
                self.btnOP5_1.pack(pady=10)

    def commandOptions3_1(self, arg):
        if arg == 0:
            self.btnOP3_1.configure(state="disabled")
            self.btnOP3_2.configure(state="disabled")
        if arg == 1:
            self.btnOP3_1.configure(state="normal")
            self.btnOP3_2.configure(state="normal")

    def commandOptions3_2(self):
        self.toplevel_choix("Liste personnalisée", "Commencer à", self.retourOptions3_2, self.liste1[0:self.finListe], ICO1)
    def retourOptions3_2(self, arg):
        self.debutListe = arg
        self.btnOP3_1.configure(text=self.liste1[arg])
    
    def commandOptions3_3(self):
        self.toplevel_choix("Liste personnalisée", "Finir à", self.retourOptions3_3, self.liste1[self.debutListe:len(self.liste1)], ICO1)
    def retourOptions3_3(self, arg):
        self.finListe = arg+1+self.debutListe
        self.btnOP3_2.configure(text=self.liste1[arg+self.debutListe])

    def commandOptions4_1(self):
        if self.etat_btnOP4_1 == 0:
            self.etat_btnOP4_1 = 1
            self.btnOP4_1.configure(text="✓", bg=self.couleur3, activebackground=self.couleur3)
        elif self.etat_btnOP4_1 == 1:
            self.etat_btnOP4_1 = 0
            self.btnOP4_1.configure(text="", bg=self.couleur1, activebackground=self.couleur1)

    def validTest(self):
        se = self.menuchoixOP1_1.get()
        if se == 0:
            se = "gd"
        elif se == 1:
            se = "dg"
        ordre = self.menuchoixOP2_1.get()
        if ordre == 0:
            ordre = "ordre"
        elif ordre == 1:
            ordre = "inver"
        elif ordre == 2:
            ordre = "hasard"
        pl = self.menuchoixOP3_1.get()
        if pl == 0:
            pl = "tout"
        else:
            pl = (self.debutListe, self.finListe)
        inf = bool(self.etat_btnOP4_1)
        self.tester(pl, se, ordre, inf)

    def tester(self, plage, sens, ordre, infini):
        self.vider()
        self.etatactuel = "test"
        self.fnt.title("Vocabulaire - Test: "+self.fichieractuel.nom)
        
        self.conditions = (plage, sens, ordre, infini)
        self.quesactuelle = -1
        self.etat_btnRep = 2
        self.pts = 0
        self.nb_ques = 0
        self.labelTest.configure(text=self.fichieractuel.nom)
        if plage != "tout":
            self.liste1 = self.liste1[plage[0]:plage[1]]
            self.liste2 = self.liste2[plage[0]:plage[1]]
        if sens == "dg":
            self.liste1, self.liste2 = self.liste2, self.liste1
        if ordre == "inver":
            self.liste1.reverse()
            self.liste2.reverse()
        elif ordre == "hasard":
            t = time()
            seed(t)
            shuffle(self.liste1)
            seed(t)
            shuffle(self.liste2)

        self.labelTest.pack(padx=20, pady=20, fill=X)
        self.labelQues.pack(padx=10, pady=10, fill=X)
        self.entryRep.pack(pady=5)
        self.btnRep.configure(command=self.testSuivant)
        self.btnRep.pack(pady=5)
        self.barreProg.set(0)
        self.barreProg.pack(side=BOTTOM, fill=X)

        self.testSuivant()
        
    def testSuivant(self, evt=None):
        if self.etat_btnRep == 0:
            rep = self.entryRep.get()
            try:
                while rep[0] == " ":
                    rep = rep[1:len(rep)]
                while rep[-1] == " ":
                    rep = rep[0:-1]
            except IndexError:
                return

            if self.conditions[3]:
                self.nb_ques += 1
            else:
                self.barreProg.set(int((self.quesactuelle+1)/len(self.liste1)*100))
            
            if self.liste2[self.quesactuelle] == rep:
                # bonne réponse
                self.pts += 1
                if self.conditions[3]:
                    self.barreProg.set(self.pts/self.nb_ques*100)
            
            else:
                # mauvaise réponse
                self.etat_btnRep = 1
                self.btnRep.configure(text="Suivant")
                self.entryRep.configure(state="disabled")
                self.labelQues.configure(text="Faux !\n\nLa réponse était :\n"+self.liste2[self.quesactuelle])
                if self.conditions[3]:
                    self.barreProg.set(self.pts/self.nb_ques*100)
                return

        # question suivante
        self.etat_btnRep = 0
        self.quesactuelle += 1
        if self.quesactuelle >= len(self.liste1):
            if not self.conditions[3]:
                self.resultats()
                return
            else:
                if self.conditions[2] == "hasard":
                    t = time()
                    seed(t)
                    shuffle(self.liste1)
                    seed(t)
                    shuffle(self.liste2)
                self.quesactuelle = 0
        self.btnRep.configure(text="Ok")
        self.entryRep.configure(state="normal")
        self.entryRep.delete(0, "end")
        self.labelQues.configure(text=self.liste1[self.quesactuelle])

    def resultats(self):
        self.entryRep.pack_forget()
        self.fnt.focus_set()
        self.etat_btnRep = 2
        self.btnRep.configure(text="Recommencer", command=lambda: self.tester("tout", *self.conditions[1:4]))
        prc = int(self.pts/len(self.liste1)*100)
        if prc <= 30:
            cmt = self.commentaires[0]
        elif prc <= 50:
            cmt = self.commentaires[1]
        elif prc <= 80:
            cmt = self.commentaires[2]
        elif prc <= 99:
            cmt = self.commentaires[3]
        elif prc == 100:
            cmt = self.commentaires[4]
        self.labelQues.configure(text="-- Fin du test --\n\n"+cmt+"\n"+str(self.pts)+" points sur "+str(len(self.liste1))+"\n"+str(prc)+" %")

    # fonctions pour l'affichage des fenetres popup
    def toplevel_info(self, titre="Information", texte="",  icone=None):
        popup = PopupInfo(self, titre, texte, icone)
        popup.style()

    def toplevel_confirm(self, titre="Confirmer ?", texte="", fonction=None, icone=None):
        popup = PopupConfirm(self, titre, texte, fonction, icone)
        popup.style()

    def toplevel_choix(self, titre="Choisir", texte="", fonction=None, choix=("<vide>"), icone=None):
        popup = PopupChoix(self, titre, texte, fonction, choix, icone)
        popup.style()

    def toplevel_entree(self, titre="Entrer", texte="", fonction=None, icone=None):
        popup = PopupEntree(self, titre, texte, fonction, icone)
        popup.style()

    def toplevel_rotatif(self, titre="", texte="", fonction=None, icone=None):
        popup = PopupRotatif(self, titre, texte, fonction, icone)
        popup.style()


class Fichier():
    # classe permetant de gérer les différents
    # fichiers ouverts par le logiciel
    def __init__(self, parent, chemin, nom=None):
        self.appParent = parent
        self.chemin = chemin
        if nom != None:
            self.nom = nom
        else:
            if "\\" in chemin:
                self.nom = chemin.split("\\")[-1].split(".")[0]
            else:
                self.nom = chemin.split("/")[-1].split(".")[0]
        self.contenu = ()
        self.modifs = ["", "", "", ""]

        self.appParent.fichiersouverts.append(self)
        self.btn = Button(self.appParent.partiehaut, text=self.nom, bd=0, command=lambda:self.appParent.changement(lambda:self.appParent.afficherFichier(self)), width=self.appParent.taillebarrelat)
        self.appParent.actualiser_barreLat()
 
    def style_btn(self, clr1, clr2, clrP, clrP2, police, taillepolice):
        self.btn.configure(bg=clr1, activebackground=clr2, fg=clrP, activeforeground=clrP2, disabledforeground=clrP2, font=(police, taillepolice))

    def charger(self):
        if self.chemin != None:
            fichier = open(self.chemin, "rt", encoding="utf-8")
            try:
                cf = fichier.read()
                cf = cf.split("\n§§§\n")
                if cf[0] != "#--#.fvoc_document#--#":
                    raise ErreurFichierInc
                if len(cf) != 5:
                    raise ErreurFichierIlisible
                self.modifs = cf[1:5]
                self.contenu = tuple(cf[1:5])
            finally:
                fichier.close()
        else: self.contenu = ("", "", "", "")

    def enregistrer(self):
        fichier = open(self.chemin, "wt", encoding="utf-8")
        fichier.write(f"#--#.fvoc_document#--#\n§§§\n{self.modifs[0]}\n§§§\n{self.modifs[1]}\n§§§\n{self.modifs[2]}\n§§§\n{self.modifs[3]}")
        fichier.close()
        self.contenu = tuple(self.modifs)
        self.evidence()

    def fermer(self):
        self.btn.pack_forget()
        self.btn.destroy()
        self.appParent.fichiersouverts.remove(self)
        del self

    def sauve(self):
        if self.contenu == tuple(self.modifs):
            return True
        return False

    def evidence(self):
        if not self.sauve():
            self.btn.configure(text="*"+self.nom+"*")
        else:
            self.btn.configure(text=self.nom)
        self.appParent.fnt.title("Vocabulaire - Editeur: "+self.btn["text"])

# classes pour la création de fenetres
# toplevel utilisées comme fenetres pop-up
class Popup(Toplevel):
    # classe mere
    def __init__(self, app, titre, texte, icone):
        self.appParent = app
        Toplevel.__init__(self, self.appParent.fnt)
        self.title(titre)
        self.transient(self.appParent.fnt)
        self.resizable(0, 0)
        self.protocol("WM_DELETE_WINDOW", self.retourPassif)
        self.geometry("+300+150")
        if icone != None:
            self.iconbitmap(icone)

        self.label = Label(self, text=texte, wraplength=300, width=30)
        self.label.pack(ipadx=40, ipady=30)
        
        self.focus_set()
        self.grab_set()

    def style(self):
        self.configure(bg=self.appParent.couleur3)
        self.label.configure(bg=self.appParent.couleur2, fg=self.appParent.couleurP, font=(self.appParent.police, int(1.5*self.appParent.taillepolice)))

    def retourPassif(self):
        self.destroy()

class PopupInfo(Popup):
    def __init__(self, app, titre, texte, icone):
        Popup.__init__(self, app, titre=titre, texte=texte, icone=icone)

        self.btn = Button(self, text="Ok", width=13, bd=0, cursor="hand2", command=self.retourPassif)
        self.btn.pack(padx=20, pady=10)

    def style(self):
        Popup.style(self)
        self.btn.configure(bg=self.appParent.couleur1, fg=self.appParent.couleurP, activebackground=self.appParent.couleur2,
                           activeforeground=self.appParent.couleurP, font=(self.appParent.police, self.appParent.taillepolice))

class PopupConfirm(Popup):
    def __init__(self, app, titre, texte, fonction, icone):
        Popup.__init__(self, app, titre=titre, texte=texte, icone=icone)

        self.btn1 = Button(self, text="Ok", width=13, bd=0, cursor="hand2", command=self.retourActif)
        self.btn1.pack(padx=25, pady=10, side=LEFT)
        self.btn2 = Button(self, text="Annuler", width=13, bd=0, cursor="hand2", command=self.retourPassif)
        self.btn2.pack(padx=25, pady=10, side=RIGHT)

        self.fonction = fonction
        
    def style(self):
        Popup.style(self)
        for x in (self.btn1, self.btn2):
            x.configure(bg=self.appParent.couleur1, fg=self.appParent.couleurP, activebackground=self.appParent.couleur2,
                        activeforeground=self.appParent.couleurP, font=(self.appParent.police, self.appParent.taillepolice))

    def retourActif(self):
        self.destroy()
        self.fonction()

class PopupChoix(PopupConfirm):
    def __init__(self, parent, titre, texte, fonction, choix, icone):
        PopupConfirm.__init__(self, parent, titre, texte, fonction, icone)

        self.frame = Frame(self)
        self.listbox = Listbox(self.frame, height=6, selectmode="single", activestyle="none", bd=2, exportselection=0, highlightthickness=0)
        for x in choix:
            self.listbox.insert("end", x)
        self.label.pack_forget()
        self.label.pack(ipadx=40, ipady=10)
        self.frame.pack(fill=X)
        self.listbox.pack(padx=30, pady=20, fill=X)
        self.btn1.pack_forget()
        self.btn2.pack_forget()
        self.btn1.pack(padx=25, pady=10, side=LEFT)
        self.btn2.pack(padx=25, pady=10, side=RIGHT)

    def style(self):
        PopupConfirm.style(self)
        self.frame.configure(bg=self.appParent.couleur2)
        self.listbox.configure(bg=self.appParent.couleur1, selectbackground=self.appParent.couleur3,
                               fg=self.appParent.couleurP, selectforeground=self.appParent.couleurP2, font=(self.appParent.police, self.appParent.taillepolice))

    def retourActif(self):
        if self.listbox.curselection() != ():
            self.fonction(self.listbox.curselection()[0])
            self.destroy()

class PopupEntree(PopupConfirm):
    def __init__(self, parent, titre, texte, fonction, icone):
        PopupConfirm.__init__(self, parent, titre, texte, fonction, icone)

        self.frame = Frame(self)
        self.entry = Entry(self.frame, bd=2, exportselection=0, highlightthickness=0)
        self.label.pack_forget()
        self.label.pack(ipadx=40, ipady=10)
        self.frame.pack(fill=X)
        self.entry.pack(padx=100, pady=20, fill=X)
        self.btn1.pack_forget()
        self.btn2.pack_forget()
        self.btn1.pack(padx=25, pady=10, side=LEFT)
        self.btn2.pack(padx=25, pady=10, side=RIGHT)

    def style(self):
        PopupConfirm.style(self)
        self.frame.configure(bg=self.appParent.couleur2)
        self.entry.configure(background=self.appParent.couleur1, selectbackground=self.appParent.couleur3,
                             font=(self.appParent.police, int(1.5*self.appParent.taillepolice)), foreground=self.appParent.couleurP,
                             insertbackground=self.appParent.couleurP, selectforeground=self.appParent.couleurP2)

    def retourActif(self):
        if self.entry.get() != "":
            self.fonction(self.entry.get())
            self.destroy()

class PopupRotatif(PopupConfirm):
    def __init__(self, parent, titre, texte, fonction, icone):
        PopupConfirm.__init__(self, parent, titre, texte, fonction, icone)

        self.frame = Frame(self)
        self.spinbox = Spinbox(self.frame, bd=2, from_=0.0, to=30.0, increment=0.5, state="normal", cursor="arrow", justify=CENTER, highlightthickness=0)
        self.spinbox.delete(0, "end")
        self.spinbox.insert(0, str(self.appParent.interlgn))
        self.spinbox.configure(state="readonly")
        self.label.pack_forget()
        self.label.pack(ipadx=40, ipady=10)
        self.frame.pack(fill=X)
        self.spinbox.pack(padx=100, pady=20, fill=X)
        self.btn1.pack_forget()
        self.btn2.pack_forget()
        self.btn1.pack(padx=25, pady=10, side=LEFT)
        self.btn2.pack(padx=25, pady=10, side=RIGHT)

    def style(self):
        PopupConfirm.style(self)
        self.frame.configure(bg=self.appParent.couleur2)
        self.spinbox.configure(background=self.appParent.couleur1, activebackground=self.appParent.couleur1, readonlybackground=self.appParent.couleur1, selectbackground=self.appParent.couleur3,
                               font=(self.appParent.police, int(1.2*self.appParent.taillepolice)), foreground=self.appParent.couleurP, selectforeground=self.appParent.couleurP2,
                               buttonbackground=self.appParent.couleur1)

    def retourActif(self):
        self.fonction(float(self.spinbox.get()))
        self.destroy()

# exceptions personnalisées
class ErreurFichierInc(Exception): pass
class ErreurFichierIlisible(Exception): pass
class ErreurDonnees(Exception): pass

# widget de barre de progression
class BarreProg(Canvas):
    def __init__(self, parent):
        Canvas.__init__(self, parent, width=10, height=20, bd=5, highlightthickness=0)
        self.larg = self.winfo_screenwidth() + 200
        self.rectangle = self.create_rectangle(0, 0, self.larg, 20, outline="")
        self.bind("<Configure>", self.actu)
        self.x = 0
        self.texte = self.create_text(10, 10, font=("Segoe UI", 13))

    def couleur(self, c1, c2):
        self.itemconfigure(self.rectangle, fill=c1)
        self.itemconfigure(self.texte, fill=c2)

    def set(self, x):
        # x => porcentage de progression
        self.x = x
        w = self.winfo_width()-10
        self.moveto(self.rectangle, self.x*(w/100)-self.larg+4, 4)
        self.itemconfigure(self.texte, text=str(int(x))+" %")
        

    def actu(self, evt):
        w = self.winfo_width()-10
        self.moveto(self.rectangle, self.x*(w/100)-self.larg+4, 4)
        self.moveto(self.texte, w-50, 0)

# un OptionMenu tkinter revisité pour mieux
# correspondre à ce dont j'ai besoin
class MenuChoix(Menubutton):
    def __init__(self, parent, width, fonction=None):
        Menubutton.__init__(self, parent, width=width, bd=0, cursor="hand2")
        self.menu = Menu(self, tearoff=0)
        self.configure(menu=self.menu)
        self.listechoix = []
        self.choix = 0
        self.fonction = fonction

    def set(self, x):
        self.choix = x
        self.configure(text=self.listechoix[x]+"    ▼")
        if self.fonction != None:
            self.fonction(x)

    def get(self):
        return self.choix

    def config_menu(self, *args):
        self.menu.delete(0, "end")
        self.listechoix = []
        for i, e in enumerate(args):
            self.listechoix.append(e)
            self.menu.add_command(label=e, command=lambda i=i: self.set(i))
        self.set(0)

    def config_fonction(self, f):
        self.fonction = f

def luminosite(couleur):
    r = int("0x"+couleur[1:3], 16)
    v = int("0x"+couleur[3:5], 16)
    b = int("0x"+couleur[5:7], 16)
    return int(100*(r+v+b)/765)
app = App()

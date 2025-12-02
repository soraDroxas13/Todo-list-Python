import json
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
# priority levels:

priority = ["bas", "moyen", "urgent"]


class Tache:
    def __init__(self, texte, priority, cocher=False):
        self.texte = texte
        self.priority = priority
        self.cocher = cocher

    def marquer_fait(self):
        self.cocher = True

    def marquer_non_fait(self):
        self.cocher = False

    def tache_to_dict(self):
        return {
            "texte": self.texte,
            "priority": self.priority,
            "cocher": self.cocher
        }

    def dict_to_tache(self, data):
        self.texte = data.get("texte", "")
        self.priority = data.get("priority", "")
        self.cocher = data.get("cocher", False)


tab_taches = {
    "taches": [],
    "total": 0
}

new_taches_chargees = None


def generer_tache():
    texte = ajouter_tache.get()
    priority = priority_select.get()
    if texte == "" or texte == "Ajouter une tâche...":
        print("Veuillez entrer une tâche valide.")
        messagebox.showwarning("Attention", "Veuillez entrer une tâche valide.")
        return
    ajouter_tache.delete(0, tk.END)
    tache = Tache(texte, priority)
    print(tache.texte, tache.priority, tache.cocher)
    tache_indict = tache.tache_to_dict()
    print("dict taches", tache_indict)
    creer_tab_taches(tache_indict)
    save_json(tab_taches)
    afficher_tache(tache)
    print("new tab taches", tab_taches)


def creer_tab_taches(tache_indict):
    tab_taches["taches"].append(tache_indict)
    tab_taches["total"] += 1
    print("tab taches", tab_taches)
    new_tab_taches = tab_taches
    return print("tab creer", new_tab_taches)


def afficher_tache(new_tache):
    symbole = ""
    if new_tache.priority == "urgent":
        symbole = "⚠"
    elif new_tache.priority == "moyen":
        symbole = "  !   "
    elif new_tache.priority == "bas":
        symbole = " ✓  "

    index = liste_tache.size()

    texte = f"- {symbole:<2} {new_tache.texte:<15} (Priorité: {new_tache.priority})"
    liste_tache.insert(
        tk.END,
        texte
    )

    if new_tache.priority == "urgent":
        liste_tache.itemconfig(index, fg="#FF5733")  # Rouge pour urgent
    elif new_tache.priority == "moyen":
        liste_tache.itemconfig(index, fg="#FFC300")  # Jaune pour moyen
    elif new_tache.priority == "bas":
        liste_tache.itemconfig(index, fg="#28B463")  # Vert pour bas


def filtre_tache(priorite):
    liste_tache.delete(0, tk.END)
    compte = 0
    for data in tab_taches["taches"]:
        tache = Tache(
            texte=data["texte"],
            priority=data["priority"],
            cocher=data["cocher"]
        )

        if priorite == "tous":
            compte += 1
            afficher_tache(tache)
        elif priorite == tache.priority:
            compte += 1
            afficher_tache(tache)


def chargement_taches():
    try:
        with open("save_taches.json", "r", encoding="utf-8") as fichier:
            taches_chargees = json.load(fichier)
            print("Tâches chargées :", taches_chargees)
            if "taches" not in taches_chargees or not taches_chargees["taches"]:
                print("Le fichier de sauvegarde est vide ou mal formaté.")
                return []
            # mise à jour de la variable globale tab_taches
            global tab_taches
            tab_taches = taches_chargees
            taches_restaurees = []
            for tache_dict in taches_chargees["taches"]:
                try:
                    tache = Tache(
                        texte=tache_dict.get("texte", ""),
                        priority=tache_dict.get("priority", ""),
                        cocher=tache_dict.get("cocher", False)
                    )
                    afficher_tache(tache)
                    taches_restaurees.append(tache)
                    print(
                        f"Tâche restaurée : {tache.texte}, Priorité : {tache.priority}, Cocher : {tache.cocher}"
                        )
                except Exception as e:
                    print(f"Erreur lors de la restauration de la tâche : {e}")
                    continue
            print(f"{len(taches_restaurees)} tâches restaurées avec succès.")
            return taches_restaurees
    except FileNotFoundError:
        print("Aucune tâche à charger.")
        return []
    except json.JSONDecodeError:
        print("Erreur de décodage JSON lors du chargement des tâches.")
        return []


def select_tache():
    selections = liste_tache.curselection()
    if selections:
        for index in selections:
            valeur = liste_tache.get(index)
            global tab_taches
            tab_taches["taches"][index]["cocher"] = True
            save_json(tab_taches)
            print(f"Tâche sélectionnée : {valeur} à l'index {index}")
    else:
        print("Aucune tâche sélectionnée.")


def delete_tache():
    selections = liste_tache.curselection()
    if selections:
        for index in reversed(selections):
            liste_tache.delete(index)
            valeur = liste_tache.get(index)
            global tab_taches
            tab_taches["taches"][index]["cocher"] = True
            del tab_taches["taches"][index]
            tab_taches["total"] -= 1
            save_json(tab_taches)
            print(f"Tâche sélectionnée : {valeur} à l'index {index}")
            print(f"Tâche supprimée à l'index {index}")
    else:
        print("Aucune tâche sélectionnée pour la suppression.")


def finir_tache():
    selections = liste_tache.curselection()
    if not selections:
        messagebox.showinfo(
            "Information", "Aucune tâche sélectionnée pour finir."
            )
        return
    if selections:
        for index in reversed(selections):
            liste_tache.delete(index)
            valeur = liste_tache.get(index)
            messagebox.showinfo("Information", f"Tâche {index} finie !")
            global tab_taches
            del tab_taches["taches"][index]
            tab_taches["total"] -= 1
            save_json(tab_taches)
            print(f"Tâche sélectionnée : {valeur} à l'index {index}")
            print(f"Tâche finie et supprimée à l'index {index}")
    else:
        print("Aucune tâche sélectionnée pour finir.")


def save_json(taches):
    with open("save_taches.json", "w", encoding="utf-8") as fichier:
        json.dump(taches, fichier, indent=4, ensure_ascii=False)
    print("Tâches sauvegardées avec succès.")


fenetre = tk.Tk()
fenetre.title("To Do List")
fenetre.geometry("500x500")
fenetre.config(bg="#16164A")
fenetre.resizable(False, False)

titre = tk.Label(
        fenetre,
        text="Ma Liste de Tâches",
        bg="#16164A",
        fg="#FFFFFF",
        font=("Segoe UI", 20, "bold")
    )
titre.pack(pady=10)

frame_ajout = tk.Frame(fenetre, bg="#04047F", pady=10)
frame_ajout.place(x=10, y=60, width=480, height=90)

# Champ d'entrée pour ajouter une tâche


def mettre_placeholder(event):
    if ajouter_tache.get() == "":
        ajouter_tache.insert(0, "Ajouter une tâche...")
        ajouter_tache.config(font=("Arial", 11, "italic"))


def enlever_placeholder(event):
    if ajouter_tache.get() == "Ajouter une tâche...":
        ajouter_tache.delete(0, tk.END)
        ajouter_tache.config(font=("Arial", 11, "normal"))


text_ajouter = tk.StringVar(value="Ajouter une tâche...")
ajouter_tache = tk.Entry(
        frame_ajout,
        width=25,
        bg="#1F1F8E",
        fg="#FFFFFF",
        font=("Arial", 11, "italic"),
        textvariable=text_ajouter
    )

ajouter_tache.bind("<FocusIn>", enlever_placeholder)
ajouter_tache.bind("<FocusOut>", mettre_placeholder)
ajouter_tache.place(x=8, y=4, width=240, height=30)

# Bouton de sélection de la priorité

priority_select = ttk.Combobox(
        frame_ajout,
        values=priority,
        font=("Arial", 10)
    )
priority_select.current(0)
priority_select.state(["readonly"])
priority_select.place(x=260, y=4, width=100, height=30)

# Bouton d'ajout de tâche
bouton_ajouter = tk.Button(
        frame_ajout,
        text="Ajouter",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: generer_tache()
    )
bouton_ajouter.place(x=370, y=5, width=100, height=30)

# Boutons de filtre de priorité
bouton_tous = tk.Button(
        frame_ajout,
        text="Tous",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: filtre_tache("tous")
    )
bouton_tous.place(x=8, y=45, width=80, height=25)

bouton_bas = tk.Button(
        frame_ajout,
        text="Bas",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: filtre_tache("bas")
    )
bouton_bas.place(x=100, y=45, width=80, height=25)

bouton_moyen = tk.Button(
        frame_ajout,
        text="Moyen",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: filtre_tache("moyen")
    )
bouton_moyen.place(x=190, y=45, width=80, height=25)

bouton_urgent = tk.Button(
        frame_ajout,
        text="Urgent",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: filtre_tache("urgent")
    )
bouton_urgent.place(x=280, y=45, width=80, height=25)

# palette controle
frame_controle = tk.Frame(fenetre, bg="#04047F", pady=10)
frame_controle.place(x=10, y=160, width=110, height=330)

bouton_cocher = tk.Button(
        frame_controle,
        text="Cocher",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: select_tache()
    )
bouton_cocher.place(x=5, y=10, width=100, height=30)

bouton_supprimer = tk.Button(
        frame_controle,
        text="Supprimer",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: delete_tache()
    )
bouton_supprimer.place(x=5, y=50, width=100, height=30)

bt_finir_tache = tk.Button(
        frame_controle,
        text="Finir la Tâche",
        bg="#2862C7",
        fg="#ffffff",
        font=("Segoe UI", 10, "bold"),
        command=lambda: finir_tache()
    )
bt_finir_tache.place(x=5, y=120, width=100, height=30)

# Frame pour afficher les tâches
frame_taches = tk.Frame(fenetre, bg="#26266A", pady=10)
frame_taches.place(x=130, y=160, width=360, height=330)

liste_tache = tk.Listbox(
        frame_taches,
        bg="#0C0C39",
        fg="#FFFFFF",
        font=("Arial", 13),
        selectmode=tk.MULTIPLE
    )
liste_tache.place(x=10, y=10, width=340, height=300)

chargement_taches()
fenetre.mainloop()

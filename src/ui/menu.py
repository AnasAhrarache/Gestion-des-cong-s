from src.services.gestion_conges import GestionConges
from src.models.demande import STATUTS, STATUT_ACCEPTE, STATUT_REFUSE, TYPE_CONGES


def prompt_int(msg: str) -> int:
    s = input(msg).strip()
    if not s.isdigit():
        raise ValueError("Veuillez saisir un entier.")
    return int(s)


def prompt_choice(msg: str, choices: list[str]) -> str:
    print(msg)
    for i, c in enumerate(choices, start=1):
        print(f"  {i}. {c}")
    idx = prompt_int("Choix: ")
    if idx < 1 or idx > len(choices):
        raise ValueError("Choix invalide.")
    return choices[idx - 1]


def run_menu() -> None:
    app = GestionConges()

    while True:
        print("\n=== GESTION DES CONGES ===")
        print("1. Employes")
        print("2. Demandes de conges")
        print("0. Quitter")

        choix = input("Votre choix: ").strip()

        try:
            if choix == "1":
                menu_employes(app)
            elif choix == "2":
                menu_demandes(app)
            elif choix == "0":
                print("Au revoir.")
                break
            else:
                print("Choix invalide.")
        except Exception as e:
            print(f"Erreur: {e}")


def menu_employes(app: GestionConges) -> None:
    while True:
        print("\n--- MENU EMPLOYES ---")
        print("1. Ajouter un employe")
        print("2. Lister les employes")
        print("3. Rechercher par matricule")
        print("4. Supprimer un employe")
        print("0. Retour")

        choix = input("Votre choix: ").strip()

        try:
            if choix == "1":
                matricule = input("Matricule: ")
                nom = input("Nom: ")
                prenom = input("Prenom: ")
                service = input("Service (optionnel): ")
                solde = prompt_int("Solde conges (entier): ")
                emp = app.ajouter_employe(matricule, nom, prenom, service, solde)
                service_label = emp.service if emp.service else "-"
                print(
                    f"Ajoute: ID={emp.id}, {emp.matricule} - {emp.full_name()} "
                    f"({service_label}) solde={emp.solde_conges}"
                )
            elif choix == "2":
                emps = app.lister_employes()
                if not emps:
                    print("Aucun employe.")
                else:
                    for e in emps:
                        service_label = e.service if e.service else "-"
                        print(
                            f"[{e.id}] {e.matricule} - {e.full_name()} | "
                            f"{service_label} | solde={e.solde_conges}"
                        )
            elif choix == "3":
                matricule = input("Matricule: ")
                e = app.trouver_employe_par_matricule(matricule)
                if not e:
                    print("Employe introuvable.")
                else:
                    service_label = e.service if e.service else "-"
                    print(
                        f"[{e.id}] {e.matricule} - {e.full_name()} | "
                        f"{service_label} | solde={e.solde_conges}"
                    )
            elif choix == "4":
                emp_id = prompt_int("ID employe a supprimer: ")
                app.employes.delete(emp_id)
                print("Employe supprime (et ses demandes aussi).")
            elif choix == "0":
                return
            else:
                print("Choix invalide.")
        except Exception as e:
            print(f"Erreur: {e}")


def menu_demandes(app: GestionConges) -> None:
    while True:
        print("\n--- MENU DEMANDES ---")
        print("1. Creer une demande")
        print("2. Lister toutes les demandes")
        print("3. Lister demandes par statut")
        print("4. Lister demandes d'un employe (matricule)")
        print("5. Valider une demande")
        print("6. Refuser une demande")
        print("0. Retour")

        choix = input("Votre choix: ").strip()

        try:
            if choix == "1":
                matricule = input("Matricule employe: ")
                date_debut = input("Date debut (YYYY-MM-DD): ")
                date_fin = input("Date fin (YYYY-MM-DD): ")
                type_conge = prompt_choice("Type de conge:", list(TYPE_CONGES))
                commentaire = input("Commentaire (optionnel): ").strip() or None
                dem = app.creer_demande(matricule, date_debut, date_fin, type_conge, commentaire)
                print(
                    "Demande creee: "
                    f"ID={dem.id}, employe_id={dem.employe_id}, {dem.date_debut}->{dem.date_fin}, "
                    f"{dem.type_conge}, statut={dem.statut}"
                )
            elif choix == "2":
                afficher_demandes(app.lister_demandes())
            elif choix == "3":
                statut = prompt_choice("Statut:", list(STATUTS))
                afficher_demandes(app.lister_demandes(statut=statut))
            elif choix == "4":
                matricule = input("Matricule: ")
                afficher_demandes(app.lister_demandes_employe(matricule))
            elif choix == "5":
                dem_id = prompt_int("ID demande: ")
                commentaire = input("Commentaire RH (optionnel): ").strip() or None
                resultat = app.traiter_demande(dem_id, STATUT_ACCEPTE, commentaire)
                if resultat == STATUT_REFUSE:
                    print("Demande refusee (solde insuffisant).")
                else:
                    print("Demande acceptee.")
            elif choix == "6":
                dem_id = prompt_int("ID demande: ")
                commentaire = input("Motif refus (optionnel): ").strip() or None
                app.traiter_demande(dem_id, STATUT_REFUSE, commentaire)
                print("Demande refusee.")
            elif choix == "0":
                return
            else:
                print("Choix invalide.")
        except Exception as e:
            print(f"Erreur: {e}")


def afficher_demandes(demandes) -> None:
    if not demandes:
        print("Aucune demande.")
        return
    for d in demandes:
        comm = f" | comm: {d.commentaire}" if d.commentaire else ""
        print(f"[{d.id}] emp_id={d.employe_id} | {d.date_debut}->{d.date_fin} | {d.type_conge} | {d.statut}{comm}")

import os

if "CONGES_DB_PATH" not in os.environ:
    os.environ["CONGES_DB_PATH"] = "conges_demo.db"

from src.db.database import db_cursor
from src.db.schema import init_db
from src.models.demande import STATUT_ACCEPTE, STATUT_REFUSE
from src.services.gestion_conges import GestionConges


def reset_demo_db() -> None:
    with db_cursor() as cur:
        cur.execute("DELETE FROM demandes_conge")
        cur.execute("DELETE FROM employes")


def afficher_employes(app: GestionConges) -> None:
    print("\n--- Employes ---")
    for emp in app.lister_employes():
        service_label = emp.service if emp.service else "-"
        print(f"[{emp.id}] {emp.matricule} {emp.full_name()} | {service_label} | solde={emp.solde_conges}")


def afficher_demandes(app: GestionConges) -> None:
    print("\n--- Demandes ---")
    for dem in app.lister_demandes():
        comm = f" | comm: {dem.commentaire}" if dem.commentaire else ""
        print(
            f"[{dem.id}] emp_id={dem.employe_id} | {dem.date_debut}->{dem.date_fin} | "
            f"{dem.type_conge} | {dem.statut}{comm}"
        )


def main() -> None:
    init_db()
    reset_demo_db()

    app = GestionConges()

    # 1) Creer des employes
    e1 = app.ajouter_employe("E001", "Dupont", "Alice", "Informatique", 10)
    e2 = app.ajouter_employe("E002", "Martin", "Samir", "RH", 5)
    e3 = app.ajouter_employe("E003", "Bernard", "Lea", "", 2)

    # 2) Creer des demandes (valides et invalides)
    d1 = app.creer_demande(e1.matricule, "2026-01-10", "2026-01-12", "Annuel", "Vacances")
    d2 = app.creer_demande(e1.matricule, "2026-02-01", "2026-02-20", "Annuel", "Trop long")
    d3 = app.creer_demande(e2.matricule, "2026-01-05", "2026-01-06", "Maladie", "Grippe")
    d4 = app.creer_demande(e3.matricule, "2026-03-03", "2026-03-03", "Exceptionnel", "Urgence")

    # 3) Validation / refus par le responsable RH
    app.traiter_demande(d1.id, STATUT_ACCEPTE, "OK")
    app.traiter_demande(d3.id, STATUT_ACCEPTE, "OK")
    app.traiter_demande(d4.id, STATUT_REFUSE, "Justificatif manquant")

    # 4) Affichage des resultats
    afficher_employes(app)
    afficher_demandes(app)


if __name__ == "__main__":
    main()

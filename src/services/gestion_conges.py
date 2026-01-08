from src.dao.employe_dao import EmployeDAO
from src.dao.demande_dao import DemandeDAO
from src.models.demande import (
    STATUTS,
    STATUT_ACCEPTE,
    STATUT_EN_ATTENTE,
    STATUT_REFUSE,
    TYPE_CONGES,
)
from src.utils.dates import days_inclusive, parse_yyyy_mm_dd


class GestionConges:
    def __init__(self) -> None:
        self.employes = EmployeDAO()
        self.demandes = DemandeDAO()

    # --- Employes ---
    def ajouter_employe(self, matricule: str, nom: str, prenom: str, service: str | None, solde_conges: int):
        matricule = matricule.strip()
        nom = nom.strip()
        prenom = prenom.strip()
        service = service.strip() if service else ""

        if not matricule or not nom or not prenom:
            raise ValueError("Matricule, nom et prenom sont obligatoires.")
        if solde_conges < 0:
            raise ValueError("Solde conges doit etre >= 0.")

        service_db = service if service else None
        return self.employes.create(matricule, nom, prenom, service_db, solde_conges)

    def lister_employes(self):
        return self.employes.list_all()

    def trouver_employe_par_matricule(self, matricule: str):
        return self.employes.get_by_matricule(matricule.strip())

    # --- Demandes ---
    def creer_demande(
        self,
        matricule: str,
        date_debut: str,
        date_fin: str,
        type_conge: str,
        commentaire: str | None = None,
    ):
        emp = self.trouver_employe_par_matricule(matricule)
        if not emp:
            raise ValueError("Employe introuvable (matricule).")

        type_conge = type_conge.strip()
        if type_conge not in TYPE_CONGES:
            raise ValueError(f"type_conge invalide. Choisir parmi: {', '.join(TYPE_CONGES)}")

        date_debut = date_debut.strip()
        date_fin = date_fin.strip()
        parse_yyyy_mm_dd(date_debut)
        parse_yyyy_mm_dd(date_fin)
        nb_jours = days_inclusive(date_debut, date_fin)

        statut = STATUT_EN_ATTENTE
        commentaire_final = commentaire.strip() if commentaire else None
        if nb_jours > emp.solde_conges:
            statut = STATUT_REFUSE
            motif = "Solde insuffisant."
            commentaire_final = f"{commentaire_final} | {motif}" if commentaire_final else motif

        return self.demandes.create(
            employe_id=emp.id,
            date_debut=date_debut,
            date_fin=date_fin,
            type_conge=type_conge,
            statut=statut,
            commentaire=commentaire_final,
        )

    def lister_demandes(self, statut: str | None = None):
        if statut and statut not in STATUTS:
            raise ValueError(f"Statut invalide. Choisir parmi: {', '.join(STATUTS)}")
        return self.demandes.list_all(statut=statut)

    def lister_demandes_employe(self, matricule: str):
        emp = self.trouver_employe_par_matricule(matricule)
        if not emp:
            raise ValueError("Employe introuvable (matricule).")
        return self.demandes.list_by_employe(emp.id)

    def traiter_demande(self, demande_id: int, nouveau_statut: str, commentaire: str | None = None) -> str:
        if nouveau_statut not in (STATUT_ACCEPTE, STATUT_REFUSE):
            raise ValueError("nouveau_statut doit etre 'Accepté' ou 'Refusé'.")

        dem = self.demandes.get_by_id(demande_id)
        if not dem:
            raise ValueError("Demande introuvable.")

        if dem.statut != STATUT_EN_ATTENTE:
            raise ValueError("Cette demande a deja ete traitee (pas 'En attente').")

        commentaire_final = commentaire.strip() if commentaire else None

        if nouveau_statut == STATUT_ACCEPTE:
            emp = self.employes.get_by_id(dem.employe_id)
            if not emp:
                raise ValueError("Employe introuvable pour cette demande.")
            nb_jours = dem.jours_a_deduire()
            if nb_jours > emp.solde_conges:
                motif = "Solde insuffisant au moment de la validation."
                commentaire_final = f"{commentaire_final} | {motif}" if commentaire_final else motif
                self.demandes.update_statut(demande_id, STATUT_REFUSE, commentaire=commentaire_final)
                return STATUT_REFUSE
            self.employes.update_solde(emp.id, emp.solde_conges - nb_jours)

        self.demandes.update_statut(demande_id, nouveau_statut, commentaire=commentaire_final)
        return nouveau_statut

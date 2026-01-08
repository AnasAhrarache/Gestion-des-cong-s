from __future__ import annotations

from src.utils.dates import days_inclusive

TYPE_CONGES = ("Annuel", "Exceptionnel", "Maladie")
STATUT_EN_ATTENTE = "En attente"
STATUT_ACCEPTE = "Accepté"
STATUT_REFUSE = "Refusé"
STATUTS = (STATUT_EN_ATTENTE, STATUT_ACCEPTE, STATUT_REFUSE)


class DemandeConge:
    def __init__(
        self,
        dem_id: int | None,
        employe_id: int,
        date_debut: str,
        date_fin: str,
        type_conge: str,
        statut: str,
        commentaire: str | None = None,
    ) -> None:
        if employe_id <= 0:
            raise ValueError("employe_id doit etre > 0.")
        if type_conge not in TYPE_CONGES:
            raise ValueError(f"type_conge invalide: {type_conge}")
        if statut not in STATUTS:
            raise ValueError(f"statut invalide: {statut}")
        nb_jours = days_inclusive(date_debut, date_fin)
        if nb_jours <= 0:
            raise ValueError("date_fin doit etre >= date_debut.")

        self._id = dem_id
        self._employe_id = employe_id
        self._date_debut = date_debut
        self._date_fin = date_fin
        self._type_conge = type_conge
        self._statut = statut
        self._commentaire = commentaire

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def employe_id(self) -> int:
        return self._employe_id

    @property
    def date_debut(self) -> str:
        return self._date_debut

    @property
    def date_fin(self) -> str:
        return self._date_fin

    @property
    def type_conge(self) -> str:
        return self._type_conge

    @property
    def statut(self) -> str:
        return self._statut

    @property
    def commentaire(self) -> str | None:
        return self._commentaire

    def jours_demandes(self) -> int:
        return days_inclusive(self._date_debut, self._date_fin)

    def jours_a_deduire(self) -> int:
        return self.jours_demandes()

    def set_statut(self, statut: str) -> None:
        if statut not in STATUTS:
            raise ValueError("Statut invalide.")
        self._statut = statut


class CongeAnnuel(DemandeConge):
    TYPE = "Annuel"

    def __init__(
        self,
        dem_id: int | None,
        employe_id: int,
        date_debut: str,
        date_fin: str,
        statut: str,
        commentaire: str | None = None,
    ) -> None:
        super().__init__(dem_id, employe_id, date_debut, date_fin, self.TYPE, statut, commentaire)

    def jours_a_deduire(self) -> int:
        return super().jours_a_deduire()


class CongeExceptionnel(DemandeConge):
    TYPE = "Exceptionnel"

    def __init__(
        self,
        dem_id: int | None,
        employe_id: int,
        date_debut: str,
        date_fin: str,
        statut: str,
        commentaire: str | None = None,
    ) -> None:
        super().__init__(dem_id, employe_id, date_debut, date_fin, self.TYPE, statut, commentaire)

    def jours_a_deduire(self) -> int:
        return super().jours_a_deduire()


class CongeMaladie(DemandeConge):
    TYPE = "Maladie"

    def __init__(
        self,
        dem_id: int | None,
        employe_id: int,
        date_debut: str,
        date_fin: str,
        statut: str,
        commentaire: str | None = None,
    ) -> None:
        super().__init__(dem_id, employe_id, date_debut, date_fin, self.TYPE, statut, commentaire)

    def jours_a_deduire(self) -> int:
        return super().jours_a_deduire()


_TYPE_TO_CLASS = {
    CongeAnnuel.TYPE: CongeAnnuel,
    CongeExceptionnel.TYPE: CongeExceptionnel,
    CongeMaladie.TYPE: CongeMaladie,
}


def construire_demande(
    dem_id: int | None,
    employe_id: int,
    date_debut: str,
    date_fin: str,
    type_conge: str,
    statut: str,
    commentaire: str | None = None,
) -> DemandeConge:
    cls = _TYPE_TO_CLASS.get(type_conge)
    if cls:
        return cls(dem_id, employe_id, date_debut, date_fin, statut, commentaire)
    return DemandeConge(dem_id, employe_id, date_debut, date_fin, type_conge, statut, commentaire)

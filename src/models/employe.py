class Employe:
    def __init__(
        self,
        emp_id: int | None,
        matricule: str,
        nom: str,
        prenom: str,
        service: str | None,
        solde_conges: int,
    ) -> None:
        if not matricule or not nom or not prenom:
            raise ValueError("Matricule, nom et prenom sont obligatoires.")
        if solde_conges < 0:
            raise ValueError("Le solde de conges doit etre >= 0.")
        self._id = emp_id
        self._matricule = matricule
        self._nom = nom
        self._prenom = prenom
        self._service = service
        self._solde_conges = solde_conges

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def matricule(self) -> str:
        return self._matricule

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def prenom(self) -> str:
        return self._prenom

    @property
    def service(self) -> str | None:
        return self._service

    @property
    def solde_conges(self) -> int:
        return self._solde_conges

    def full_name(self) -> str:
        return f"{self._nom} {self._prenom}"

    def decrementer_solde(self, nb_jours: int) -> None:
        if nb_jours < 0:
            raise ValueError("Le nombre de jours doit etre positif.")
        if nb_jours > self._solde_conges:
            raise ValueError("Solde insuffisant.")
        self._solde_conges -= nb_jours

    def definir_solde(self, nouveau_solde: int) -> None:
        if nouveau_solde < 0:
            raise ValueError("Le solde de conges doit etre >= 0.")
        self._solde_conges = nouveau_solde

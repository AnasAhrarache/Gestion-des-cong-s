import sqlite3

from src.db.database import db_cursor
from src.models.employe import Employe


class EmployeDAO:
    def create(
        self,
        matricule: str,
        nom: str,
        prenom: str,
        service: str | None,
        solde_conges: int,
    ) -> Employe:
        try:
            with db_cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO employes(matricule, nom, prenom, service, solde_conges)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (matricule, nom, prenom, service, solde_conges),
                )
                emp_id = cur.lastrowid
            return Employe(emp_id, matricule, nom, prenom, service, solde_conges)
        except sqlite3.IntegrityError as e:
            # Unique matricule or CHECK constraints
            raise ValueError(f"Impossible d'ajouter l'employe: {e}")

    def list_all(self) -> list[Employe]:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM employes ORDER BY id DESC")
            rows = cur.fetchall()
        return [
            Employe(
                row["id"],
                row["matricule"],
                row["nom"],
                row["prenom"],
                row["service"],
                row["solde_conges"],
            )
            for row in rows
        ]

    def get_by_id(self, emp_id: int) -> Employe | None:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM employes WHERE id = ?", (emp_id,))
            row = cur.fetchone()
        if not row:
            return None
        return Employe(
            row["id"],
            row["matricule"],
            row["nom"],
            row["prenom"],
            row["service"],
            row["solde_conges"],
        )

    def get_by_matricule(self, matricule: str) -> Employe | None:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM employes WHERE matricule = ?", (matricule,))
            row = cur.fetchone()
        if not row:
            return None
        return Employe(
            row["id"],
            row["matricule"],
            row["nom"],
            row["prenom"],
            row["service"],
            row["solde_conges"],
        )

    def update_solde(self, emp_id: int, nouveau_solde: int) -> None:
        if nouveau_solde < 0:
            raise ValueError("Solde invalide (< 0).")
        with db_cursor() as cur:
            cur.execute("UPDATE employes SET solde_conges = ? WHERE id = ?", (nouveau_solde, emp_id))
            if cur.rowcount == 0:
                raise ValueError("Employe introuvable.")

    def delete(self, emp_id: int) -> None:
        with db_cursor() as cur:
            cur.execute("DELETE FROM employes WHERE id = ?", (emp_id,))
            if cur.rowcount == 0:
                raise ValueError("Employe introuvable.")

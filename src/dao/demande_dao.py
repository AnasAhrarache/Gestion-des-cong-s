from src.db.database import db_cursor
from src.models.demande import DemandeConge, construire_demande


class DemandeDAO:
    def create(
        self,
        employe_id: int,
        date_debut: str,
        date_fin: str,
        type_conge: str,
        statut: str,
        commentaire: str | None = None,
    ) -> DemandeConge:
        with db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO demandes_conge(employe_id, date_debut, date_fin, type_conge, statut, commentaire)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (employe_id, date_debut, date_fin, type_conge, statut, commentaire),
            )
            dem_id = cur.lastrowid
        return construire_demande(dem_id, employe_id, date_debut, date_fin, type_conge, statut, commentaire)

    def get_by_id(self, dem_id: int) -> DemandeConge | None:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM demandes_conge WHERE id = ?", (dem_id,))
            row = cur.fetchone()
        if not row:
            return None
        return construire_demande(
            row["id"],
            row["employe_id"],
            row["date_debut"],
            row["date_fin"],
            row["type_conge"],
            row["statut"],
            row["commentaire"],
        )

    def list_all(self, statut: str | None = None) -> list[DemandeConge]:
        with db_cursor() as cur:
            if statut:
                cur.execute("SELECT * FROM demandes_conge WHERE statut = ? ORDER BY id DESC", (statut,))
            else:
                cur.execute("SELECT * FROM demandes_conge ORDER BY id DESC")
            rows = cur.fetchall()

        return [
            construire_demande(
                r["id"],
                r["employe_id"],
                r["date_debut"],
                r["date_fin"],
                r["type_conge"],
                r["statut"],
                r["commentaire"],
            )
            for r in rows
        ]

    def list_by_employe(self, employe_id: int) -> list[DemandeConge]:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM demandes_conge WHERE employe_id = ? ORDER BY id DESC", (employe_id,))
            rows = cur.fetchall()
        return [
            construire_demande(
                r["id"],
                r["employe_id"],
                r["date_debut"],
                r["date_fin"],
                r["type_conge"],
                r["statut"],
                r["commentaire"],
            )
            for r in rows
        ]

    def update_statut(self, dem_id: int, statut: str, commentaire: str | None = None) -> None:
        with db_cursor() as cur:
            cur.execute(
                """
                UPDATE demandes_conge
                SET statut = ?, commentaire = ?
                WHERE id = ?
                """,
                (statut, commentaire, dem_id),
            )
            if cur.rowcount == 0:
                raise ValueError("Demande introuvable.")

from src.db.database import db_cursor


def _create_employes(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS employes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricule TEXT NOT NULL UNIQUE,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            service TEXT,
            solde_conges INTEGER NOT NULL CHECK(solde_conges >= 0)
        );
        """
    )


def _create_demandes(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS demandes_conge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employe_id INTEGER NOT NULL,
            date_debut TEXT NOT NULL,
            date_fin TEXT NOT NULL,
            type_conge TEXT NOT NULL CHECK(type_conge IN ('Annuel','Exceptionnel','Maladie')),
            statut TEXT NOT NULL CHECK(statut IN ('En attente','Accepté','Refusé')),
            commentaire TEXT,
            FOREIGN KEY (employe_id) REFERENCES employes(id) ON DELETE CASCADE
        );
        """
    )


def _table_sql(cur, table: str) -> str | None:
    cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,))
    row = cur.fetchone()
    return row["sql"] if row else None


def _migrate_employes_if_needed(cur) -> None:
    sql = _table_sql(cur, "employes")
    if not sql:
        _create_employes(cur)
        return
    if "service TEXT NOT NULL" not in sql:
        return

    cur.execute("ALTER TABLE employes RENAME TO employes_old")
    _create_employes(cur)
    cur.execute(
        """
        INSERT INTO employes (id, matricule, nom, prenom, service, solde_conges)
        SELECT id, matricule, nom, prenom, service, solde_conges
        FROM employes_old
        """
    )
    cur.execute("DROP TABLE employes_old")


def _migrate_demandes_if_needed(cur) -> None:
    sql = _table_sql(cur, "demandes_conge")
    if not sql:
        _create_demandes(cur)
        return
    if "Accepté" in sql and "Refusé" in sql:
        return

    cur.execute("ALTER TABLE demandes_conge RENAME TO demandes_conge_old")
    _create_demandes(cur)
    cur.execute(
        """
        INSERT INTO demandes_conge (id, employe_id, date_debut, date_fin, type_conge, statut, commentaire)
        SELECT
            id,
            employe_id,
            date_debut,
            date_fin,
            type_conge,
            CASE
                WHEN statut IN ('AcceptǸ','Accepte','Accepté') THEN 'Accepté'
                WHEN statut IN ('RefusǸ','Refuse','Refusé') THEN 'Refusé'
                WHEN statut = 'En attente' THEN 'En attente'
                ELSE 'En attente'
            END,
            commentaire
        FROM demandes_conge_old
        """
    )
    cur.execute("DROP TABLE demandes_conge_old")


def init_db() -> None:
    with db_cursor() as cur:
        cur.execute("PRAGMA foreign_keys = OFF")
        _migrate_employes_if_needed(cur)
        _migrate_demandes_if_needed(cur)
        cur.execute("PRAGMA foreign_keys = ON")

# Mini-projet: Gestion des conges (Python + SQLite)

## Lancer
```bash
python app.py
```

## Scenario de test minimal
```bash
python demo_scenario.py
```

L'application utilise `conges.db`. Le scenario de test utilise `conges_demo.db` par defaut, mais vous pouvez definir:
```bash
set CONGES_DB_PATH=conges_demo.db
python demo_scenario.py
```

## Diagramme de classes (texte)
- Employe: id, matricule, nom, prenom, service, solde_conges
  - Methodes: full_name(), decrementer_solde(), definir_solde()
- DemandeConge: id, employe_id, date_debut, date_fin, type_conge, statut, commentaire
  - Methodes: jours_demandes(), jours_a_deduire(), set_statut()
- CongeAnnuel, CongeExceptionnel, CongeMaladie
  - Heritage de DemandeConge, surcharge de jours_a_deduire()
- GestionConges
  - Coordonne la logique metier et les DAO (creation, validation, mise a jour)
- EmployeDAO / DemandeDAO
  - Acces SQLite (CRUD)

## Schema SQL
```sql
CREATE TABLE IF NOT EXISTS employes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matricule TEXT NOT NULL UNIQUE,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    service TEXT,
    solde_conges INTEGER NOT NULL CHECK(solde_conges >= 0)
);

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
```

## Questions de reflexion
1. Encapsulation et integrite des donnees
   - Attributs prives: employe (_matricule, _solde_conges, etc.) et demande (_date_debut, _statut, etc.).
   - Exemple: Employe.decrementer_solde() refuse un solde negatif. La mise a jour SQL passe ensuite par EmployeDAO.update_solde() qui applique la meme contrainte.
2. Choix de l'heritage
   - Les types de conge sont modelises par CongeAnnuel / CongeExceptionnel / CongeMaladie pour illustrer l'heritage.
   - Polymorphisme: GestionConges appelle dem.jours_a_deduire() sans connaitre la sous-classe.
3. Classe de gestion et couche DAO
   - GestionConges valide les dates, le solde et orchestre les operations de validation/refus.
   - Exemple de methode a garder hors Employe: creation et validation de demandes (logique metier + requetes).
   - Les requetes SQL sont isolees dans EmployeDAO et DemandeDAO, pas dans les classes metier.
4. Evolutivite
   - Ajouter un nouveau type (formation, teletravail, mission) = nouvelle sous-classe + ajout dans le CHECK SQL.
   - Modifications:
     - Modele objet: nouvelle classe, eventuelle regle de jours_a_deduire().
     - Base: mise a jour de la contrainte CHECK (ou table de reference).
     - DAO: pas de changement majeur si on garde type_conge en texte.
5. Lien avec les concepts du cours
   - Encapsulation: attributs proteges et acces via proprietes/methodes.
   - Heritage: classes Conge* heritent de DemandeConge.
   - Polymorphisme: jours_a_deduire() utilise de facon uniforme.
   - SQLite rend les donnees persistantes et realistes pour un contexte d'entreprise.

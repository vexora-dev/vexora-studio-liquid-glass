# Vexora Studio — plateforme web + dashboard

Plateforme Django en français, construite à partir de l'offre de services Vexora Studio et de la palette fournie.

## Modules inclus
- Site vitrine responsive : présentation, 9 expertises, méthode, portfolio, formulaire de contact.
- Dashboard privé : indicateurs, projets récents, prospects, tâches et aperçu financier.
- CRM : prospects, clients enrichis, opportunités/pipeline, activités et relances.
- Facturation : TVA configurable par document, paiements partiels, soldes restants, statuts de facture et suivi des retards.
- Dépenses : saisie par catégorie et aperçu de marge indicative.
- Gestion de contenu : services, portfolio, logos partenaires, catalogues téléchargeables et produits.
- Gestion CRUD : ajout, modification, recherche et suppression des principaux enregistrements.
- Administration Django : messages entrants et gestion avancée de toutes les données.
- Paramètres du site depuis le dashboard : identité, logo, accroche, coordonnées, site web et réseaux sociaux.
- Interface professionnelle harmonisée autour de la palette officielle #F5F5F7 / #1D1D1F / #AAAAAA / #007AFF.
- Devis et factures imprimables / exportables en PDF depuis le navigateur, avec lignes détaillées, TVA et montants calculés.
- Galerie, produits, catalogues et logos partenaires administrables depuis le dashboard.
- Base SQLite pour démarrer rapidement.

## Police de caractères — Gilroy
- Gilroy est défini comme police globale du site public, du dashboard, des formulaires et des documents imprimables.
- La police étant soumise à licence, les fichiers WOFF2 ne sont pas inclus dans l'archive.
- Pour activer Gilroy sur tous les appareils, placez vos fichiers licenciés dans `static/fonts/` avec les noms indiqués dans `static/fonts/README.txt`.
- Sans ces fichiers, le navigateur utilise une police sans-serif de remplacement.

## Installation locale
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations studio
python manage.py migrate
python manage.py seed_services
python manage.py createsuperuser
python manage.py runserver
```
Site : http://127.0.0.1:8000/  
Dashboard : http://127.0.0.1:8000/dashboard/  
Administration : http://127.0.0.1:8000/admin/

## Première configuration
1. Connectez-vous à `/admin/`.
2. Les 9 services de l'offre sont ajoutés automatiquement par `seed_services` (relancez cette commande si nécessaire).
3. Ouvrez **Dashboard → Paramètres du site** pour renseigner le logo, les contacts et les réseaux sociaux.
4. Ajoutez vos clients, projets, portfolio, devis et factures.
5. Gérez les catalogues, les produits, les logos des entreprises partenaires et les réalisations depuis les rubriques correspondantes.
4. Les messages envoyés depuis le site sont visibles dans l'administration Django (`Site messages`).

## Avant mise en production
- Remplacer `SECRET_KEY`, désactiver `DEBUG`, configurer `ALLOWED_HOSTS`.
- Configurer HTTPS, sauvegardes, base PostgreSQL et stockage média.
- Ajouter une politique de confidentialité et les mentions légales.
- Mettre en place les modèles PDF de devis/factures, numérotation légale, taxes et règles comptables locales avant usage officiel.
- Configurer un serveur e-mail pour les notifications.
- Le dashboard est protégé par authentification Django. Créez un compte administrateur avec `createsuperuser`.

## Palette
- Blanc cassé : `#F5F5F7`
- Noir : `#1D1D1F`
- Gris : `#AAAAAA`
- Bleu accent : `#007AFF`

## Mise à jour depuis la version précédente
Après remplacement des fichiers du projet, exécutez :
```bash
python manage.py makemigrations studio
python manage.py migrate
```
Les nouveaux modules de facturation sont une base de gestion commerciale : avant émission officielle, configurez les mentions légales, numérotation, taxes applicables et règles comptables algériennes avec votre comptable. Les documents imprimables sont prévus via la fonction Imprimer du navigateur (puis Enregistrer en PDF). Faites valider les mentions, la numérotation, la fiscalité et les obligations comptables algériennes avant toute émission officielle.

## Facturation enrichie
- Fiche facture avec lignes de prestations (description, quantité, unité, prix unitaire).
- TVA paramétrable par facture et calcul HT/TVA/TTC.
- Historique de paiements, paiements partiels et solde restant.
- Aperçu imprimable via le navigateur (Imprimer > Enregistrer en PDF).
- Saisie des dépenses et vue synthétique des encaissements/impayés.

Depuis les listes Devis ou Factures, ouvrez **Détails** pour saisir les lignes puis **Imprimer / PDF**. Le total HT est recalculé automatiquement à partir des lignes enregistrées. La TVA et le TTC sont ensuite recalculés à partir du total HT.

## Personnalisation et contenu
Le menu **Dashboard → Paramètres du site** permet de modifier les informations de marque, le logo, les textes principaux, les coordonnées et les liens sociaux. Les modules **Partenaires**, **Catalogues**, **Portfolio** et **Produits** gèrent les médias affichés sur le site. Les modifications de modèles nécessitent `python manage.py makemigrations studio` puis `python manage.py migrate`.


## Navigation multi-pages et prototypes
Le site public dispose désormais de pages distinctes : Accueil, Expertises, Méthode, Réalisations, Catalogues, Produits et Contact. Les pages Réalisations, Catalogues et Produits affichent des prototypes de démonstration lorsque la base ne contient pas encore de contenu publié. Remplacez ces exemples par les créations, catalogues et produits réels depuis le dashboard.

## Devis et factures détaillés
Chaque devis et facture accepte plusieurs lignes (description, quantité, unité, prix unitaire). Le total HT se recalcule après enregistrement des lignes, puis TVA et TTC sont calculés à partir de ce montant. Cinq lignes vides sont proposées au départ pour accélérer la saisie. Les paiements partiels et soldes sont conservés dans le suivi des factures.

## Police Gilroy
La famille Gilroy est déclarée globalement. Les fichiers de police sous licence ne sont pas fournis dans le ZIP : ajoutez les WOFF2 décrits dans `static/fonts/README.txt` pour activer les formes exactes de Gilroy.

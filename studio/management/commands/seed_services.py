from django.core.management.base import BaseCommand
from studio.models import Service
DATA = [
("Branding & identité visuelle","Votre image, notre passion.","Logo, charte graphique, naming, papeterie, brand book et repositionnement."),
("Design graphique","Des designs qui parlent pour vous.","Affiches, flyers, brochures, catalogues, cartes de visite et visuels digitaux."),
("Signalétique & panneaux publicitaires","Attirez les regards, 24h/24.","Panneaux lumineux, enseignes LED, écrans vidéo, totems et signalétique intérieure."),
("Habillage de supports","Chaque surface devient un média.","Covering véhicules, vitrines, façades, stands et espaces intérieurs."),
("Production vidéo","Montrez ce que les mots ne peuvent pas dire.","Films d'entreprise, publicités, teasers, interviews, événements et motion design."),
("Événementiel & organisation","Vous imaginez, nous réalisons.","Lancements, salons, inaugurations, team building et logistique événementielle."),
("Marketing digital","Soyez visible là où tout le monde regarde.","Réseaux sociaux, campagnes sponsorisées, e-mailing, stratégie et suivi des résultats."),
("Solutions Web","Votre vitrine ouverte 24h/24 sur le monde.","Sites vitrine, e-commerce, landing pages, hébergement, SEO et maintenance."),
("Impression grand & petit format","Impression de qualité, impact garanti.","Supports imprimés, bâches, stickers, supports rigides et objets publicitaires."),
]
class Command(BaseCommand):
    help = "Ajoute les neuf domaines de services Vexora Studio."
    def handle(self, *args, **kwargs):
        for i,(title,tagline,description) in enumerate(DATA,1):
            Service.objects.update_or_create(title=title, defaults={"tagline":tagline,"description":description,"order":i,"is_featured":True})
        self.stdout.write(self.style.SUCCESS("Les 9 services Vexora Studio sont prêts."))

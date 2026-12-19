from django.db import models
from django.utils import timezone

class Service(models.Model):
    title = models.CharField(max_length=140)
    tagline = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)
    is_featured = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ["order", "title"]
    def __str__(self): return self.title

class Lead(models.Model):
    STATUS = [("new","Nouveau"),("contacted","Contacté"),("qualified","Qualifié"),("won","Converti"),("lost","Perdu")]
    name = models.CharField("Nom / entreprise", max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField("Téléphone", max_length=40, blank=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True)
    source = models.CharField("Source", max_length=100, blank=True)
    status = models.CharField("Statut", max_length=20, choices=STATUS, default="new")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Client(models.Model):
    TYPE = [("company","Entreprise"),("individual","Particulier"),("institution","Institution")]
    name = models.CharField("Nom / entreprise", max_length=160)
    contact_name = models.CharField("Personne à contacter", max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField("Téléphone", max_length=40, blank=True)
    address = models.CharField("Adresse", max_length=240, blank=True)
    tax_id = models.CharField("NIF / identifiant fiscal", max_length=80, blank=True)
    client_type = models.CharField("Type", max_length=20, choices=TYPE, default="company")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Project(models.Model):
    STATUS = [("brief","Brief"),("design","Création"),("production","Production"),("review","Validation"),("done","Terminé"),("paused","En pause")]
    title = models.CharField("Nom du projet", max_length=180)
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField("Étape", max_length=20, choices=STATUS, default="brief")
    progress = models.PositiveIntegerField("Progression (%)", default=0)
    budget = models.DecimalField("Budget (DZD)", max_digits=14, decimal_places=2, default=0)
    deadline = models.DateField("Date limite", null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Quote(models.Model):
    STATUS = [("draft","Brouillon"),("sent","Envoyé"),("accepted","Accepté"),("rejected","Refusé")]
    reference = models.CharField(max_length=40, unique=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    subject = models.CharField("Objet", max_length=180)
    amount = models.DecimalField("Montant HT (DZD)", max_digits=14, decimal_places=2)
    tax_rate = models.DecimalField("TVA (%)", max_digits=5, decimal_places=2, default=19)
    status = models.CharField("Statut", max_length=20, choices=STATUS, default="draft")
    issue_date = models.DateField("Date d'émission")
    valid_until = models.DateField("Valable jusqu'au", null=True, blank=True)
    notes = models.TextField(blank=True)
    @property
    def tax_amount(self): return self.amount * self.tax_rate / 100
    @property
    def total_ttc(self): return self.amount + self.tax_amount
    def __str__(self): return self.reference

class Invoice(models.Model):
    STATUS = [("draft","Brouillon"),("unpaid","À payer"),("partial","Partiellement payée"),("paid","Payée"),("overdue","En retard"),("cancelled","Annulée")]
    reference = models.CharField(max_length=40, unique=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    subject = models.CharField("Objet", max_length=180)
    amount = models.DecimalField("Montant HT (DZD)", max_digits=14, decimal_places=2)
    tax_rate = models.DecimalField("TVA (%)", max_digits=5, decimal_places=2, default=19)
    status = models.CharField("Statut", max_length=20, choices=STATUS, default="unpaid")
    issue_date = models.DateField("Date d'émission")
    due_date = models.DateField("Échéance", null=True, blank=True)
    notes = models.TextField(blank=True)
    @property
    def tax_amount(self): return self.amount * self.tax_rate / 100
    @property
    def total_ttc(self): return self.amount + self.tax_amount
    @property
    def paid_amount(self): return self.payments.aggregate(v=models.Sum("amount"))["v"] or 0
    @property
    def balance(self): return self.total_ttc - self.paid_amount
    def refresh_status(self):
        if self.status in ("draft","cancelled"): return
        paid = self.paid_amount
        if paid >= self.total_ttc: self.status = "paid"
        elif paid > 0: self.status = "partial"
        elif self.due_date and self.due_date < timezone.localdate(): self.status = "overdue"
        else: self.status = "unpaid"
        self.save(update_fields=["status"])
    def __str__(self): return self.reference

class InvoiceLine(models.Model):
    invoice = models.ForeignKey(Invoice, related_name="lines", on_delete=models.CASCADE)
    description = models.CharField(max_length=220)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit = models.CharField(max_length=30, default="unité")
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    @property
    def total(self): return self.quantity * self.unit_price
    def __str__(self): return self.description

class Payment(models.Model):
    METHOD = [("cash","Espèces"),("transfer","Virement"),("cheque","Chèque"),("card","Carte"),("other","Autre")]
    invoice = models.ForeignKey(Invoice, related_name="payments", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    payment_date = models.DateField(default=timezone.localdate)
    method = models.CharField(max_length=20, choices=METHOD, default="transfer")
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.invoice.refresh_status()
    def delete(self, *args, **kwargs):
        invoice = self.invoice
        super().delete(*args, **kwargs)
        invoice.refresh_status()
    def __str__(self): return f"{self.invoice.reference} — {self.amount}"

class Expense(models.Model):
    CATEGORY = [("materials","Matières premières"),("production","Production"),("transport","Transport"),("rent","Loyer"),("salary","Salaires"),("marketing","Marketing"),("other","Autre")]
    title = models.CharField(max_length=180)
    category = models.CharField(max_length=20, choices=CATEGORY, default="other")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    expense_date = models.DateField(default=timezone.localdate)
    supplier = models.CharField(max_length=160, blank=True)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    def __str__(self): return self.title

class Opportunity(models.Model):
    STAGE = [("discovery","Découverte"),("proposal","Proposition"),("negotiation","Négociation"),("won","Gagnée"),("lost","Perdue")]
    title = models.CharField(max_length=180)
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    lead = models.ForeignKey(Lead, on_delete=models.SET_NULL, null=True, blank=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True)
    estimated_value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    stage = models.CharField(max_length=20, choices=STAGE, default="discovery")
    probability = models.PositiveIntegerField(default=20)
    expected_close = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Activity(models.Model):
    TYPE = [("call","Appel"),("meeting","Rendez-vous"),("email","E-mail"),("task","Tâche"),("note","Note")]
    title = models.CharField(max_length=180)
    activity_type = models.CharField(max_length=20, choices=TYPE, default="note")
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    lead = models.ForeignKey(Lead, on_delete=models.SET_NULL, null=True, blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Task(models.Model):
    PRIORITY = [("low","Basse"),("medium","Normale"),("high","Haute")]
    STATUS = [("todo","À faire"),("doing","En cours"),("done","Terminée")]
    title = models.CharField(max_length=180)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY, default="medium")
    status = models.CharField(max_length=10, choices=STATUS, default="todo")
    due_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    def __str__(self): return self.title

class Partner(models.Model):
    name = models.CharField(max_length=160)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="partners/", blank=True, null=True)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    def __str__(self): return self.name

class Catalog(models.Model):
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    cover = models.ImageField(upload_to="catalogs/", blank=True, null=True)
    file = models.FileField(upload_to="catalogs/files/", blank=True, null=True)
    category = models.CharField(max_length=100, blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Product(models.Model):
    title = models.CharField(max_length=180)
    reference = models.CharField(max_length=80, blank=True)
    category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class PortfolioItem(models.Model):
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="portfolio/", blank=True, null=True)
    project_url = models.URLField(blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class SiteMessage(models.Model):
    name = models.CharField(max_length=140)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    service = models.CharField(max_length=140, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    def __str__(self): return f"{self.name} — {self.created_at:%d/%m/%Y}"

class SiteSettings(models.Model):
    """Single editable source of truth for public site identity and contact details."""
    brand_name = models.CharField(max_length=120, default="Vexora Studio")
    tagline = models.CharField(max_length=220, default="L'impact visuel commence ici.", blank=True)
    logo = models.ImageField(upload_to="site/", blank=True, null=True)
    email = models.EmailField(default="studiovexora@gmail.com", blank=True)
    phone = models.CharField(max_length=60, default="+213 0 794 847 940", blank=True)
    address = models.CharField(max_length=240, default="Alger Plage, Bordj El Bahri, Algérie", blank=True)
    website = models.URLField(default="https://vexora.com", blank=True)
    instagram = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    tiktok = models.URLField(blank=True)
    whatsapp = models.CharField(max_length=60, blank=True)
    hero_title = models.CharField(max_length=220, default="Donnez une dimension nouvelle à votre marque.")
    hero_text = models.TextField(default="De l'idée à l'impact. Nous imaginons, créons et déployons votre communication sur tous les terrains : physique et digital.", blank=True)
    footer_text = models.CharField(max_length=220, default="L'impact visuel commence ici.", blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuration du site"
        verbose_name_plural = "Configuration du site"

    def __str__(self):
        return self.brand_name

    @classmethod
    def current(cls):
        obj = cls.objects.order_by("pk").first()
        if obj:
            return obj
        return cls.objects.create()

class QuoteLine(models.Model):
    quote = models.ForeignKey(Quote, related_name="lines", on_delete=models.CASCADE)
    description = models.CharField(max_length=220)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit = models.CharField(max_length=30, default="unité")
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    @property
    def total(self):
        return self.quantity * self.unit_price
    def __str__(self):
        return self.description

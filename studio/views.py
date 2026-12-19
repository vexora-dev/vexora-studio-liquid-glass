from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count
from django.utils import timezone
from django.http import HttpResponse
from .forms import InvoiceLineFormSet
from .models import *
from .forms import *

class StudioLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True
class StudioLogoutView(LogoutView):
    next_page = "home"

MODULES = {
    "prospects": ("Prospects", Lead, LeadForm, ["name","service","status","created_at"]),
    "clients": ("Clients", Client, ClientForm, ["name","email","phone","client_type"]),
    "projets": ("Projets", Project, ProjectForm, ["title","client","status","progress","deadline"]),
    "devis": ("Devis", Quote, QuoteForm, ["reference","client","subject","amount","tax_rate","status"]),
    "factures": ("Factures", Invoice, InvoiceForm, ["reference","client","subject","amount","tax_rate","status","due_date"]),
    "paiements": ("Paiements", Payment, PaymentForm, ["invoice","amount","payment_date","method","reference"]),
    "depenses": ("Dépenses", Expense, ExpenseForm, ["title","category","amount","expense_date","supplier"]),
    "opportunites": ("Opportunités CRM", Opportunity, OpportunityForm, ["title","client","stage","estimated_value","probability","expected_close"]),
    "activites": ("Activités CRM", Activity, ActivityForm, ["title","activity_type","client","due_at","completed"]),
    "taches": ("Tâches", Task, TaskForm, ["title","project","priority","status","due_date"]),
    "services": ("Services", Service, ServiceForm, ["title","tagline","is_featured","order"]),
    "portfolio": ("Portfolio", PortfolioItem, PortfolioItemForm, ["title","category","is_published","created_at"]),
    "partenaires": ("Partenaires", Partner, PartnerForm, ["name","website","is_published","order"]),
    "catalogues": ("Catalogues", Catalog, CatalogForm, ["title","category","is_published","created_at"]),
    "produits": ("Produits", Product, ProductForm, ["title","reference","category","price","is_published"]),
}
def home(request):
    return render(request, "studio/home.html", {
        "site_settings": SiteSettings.current(),
        "services": Service.objects.filter(is_featured=True),
        "works": PortfolioItem.objects.filter(is_published=True)[:6],
        "partners": Partner.objects.filter(is_published=True).order_by("order"),
        "catalogs": Catalog.objects.filter(is_published=True)[:6],
        "products": Product.objects.filter(is_published=True)[:8],
    })

def public_page(request, page):
    settings_obj = SiteSettings.current()
    config = {
        "services": ("Nos expertises", "Des solutions créatives, cohérentes et mesurables pour chaque point de contact de votre marque.", Service.objects.all(), "services"),
        "method": ("Notre méthode", "Un processus clair, de la première écoute à la livraison.", [], "method"),
        "portfolio": ("Nos réalisations", "Une sélection de concepts et de supports créés pour donner de la visibilité aux marques.", PortfolioItem.objects.filter(is_published=True), "portfolio"),
        "catalogs": ("Nos catalogues", "Consultez nos supports et ressources disponibles.", Catalog.objects.filter(is_published=True), "catalogs"),
        "products": ("Nos produits", "Des supports et objets publicitaires pour prolonger votre identité.", Product.objects.filter(is_published=True), "products"),
    }
    title, intro, items, kind = config[page]
    return render(request, "studio/public_page.html", {"site_settings": settings_obj, "page_title": title, "page_intro": intro, "items": items, "kind": kind})


def contact(request):
    if request.method == "POST":
        SiteMessage.objects.create(name=request.POST.get("name",""),email=request.POST.get("email",""),
            phone=request.POST.get("phone",""),service=request.POST.get("service",""),message=request.POST.get("message",""))
        messages.success(request, "Merci. Votre demande a bien été envoyée.")
        return redirect("contact")
    return render(request, "studio/contact.html", {"site_settings": SiteSettings.current()})
@login_required
def dashboard(request):
    today = timezone.localdate()
    invoices = Invoice.objects.exclude(status__in=["draft","cancelled"])
    paid_total = Payment.objects.aggregate(v=Sum("amount"))["v"] or 0
    invoiced_total = sum((i.total_ttc for i in invoices), 0)
    outstanding = sum((i.balance for i in invoices), 0)
    expenses_total = Expense.objects.aggregate(v=Sum("amount"))["v"] or 0
    context = {
        "lead_count": Lead.objects.count(), "client_count": Client.objects.count(),
        "project_count": Project.objects.exclude(status="done").count(),
        "task_count": Task.objects.exclude(status="done").count(),
        "revenue": paid_total, "pending": outstanding, "expenses_total": expenses_total,
        "margin_estimate": paid_total-expenses_total, "invoiced_total": invoiced_total,
        "overdue_count": Invoice.objects.filter(status="overdue").count(),
        "opportunity_count": Opportunity.objects.exclude(stage__in=["won","lost"]).count(),
        "pipeline_value": Opportunity.objects.exclude(stage__in=["won","lost"]).aggregate(v=Sum("estimated_value"))["v"] or 0,
        "recent_projects": Project.objects.select_related("client").order_by("-created_at")[:6],
        "recent_leads": Lead.objects.order_by("-created_at")[:5],
        "tasks": Task.objects.exclude(status="done").order_by("due_date")[:6],
        "recent_invoices": Invoice.objects.select_related("client").order_by("-issue_date")[:5],
        "messages_count": SiteMessage.objects.filter(is_read=False).count(),
        "activities": Activity.objects.filter(completed=False).order_by("due_at")[:5],
        "site_settings": SiteSettings.current(),
    }
    return render(request, "studio/dashboard.html", context)
@login_required
def module_list(request, module):
    if module not in MODULES: return redirect("dashboard")
    title, model, form_class, fields = MODULES[module]
    qs = model.objects.all().order_by("-pk")
    query = request.GET.get("q","").strip()
    if query:
        from django.db.models import Q
        searchable = [f.name for f in model._meta.fields if f.get_internal_type() in ("CharField","TextField","EmailField")]
        condition = Q()
        for field in searchable: condition |= Q(**{f"{field}__icontains":query})
        qs = qs.filter(condition)
    return render(request,"studio/module_list.html",{"module":module,"title":title,"items":qs,"fields":fields})
@login_required
def module_create(request,module): return module_form(request,module)
@login_required
def module_update(request,module,pk): return module_form(request,module,pk)
def module_form(request,module,pk=None):
    if module not in MODULES: return redirect("dashboard")
    title,model,form_class,fields=MODULES[module]
    instance=get_object_or_404(model,pk=pk) if pk else None
    form=form_class(request.POST or None,request.FILES or None,instance=instance)
    if request.method=="POST" and form.is_valid():
        form.save(); messages.success(request,"Enregistrement effectué.")
        return redirect("module_list",module=module)
    return render(request,"studio/module_form.html",{"module":module,"title":title,"form":form,"editing":bool(instance)})
@login_required
def module_delete(request,module,pk):
    if module not in MODULES: return redirect("dashboard")
    title,model,form_class,fields=MODULES[module]
    obj=get_object_or_404(model,pk=pk)
    if request.method=="POST":
        obj.delete(); messages.success(request,"Élément supprimé.")
        return redirect("module_list",module=module)
    return render(request,"studio/confirm_delete.html",{"object":obj,"module":module,"title":title})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("client"), pk=pk)
    formset = InvoiceLineFormSet(request.POST or None, instance=invoice)
    if request.method == "POST" and formset.is_valid():
        formset.save()
        from decimal import Decimal
        invoice.amount = sum((line.total for line in invoice.lines.all()), Decimal("0.00"))
        invoice.save(update_fields=["amount"])
        invoice.refresh_status()
        messages.success(request, "Les lignes ont été enregistrées et le total HT recalculé.")
        return redirect("invoice_detail", pk=invoice.pk)
    return render(request, "studio/invoice_detail.html", {"invoice": invoice, "formset": formset})

@login_required
def invoice_print(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("client"), pk=pk)
    return render(request, "studio/invoice_print.html", {"invoice": invoice, "site_settings": SiteSettings.current()})


@login_required
def site_settings(request):
    settings_obj = SiteSettings.current()
    form = SiteSettingsForm(request.POST or None, request.FILES or None, instance=settings_obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Les informations du site ont été mises à jour.")
        return redirect("site_settings")
    return render(request, "studio/site_settings.html", {"form": form})

@login_required
def quote_detail(request, pk):
    quote = get_object_or_404(Quote.objects.select_related("client"), pk=pk)
    formset = QuoteLineFormSet(request.POST or None, instance=quote)
    if request.method == "POST" and formset.is_valid():
        formset.save()
        from decimal import Decimal
        quote.amount = sum((line.total for line in quote.lines.all()), Decimal("0.00"))
        quote.save(update_fields=["amount"])
        messages.success(request, "Les lignes ont été enregistrées et le total HT recalculé.")
        return redirect("quote_detail", pk=quote.pk)
    return render(request, "studio/quote_detail.html", {"quote": quote, "formset": formset})

@login_required
def quote_print(request, pk):
    quote = get_object_or_404(Quote.objects.select_related("client"), pk=pk)
    return render(request, "studio/quote_print.html", {"quote": quote, "site_settings": SiteSettings.current()})

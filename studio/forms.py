from django import forms
from .models import (Lead, Client, Project, Quote, Invoice, Task, Service, PortfolioItem,
                     Opportunity, Activity, Payment, Expense, Partner, Catalog, Product)
class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "field-control"
class LeadForm(StyledModelForm):
    class Meta: model=Lead; fields="__all__"
class ClientForm(StyledModelForm):
    class Meta: model=Client; fields="__all__"
class ProjectForm(StyledModelForm):
    class Meta: model=Project; fields="__all__"
class QuoteForm(StyledModelForm):
    class Meta: model=Quote; fields="__all__"
class InvoiceForm(StyledModelForm):
    class Meta: model=Invoice; fields="__all__"
class TaskForm(StyledModelForm):
    class Meta: model=Task; fields="__all__"
class ServiceForm(StyledModelForm):
    class Meta: model=Service; fields="__all__"
class PortfolioItemForm(StyledModelForm):
    class Meta: model=PortfolioItem; fields="__all__"
class OpportunityForm(StyledModelForm):
    class Meta: model=Opportunity; fields="__all__"
class ActivityForm(StyledModelForm):
    class Meta: model=Activity; fields="__all__"
class PaymentForm(StyledModelForm):
    class Meta: model=Payment; fields="__all__"
class ExpenseForm(StyledModelForm):
    class Meta: model=Expense; fields="__all__"
class PartnerForm(StyledModelForm):
    class Meta: model=Partner; fields="__all__"
class CatalogForm(StyledModelForm):
    class Meta: model=Catalog; fields="__all__"
class ProductForm(StyledModelForm):
    class Meta: model=Product; fields="__all__"

from django.forms import inlineformset_factory
from .models import InvoiceLine
class InvoiceLineForm(StyledModelForm):
    class Meta:
        model = InvoiceLine
        fields = ["description", "quantity", "unit", "unit_price"]
InvoiceLineFormSet = inlineformset_factory(Invoice, InvoiceLine, form=InvoiceLineForm, extra=5, can_delete=True)

from .models import SiteSettings
class SiteSettingsForm(StyledModelForm):
    class Meta:
        model = SiteSettings
        exclude = ["updated_at"]
from .models import QuoteLine
class QuoteLineForm(StyledModelForm):
    class Meta:
        model = QuoteLine
        fields = ["description", "quantity", "unit", "unit_price"]
QuoteLineFormSet = inlineformset_factory(Quote, QuoteLine, form=QuoteLineForm, extra=5, can_delete=True)

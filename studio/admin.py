from django.contrib import admin
from .models import *
for model in [Service,Lead,Client,Project,Quote,Invoice,InvoiceLine,Payment,Expense,
              Opportunity,Activity,Task,Partner,Catalog,Product,PortfolioItem,SiteMessage,SiteSettings,QuoteLine]:
    admin.site.register(model)
admin.site.site_header="Vexora Studio — Administration"
admin.site.site_title="Vexora Studio"
admin.site.index_title="Gestion de l'agence"

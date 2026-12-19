from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from studio import views
urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", views.StudioLoginView.as_view(), name="login"),
    path("accounts/logout/", views.StudioLogoutView.as_view(), name="logout"),
    path("", views.home, name="home"),
    path("contact/", views.contact, name="contact"),
    path("expertises/", views.public_page, {"page": "services"}, name="public_services"),
    path("methode/", views.public_page, {"page": "method"}, name="public_method"),
    path("realisations/", views.public_page, {"page": "portfolio"}, name="public_portfolio"),
    path("catalogues/", views.public_page, {"page": "catalogs"}, name="public_catalogs"),
    path("produits/", views.public_page, {"page": "products"}, name="public_products"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/parametres-site/", views.site_settings, name="site_settings"),
    path("dashboard/facture/<int:pk>/", views.invoice_detail, name="invoice_detail"),
    path("dashboard/devis/<int:pk>/", views.quote_detail, name="quote_detail"),
    path("dashboard/devis/<int:pk>/imprimer/", views.quote_print, name="quote_print"),
    path("dashboard/facture/<int:pk>/imprimer/", views.invoice_print, name="invoice_print"),
    path("dashboard/<str:module>/", views.module_list, name="module_list"),
    path("dashboard/<str:module>/ajouter/", views.module_create, name="module_create"),
    path("dashboard/<str:module>/<int:pk>/modifier/", views.module_update, name="module_update"),
    path("dashboard/<str:module>/<int:pk>/supprimer/", views.module_delete, name="module_delete"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

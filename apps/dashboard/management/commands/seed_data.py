"""
Commande de peuplement (DML) de la base de données BOMBAA.

Génère un jeu de données de test réaliste et cohérent pour tous les
modèles du projet, en respectant l'ordre des dépendances et les
contraintes d'intégrité (clés étrangères, unique_together, check
constraints, composite primary keys).

Usage :
    python manage.py seed_data          # peuplement complet
    python manage.py seed_data --clear  # supprime les données existantes avant

Le fichier est idempotent : il utilise get_or_create partout où
possible pour pouvoir être relancé en toute sécurité.
"""

from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.accounts.models import Role, Permission, UserRole, RolePermission
from apps.geography.models import Currency, Country
from apps.catalog.models import (
    Category, Brand, Product, ProductImage, ProductCategory,
    Attribute, AttributeValue, ProductVariant, VariantAttributeValue,
)
from apps.stocks.models import Stock, StockMovement
from apps.addresses.models import Address
from apps.cart.models import Cart, CartItem
from apps.wishlist.models import Wishlist, WishlistItem
from apps.payments.models import PaymentMethod, Payment, Transaction
from apps.promotions.models import Promotion, Coupon
from apps.orders.models import Order, OrderAddress, OrderItem
from apps.shipping.models import ShippingZone, ShippingMethod, ShippingRate, Delivery
from apps.reviews.models import Review, ReviewImage
from apps.notifications.models import Notification, NotificationPreference
from apps.support.models import FaqEntry, SupportTicket, SupportMessage, SupportEvent
from apps.returns.models import ReturnRequest, ReturnItem, Refund
from apps.audit.models import AuditLog

ZERO = Decimal("0.00")
ONE_HUNDRED = Decimal("100.00")

User = get_user_model()


class Command(BaseCommand):
    help = "Peuple la base de données avec des données de test BOMBAA."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Supprime les données existantes avant le peuplement.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.clear_data()

        with transaction.atomic():
            self.stdout.write("🔧 Peuplement de la base de données BOMBAA...")
            self.seed_currencies_countries()
            self.seed_permissions_roles()
            self.seed_users()
            self.seed_addresses()
            self.seed_categories_brands()
            self.seed_products_variants_stocks()
            self.seed_payment_methods()
            self.seed_carts_wishlists()
            self.seed_promotions_coupons()
            self.seed_orders_payments_shipping()
            self.seed_reviews_notifications()
            self.seed_support_returns_audit()

        self.stdout.write(
            self.style.SUCCESS("✅ Peuplement terminé avec succès.")
        )
        self.print_summary()

    # ------------------------------------------------------------------
    # Nettoyage
    # ------------------------------------------------------------------
    def clear_data(self):
        self.stdout.write("🗑  Suppression des données existantes...")
        # Ordre respectant les contraintes on_delete=PROTECT :
        # on supprime d'abord les objets référencés par une PROTECT,
        # puis les objets qui les référencent.
        AuditLog.objects.all().delete()
        Refund.objects.all().delete()
        ReturnItem.objects.all().delete()
        ReturnRequest.objects.all().delete()
        SupportEvent.objects.all().delete()
        SupportMessage.objects.all().delete()
        SupportTicket.objects.all().delete()
        FaqEntry.objects.all().delete()
        NotificationPreference.objects.all().delete()
        Notification.objects.all().delete()
        ReviewImage.objects.all().delete()
        Review.objects.all().delete()
        Delivery.objects.all().delete()
        ShippingRate.objects.all().delete()
        ShippingMethod.objects.all().delete()
        ShippingZone.objects.all().delete()
        Transaction.objects.all().delete()
        Payment.objects.all().delete()
        OrderItem.objects.all().delete()
        OrderAddress.objects.all().delete()
        Order.objects.all().delete()
        Coupon.objects.all().delete()
        Promotion.objects.all().delete()
        WishlistItem.objects.all().delete()
        Wishlist.objects.all().delete()
        CartItem.objects.all().delete()
        Cart.objects.all().delete()
        StockMovement.objects.all().delete()
        Stock.objects.all().delete()
        VariantAttributeValue.objects.all().delete()
        ProductVariant.objects.all().delete()
        AttributeValue.objects.all().delete()
        Attribute.objects.all().delete()
        ProductCategory.objects.all().delete()
        ProductImage.objects.all().delete()
        Product.objects.all().delete()
        Brand.objects.all().delete()
        Category.objects.all().delete()
        Address.objects.all().delete()
        UserRole.objects.all().delete()
        RolePermission.objects.all().delete()
        Permission.objects.all().delete()
        Role.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()
        Country.objects.all().delete()
        Currency.objects.all().delete()

    # ------------------------------------------------------------------
    # 1. Devises et pays
    # ------------------------------------------------------------------
    def seed_currencies_countries(self):
        self.stdout.write("💱 Devises et pays...")

        xof, _ = Currency.objects.get_or_create(
            code="XOF",
            defaults={
                "name": "Franc CFA",
                "symbol": "FCFA",
                "exchange_rate": Decimal("1.000000"),
                "is_base": True,
                "is_active": True,
            },
        )

        eur, _ = Currency.objects.get_or_create(
            code="EUR",
            defaults={
                "name": "Euro",
                "symbol": "€",
                "exchange_rate": Decimal("655.957000"),
                "is_base": False,
                "is_active": True,
            },
        )

        usd, _ = Currency.objects.get_or_create(
            code="USD",
            defaults={
                "name": "Dollar américain",
                "symbol": "$",
                "exchange_rate": Decimal("600.000000"),
                "is_base": False,
                "is_active": True,
            },
        )

        countries_data = [
            {
                "name": "Togo",
                "code": "TG",
                "phone_code": "+228",
                "currency": xof,
            },
            {
                "name": "Sénégal",
                "code": "SN",
                "phone_code": "+221",
                "currency": xof,
            },
            {
                "name": "Côte d'Ivoire",
                "code": "CI",
                "phone_code": "+225",
                "currency": xof,
            },
            {
                "name": "Bénin",
                "code": "BJ",
                "phone_code": "+229",
                "currency": xof,
            },
            {
                "name": "France",
                "code": "FR",
                "phone_code": "+33",
                "currency": eur,
            },
            {
                "name": "États-Unis",
                "code": "US",
                "phone_code": "+1",
                "currency": usd,
            },
        ]

        self.countries = {}
        for data in countries_data:
            country, _ = Country.objects.get_or_create(
                code=data["code"],
                defaults=data,
            )
            self.countries[data["code"]] = country

        self.currencies = {"XOF": xof, "EUR": eur, "USD": usd}

    # ------------------------------------------------------------------
    # 2. Permissions et rôles
    # ------------------------------------------------------------------
    def seed_permissions_roles(self):
        self.stdout.write("🔐 Permissions et rôles...")

        permissions_data = [
            ("view_catalog", "Consulter le catalogue"),
            ("manage_catalog", "Gérer le catalogue"),
            ("view_orders", "Consulter les commandes"),
            ("manage_orders", "Gérer les commandes"),
            ("view_payments", "Consulter les paiements"),
            ("manage_payments", "Gérer les paiements"),
            ("view_users", "Consulter les utilisateurs"),
            ("manage_users", "Gérer les utilisateurs"),
            ("view_shipping", "Consulter l'expédition"),
            ("manage_shipping", "Gérer l'expédition"),
            ("view_support", "Consulter le support"),
            ("manage_support", "Gérer le support"),
            ("view_reports", "Consulter les rapports"),
            ("manage_stock", "Gérer le stock"),
            ("moderate_reviews", "Modérer les avis"),
        ]

        self.permissions = {}
        for codename, name in permissions_data:
            perm, _ = Permission.objects.get_or_create(
                name=codename,
                defaults={"description": name},
            )
            self.permissions[codename] = perm

        roles_data = [
            {
                "name": "Client",
                "description": "Utilisateur classique de la boutique",
                "permissions": ["view_catalog"],
            },
            {
                "name": "Vendeur",
                "description": "Gère ses produits et ses commandes",
                "permissions": [
                    "view_catalog", "manage_catalog", "view_orders",
                ],
            },
            {
                "name": "Gestionnaire",
                "description": "Gère les commandes, paiements et stock",
                "permissions": [
                    "view_catalog", "manage_catalog", "view_orders",
                    "manage_orders", "view_payments", "manage_payments",
                    "manage_stock", "view_shipping", "manage_shipping",
                ],
            },
            {
                "name": "Support",
                "description": "Service client : tickets et retours",
                "permissions": [
                    "view_orders", "view_support", "manage_support",
                    "view_payments", "moderate_reviews",
                ],
            },
            {
                "name": "Administrateur",
                "description": "Accès complet à la plateforme",
                "permissions": [p[0] for p in permissions_data],
            },
        ]

        self.roles = {}
        for role_data in roles_data:
            role, _ = Role.objects.get_or_create(
                name=role_data["name"],
                defaults={"description": role_data["description"]},
            )
            self.roles[role_data["name"]] = role

            for codename in role_data["permissions"]:
                RolePermission.objects.get_or_create(
                    role=role,
                    permission=self.permissions[codename],
                )

    # ------------------------------------------------------------------
    # 3. Utilisateurs
    # ------------------------------------------------------------------
    def seed_users(self):
        self.stdout.write("👥 Utilisateurs...")

        users_data = [
            # Administrateur
            {
                "first_name": "Admin",
                "last_name": "Bomba",
                "email": "admin@bombaa.com",
                "phone": "+22890000000",
                "password": "Admin123!",
                "roles": ["Administrateur"],
                "is_staff": True,
                "is_superuser": True,
            },
            # Gestionnaires
            {
                "first_name": "Koffi",
                "last_name": "Mensah",
                "email": "koffi.mensah@bombaa.com",
                "phone": "+22890111111",
                "password": "Gestion123!",
                "roles": ["Gestionnaire"],
                "is_staff": True,
            },
            {
                "first_name": "Ama",
                "last_name": "Djigbé",
                "email": "ama.djigbe@bombaa.com",
                "phone": "+22890222222",
                "password": "Gestion123!",
                "roles": ["Gestionnaire"],
                "is_staff": True,
            },
            # Support
            {
                "first_name": "Sélom",
                "last_name": "Assogba",
                "email": "selom.assogba@bombaa.com",
                "phone": "+22890333333",
                "password": "Support123!",
                "roles": ["Support"],
                "is_staff": True,
            },
            # Vendeurs
            {
                "first_name": "Yawa",
                "last_name": "Akakpo",
                "email": "yawa.akakpo@boutique.tg",
                "phone": "+22890444444",
                "password": "Vendeur123!",
                "roles": ["Vendeur"],
            },
            {
                "first_name": "Komlan",
                "last_name": "Ameyi",
                "email": "komlan.ameyi@boutique.tg",
                "phone": "+22890555555",
                "password": "Vendeur123!",
                "roles": ["Vendeur"],
            },
            # Clients
            {
                "first_name": "Esso",
                "last_name": "Lawson",
                "email": "son@yaw.tg",
                "phone": "+22891111111",
                "password": "Client123!",
                "roles": ["Client"],
            },
            {
                "first_name": "Mawuli",
                "last_name": "Kpotosu",
                "email": "mawuli.kpotosu@gmail.com",
                "phone": "+22892222222",
                "password": "Client123!",
                "roles": ["Client"],
            },
            {
                "first_name": "Afui",
                "last_name": "Seka",
                "email": "afui.seka@yahoo.fr",
                "phone": "+22893333333",
                "password": "Client123!",
                "roles": ["Client"],
            },
            {
                "first_name": "Zinab",
                "last_name": "Touré",
                "email": "z.toure@outlook.com",
                "phone": "+221700000001",
                "password": "Client123!",
                "roles": ["Client"],
            },
            {
                "first_name": "Fatou",
                "last_name": "Diop",
                "email": "fatou.diop@orange.sn",
                "phone": "+221770000002",
                "password": "Client123!",
                "roles": ["Client"],
            },
            {
                "first_name": "Jean",
                "last_name": "Kouassi",
                "email": "jean.kouassi@mtm.ci",
                "phone": "+225070000003",
                "password": "Client123!",
                "roles": ["Client"],
            },
        ]

        self.users = {}
        for udata in users_data:
            user, created = User.objects.get_or_create(
                email=udata["email"],
                defaults={
                    "first_name": udata["first_name"],
                    "last_name": udata["last_name"],
                    "phone": udata["phone"],
                    "is_staff": udata.get("is_staff", False),
                    "is_superuser": udata.get("is_superuser", False),
                    "is_active": True,
                },
            )
            if created:
                user.set_password(udata["password"])

            user.save()
            self.users[udata["email"]] = user

            for role_name in udata["roles"]:
                UserRole.objects.get_or_create(
                    user=user,
                    role=self.roles[role_name],
                )

    # ------------------------------------------------------------------
    # 4. Adresses
    # ------------------------------------------------------------------
    def seed_addresses(self):
        self.stdout.write("📍 Adresses...")

        addresses_data = [
            {
                "user_email": "son@yaw.tg",
                "label": "Domicile",
                "first_name": "Esso",
                "last_name": "Lawson",
                "phone": "+22891111111",
                "line1": "Quartier Kodjoviakopé",
                "line2": "Lot 125",
                "city": "Lomé",
                "state": "Maritime",
                "postal_code": "",
                "country_name": "Togo",
                "country_code": "TG",
                "is_default": True,
            },
            {
                "user_email": "mawuli.kpotosu@gmail.com",
                "label": "Bureau",
                "first_name": "Mawuli",
                "last_name": "Kpotosu",
                "phone": "+22892222222",
                "line1": "Boulevard du Mono",
                "line2": "Immeuble BTP, 3e étage",
                "city": "Lomé",
                "state": "Maritime",
                "postal_code": "",
                "country_name": "Togo",
                "country_code": "TG",
                "is_default": True,
            },
            {
                "user_email": "z.toure@outlook.com",
                "label": "Domicile",
                "first_name": "Zinab",
                "last_name": "Touré",
                "phone": "+221700000001",
                "line1": "Almadies",
                "line2": "Villa 45",
                "city": "Dakar",
                "state": "Dakar",
                "postal_code": "",
                "country_name": "Sénégal",
                "country_code": "SN",
                "is_default": True,
            },
            {
                "user_email": "fatou.diop@orange.sn",
                "label": "Magasin",
                "first_name": "Fatou",
                "last_name": "Diop",
                "phone": "+221770000002",
                "line1": "Marché Sandaga",
                "line2": "Allée C",
                "city": "Dakar",
                "state": "Dakar",
                "postal_code": "",
                "country_name": "Sénégal",
                "country_code": "SN",
                "is_default": True,
            },
            {
                "user_email": "jean.kouassi@mtm.ci",
                "label": "Appartement",
                "first_name": "Jean",
                "last_name": "Kouassi",
                "phone": "+225070000003",
                "line1": "Cocody les 2 Plateaux",
                "line2": "Résidence le Baobab",
                "city": "Abidjan",
                "state": "Lagunes",
                "postal_code": "",
                "country_name": "Côte d'Ivoire",
                "country_code": "CI",
                "is_default": True,
            },
        ]

        self.addresses = {}
        for adata in addresses_data:
            address, _ = Address.objects.get_or_create(
                user=self.users[adata["user_email"]],
                label=adata["label"],
                defaults={
                    "first_name": adata["first_name"],
                    "last_name": adata["last_name"],
                    "phone": adata["phone"],
                    "address_line_1": adata["line1"],
                    "address_line_2": adata["line2"],
                    "city": adata["city"],
                    "state": adata["state"],
                    "postal_code": adata["postal_code"],
                    "country": adata["country_name"],
                    "country_ref": self.countries[adata["country_code"]],
                    "is_default": adata["is_default"],
                },
            )
            key = f"{adata['user_email']}_{adata['label']}"
            self.addresses[key] = address

    # ------------------------------------------------------------------
    # 5. Catégories et marques
    # ------------------------------------------------------------------
    def seed_categories_brands(self):
        self.stdout.write("🏷  Catégories et marques...")

        brands_data = [
            ("Samsung", "Électronique coréenne", "https://cdn.bombaa.com/brands/samsung.png"),
            ("Apple", "Électronique américaine", "https://cdn.bombaa.com/brands/apple.png"),
            ("Nokia", "Téléphonie finlandaise", "https://cdn.bombaa.com/brands/nokia.png"),
            ("Dangote", "Cimenterie et consommation", "https://cdn.bombaa.com/brands/dangote.png"),
            ("Nescafé", "Café Nestlé", "https://cdn.bombaa.com/brands/nescafe.png"),
        ]

        self.brands = {}
        for name, desc, logo in brands_data:
            brand, _ = Brand.objects.get_or_create(
                name=name,
                defaults={"description": desc, "logo": logo, "is_active": True},
            )
            self.brands[name] = brand

        categories_data = [
            {"name": "Électroménager", "slug": "electromenager", "description": "Appareils pour la maison", "parent": None},
            {"name": "Téléphonie", "slug": "telephonie", "description": "Smartphones et accessoires", "parent": None},
            {"name": "Informatique", "slug": "informatique", "description": "Ordinateurs et périphériques", "parent": None},
            {"name": "Alimentation", "slug": "alimentation", "description": "Produits de consommation courante", "parent": None},
            {"name": "Mode", "slug": "mode", "description": "Vêtements et accessoires", "parent": None},
            # Sous-catégories
            {"name": "Grand électroménager", "slug": "grand-electromenager", "description": "Réfrigérateurs, lave-linge", "parent": "Électroménager"},
            {"name": "Petit électroménager", "slug": "petit-electromenager", "description": "Cafetières, mixeurs", "parent": "Électroménager"},
            {"name": "Smartphones", "slug": "smartphones", "description": "Téléphones mobiles", "parent": "Téléphonie"},
            {"name": "Ordinateurs portables", "slug": "ordinateurs-portables", "description": "Laptops", "parent": "Informatique"},
        ]

        self.categories = {}
        for cat_data in categories_data:
            parent_name = cat_data.pop("parent", None)
            parent = self.categories.get(parent_name) if parent_name else None
            cat_data["parent"] = parent
            category, _ = Category.objects.get_or_create(
                slug=cat_data["slug"],
                defaults=cat_data,
            )
            self.categories[cat_data["name"]] = category

    # ------------------------------------------------------------------
    # 6. Produits, variantes, stocks
    # ------------------------------------------------------------------
    def seed_products_variants_stocks(self):
        self.stdout.write("📦 Produits, variantes et stocks...")

        products_data = [
            {
                "name": "Samsung Galaxy A54",
                "slug": "samsung-galaxy-a54",
                "brand": "Samsung",
                "description": "Smartphone 5G, 128 Go, 6 Go RAM",
                "base_price": Decimal("195000.00"),
                "weight_grams": 202,
                "categories": ["Téléphonie", "Smartphones"],
                "countries": ["TG", "SN", "CI", "BJ"],
                "is_active": True,
            },
            {
                "name": "iPhone 14",
                "slug": "iphone-14",
                "brand": "Apple",
                "description": "Smartphone 128 Go, iOS 16",
                "base_price": Decimal("480000.00"),
                "weight_grams": 172,
                "categories": ["Téléphonie", "Smartphones"],
                "countries": ["TG", "SN", "CI"],
                "is_active": True,
            },
            {
                "name": "Nokia 105 4G",
                "slug": "nokia-105-4g",
                "brand": "Nokia",
                "description": "Téléphone classique, batterie longue durée",
                "base_price": Decimal("12000.00"),
                "weight_grams": 78,
                "categories": ["Téléphonie"],
                "countries": ["TG", "SN", "CI", "BJ", "FR"],
                "is_active": True,
            },
            {
                "name": "MacBook Air M2",
                "slug": "macbook-air-m2",
                "brand": "Apple",
                "description": "Ordinateur portable 13 pouces, 256 Go SSD",
                "base_price": Decimal("750000.00"),
                "weight_grams": 1240,
                "categories": ["Informatique", "Ordinateurs portables"],
                "countries": ["TG", "SN", "FR"],
                "is_active": True,
            },
            {
                "name": "Cafetière Nescafé Dolce Gusto",
                "slug": "cafetière-nescafe-dolce-gusto",
                "brand": "Nescafé",
                "description": "Machine à café à capsules",
                "base_price": Decimal("45000.00"),
                "weight_grams": 2500,
                "categories": ["Électroménager", "Petit électroménager"],
                "countries": ["TG", "SN", "CI", "BJ"],
                "is_active": True,
            },
            {
                "name": "Lave-linge 8kg Dangote Home",
                "slug": "lave-linge-8kg-dangote-home",
                "brand": "Dangote",
                "description": "Machine à laver frontal 8 kg",
                "base_price": Decimal("220000.00"),
                "weight_grams": 65000,
                "categories": ["Électroménager", "Grand électroménager"],
                "countries": ["TG", "SN"],
                "is_active": True,
            },
            {
                "name": "T-shirt coton bio",
                "slug": "t-shirt-coton-bio",
                "brand": None,
                "description": "T-shirt 100 % coton biologique",
                "base_price": Decimal("8500.00"),
                "weight_grams": 180,
                "categories": ["Mode"],
                "countries": ["TG", "SN", "CI", "BJ"],
                "is_active": True,
            },
        ]

        self.products = {}
        for pdata in products_data:
            brand = self.brands.get(pdata["brand"]) if pdata["brand"] else None
            cats = [self.categories[c] for c in pdata["categories"]]
            countries = [self.countries[c] for c in pdata["countries"]]

            product, _ = Product.objects.get_or_create(
                slug=pdata["slug"],
                defaults={
                    "name": pdata["name"],
                    "brand": brand,
                    "description": pdata["description"],
                    "base_price": pdata["base_price"],
                    "weight_grams": pdata["weight_grams"],
                    "is_active": pdata["is_active"],
                },
            )
            if brand:
                product.brand = brand
            product.save()
            product.available_countries.set(countries)
            for cat in cats:
                ProductCategory.objects.get_or_create(
                    product=product,
                    category=cat,
                )
            self.products[pdata["slug"]] = product

            # Images
            ProductImage.objects.get_or_create(
                product=product,
                image_url=f"https://cdn.bombaa.com/products/{pdata['slug']}/primary.jpg",
                defaults={
                    "alt_text": f"Photo de {product.name}",
                    "is_primary": True,
                },
            )

        # Attributs et valeurs d'attributs
        attrs_data = [
            ("Couleur", ["Noir", "Blanc", "Bleu", "Rouge", "Vert", "Gris"]),
            ("Mémoire", ["64 Go", "128 Go", "256 Go", "512 Go"]),
            ("RAM", ["4 Go", "6 Go", "8 Go"]),
            ("Écran", ["6.1 pouces", "6.6 pouces", "13 pouces"]),
        ]

        self.attributes = {}
        self.attribute_values = {}
        for attr_name, values in attrs_data:
            attr, _ = Attribute.objects.get_or_create(name=attr_name)
            self.attributes[attr_name] = attr
            self.attribute_values[attr_name] = {}
            for val in values:
                av, _ = AttributeValue.objects.get_or_create(
                    attribute=attr,
                    value=val,
                )
                self.attribute_values[attr_name][val] = av

        # Variantes
        variants_data = [
            {
                "product_slug": "samsung-galaxy-a54",
                "sku": "SGA54-128-NOIR",
                "price": Decimal("195000.00"),
                "attrs": [("Couleur", "Noir"), ("Mémoire", "128 Go"), ("RAM", "6 Go")],
                "stock_qty": 45,
                "stock_reserved": 5,
            },
            {
                "product_slug": "samsung-galaxy-a54",
                "sku": "SGA54-128-BLEU",
                "price": Decimal("198000.00"),
                "attrs": [("Couleur", "Bleu"), ("Mémoire", "128 Go"), ("RAM", "6 Go")],
                "stock_qty": 30,
                "stock_reserved": 0,
            },
            {
                "product_slug": "iphone-14",
                "sku": "IP14-128-NOIR",
                "price": Decimal("480000.00"),
                "attrs": [("Couleur", "Noir"), ("Mémoire", "128 Go"), ("RAM", "6 Go")],
                "stock_qty": 12,
                "stock_reserved": 2,
            },
            {
                "product_slug": "iphone-14",
                "sku": "IP14-256-BLEU",
                "price": Decimal("540000.00"),
                "attrs": [("Couleur", "Bleu"), ("Mémoire", "256 Go"), ("RAM", "6 Go")],
                "stock_qty": 8,
                "stock_reserved": 0,
            },
            {
                "product_slug": "nokia-105-4g",
                "sku": "NK105-4G-NOIR",
                "price": Decimal("12000.00"),
                "attrs": [("Couleur", "Noir")],
                "stock_qty": 120,
                "stock_reserved": 10,
            },
            {
                "product_slug": "macbook-air-m2",
                "sku": "MBA-M2-256-8",
                "price": Decimal("750000.00"),
                "attrs": [("Couleur", "Gris"), ("Mémoire", "256 Go"), ("RAM", "8 Go"), ("Écran", "13 pouces")],
                "stock_qty": 6,
                "stock_reserved": 1,
            },
            {
                "product_slug": "cafetière-nescafe-dolce-gusto",
                "sku": "NDG-ROUGE",
                "price": Decimal("45000.00"),
                "attrs": [("Couleur", "Rouge")],
                "stock_qty": 25,
                "stock_reserved": 0,
            },
            {
                "product_slug": "lave-linge-8kg-dangote-home",
                "sku": "LL8-BLANC",
                "price": Decimal("220000.00"),
                "attrs": [("Couleur", "Blanc")],
                "stock_qty": 4,
                "stock_reserved": 0,
            },
            {
                "product_slug": "t-shirt-coton-bio",
                "sku": "TSHIRT-BLANC-M",
                "price": Decimal("8500.00"),
                "attrs": [("Couleur", "Blanc")],
                "stock_qty": 50,
                "stock_reserved": 5,
            },
        ]

        self.variants = {}
        for vdata in variants_data:
            product = self.products[vdata["product_slug"]]
            variant, _ = ProductVariant.objects.get_or_create(
                sku=vdata["sku"],
                defaults={
                    "product": product,
                    "price": vdata["price"],
                    "is_active": True,
                },
            )
            self.variants[vdata["sku"]] = variant

            for attr_name, val in vdata["attrs"]:
                VariantAttributeValue.objects.get_or_create(
                    variant=variant,
                    attribute_value=self.attribute_values[attr_name][val],
                )

            # Stock
            Stock.objects.get_or_create(
                variant=variant,
                defaults={
                    "quantity": vdata["stock_qty"],
                    "reserved_quantity": vdata["stock_reserved"],
                    "minimum_quantity": 5,
                },
            )

            # Mouvements de stock
            StockMovement.objects.get_or_create(
                stock=variant.stock,
                movement_type=StockMovement.MOVEMENT_IN,
                quantity=vdata["stock_qty"],
                reason="Stock initial",
            )

    # ------------------------------------------------------------------
    # 7. Moyens de paiement
    # ------------------------------------------------------------------
    def seed_payment_methods(self):
        self.stdout.write("💳 Moyens de paiement...")

        methods_data = [
            ("PayDunya", "PAYDUNYA", "Paiement en ligne via PayDunya", True),
            ("Mobile Money", "MOBILE_MONEY", "Paiement par mobile money (Flooz, T-Money, etc.)", True),
            ("Virement bancaire", "BANK_TRANSFER", "Virement sur compte bancaire", True),
            ("Espèces à la livraison", "CASH", "Paiement en espèces à la réception", True),
        ]

        self.payment_methods = {}
        for name, code, desc, is_active in methods_data:
            pm, _ = PaymentMethod.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": desc,
                    "is_active": is_active,
                },
            )
            self.payment_methods[code] = pm

            # Lier aux pays
            for country in self.countries.values():
                pm.countries.add(country)

    # ------------------------------------------------------------------
    # 8. Paniers et wishlists
    # ------------------------------------------------------------------
    def seed_carts_wishlists(self):
        self.stdout.write("🛒 Paniers et wishlists...")

        # Paniers pour les clients
        cart_clients = ["son@yaw.tg", "mawuli.kpotosu@gmail.com", "z.toure@outlook.com"]
        for email in cart_clients:
            user = self.users[email]
            cart, _ = Cart.objects.get_or_create(user=user)
            # Ajouter 1-2 articles
            variant_keys = list(self.variants.keys())[:2]
            for i, sku in enumerate(variant_keys):
                variant = self.variants[sku]
                CartItem.objects.get_or_create(
                    cart=cart,
                    variant=variant,
                    defaults={"quantity": i + 1},
                )

        # Wishlists
        wishlist_clients = ["son@yaw.tg", "mawuli.kpotosu@gmail.com", "afui.seka@yahoo.fr", "jean.kouassi@mtm.ci"]
        for email in wishlist_clients:
            user = self.users[email]
            wishlist, _ = Wishlist.objects.get_or_create(user=user)
            sku = list(self.variants.keys())[0]
            variant = self.variants[sku]
            WishlistItem.objects.get_or_create(
                wishlist=wishlist,
                variant=variant,
            )

    # ------------------------------------------------------------------
    # 9. Promotions et coupons
    # ------------------------------------------------------------------
    def seed_promotions_coupons(self):
        self.stdout.write("🎟  Promotions et coupons...")

        now = timezone.now()

        # Promotion automatique
        promo, _ = Promotion.objects.get_or_create(
            name="Rentrée scolaire",
            defaults={
                "description": "-10 % sur les produits informatique et téléphonie",
                "discount_type": "PERCENTAGE",
                "value": Decimal("10.00"),
                "starts_at": now - timedelta(days=10),
                "ends_at": now + timedelta(days=20),
                "is_active": True,
            },
        )
        promo.products.set([self.products["macbook-air-m2"], self.products["iphone-14"]])
        promo.categories.set([self.categories["Informatique"], self.categories["Téléphonie"]])
        promo.countries.set([self.countries["TG"], self.countries["SN"], self.countries["CI"]])

        # Coupons
        coupons_data = [
            {
                "code": "WELCOME10",
                "description": "10 % de remise sur la première commande",
                "discount_type": "PERCENTAGE",
                "value": Decimal("10.00"),
                "minimum_amount": Decimal("5000.00"),
                "max_uses": 100,
                "countries": ["TG", "SN", "CI", "BJ"],
            },
            {
                "code": "LIVRAISONGRATIS",
                "description": "Remise fixe de 5000 FCFA",
                "discount_type": "FIXED",
                "value": Decimal("5000.00"),
                "minimum_amount": Decimal("20000.00"),
                "max_uses": 50,
                "countries": ["TG", "SN"],
            },
        ]

        self.coupons = {}
        for cdata in coupons_data:
            coupon, _ = Coupon.objects.get_or_create(
                code=cdata["code"],
                defaults={
                    "description": cdata["description"],
                    "discount_type": cdata["discount_type"],
                    "value": cdata["value"],
                    "minimum_amount": cdata["minimum_amount"],
                    "max_uses": cdata["max_uses"],
                    "starts_at": now - timedelta(days=5),
                    "ends_at": now + timedelta(days=60),
                    "is_active": True,
                },
            )
            coupon.countries.set([self.countries[c] for c in cdata["countries"]])
            self.coupons[cdata["code"]] = coupon

    # ------------------------------------------------------------------
    # 10. Commandes, paiements, expédition
    # ------------------------------------------------------------------
    def seed_orders_payments_shipping(self):
        self.stdout.write("📦 Commandes, paiements et expédition...")

        now = timezone.now()

        # Zones et méthodes d'expédition
        zone_tg, _ = ShippingZone.objects.get_or_create(
            name="Togo",
            defaults={
                "description": "Livraison au Togo",
                "is_active": True,
            },
        )
        zone_tg.countries.set([self.countries["TG"]])

        zone_ue, _ = ShippingZone.objects.get_or_create(
            name="UEMOA",
            defaults={
                "description": "Livraison UEMOA (Sénégal, Côte d'Ivoire, Bénin)",
                "is_active": True,
            },
        )
        zone_ue.countries.set([self.countries["SN"], self.countries["CI"], self.countries["BJ"]])

        zone_intl, _ = ShippingZone.objects.get_or_create(
            name="International",
            defaults={
                "description": "Livraison internationale",
                "is_active": True,
            },
        )

        method_domicile, _ = ShippingMethod.objects.get_or_create(
            code="DOMICILE",
            defaults={
                "name": "Livraison à domicile",
                "description": "Livraison directement à l'adresse indiquée",
                "carrier": "Bomba Express",
                "estimated_days": 3,
                "is_active": True,
            },
        )

        method_point, _ = ShippingMethod.objects.get_or_create(
            code="POINT_RELAIS",
            defaults={
                "name": "Point relais",
                "description": "Retrait en point relais partenaire",
                "carrier": "Poste",
                "estimated_days": 5,
                "is_active": True,
            },
        )

        # Tarifs
        ShippingRate.objects.get_or_create(
            zone=zone_tg,
            method=method_domicile,
            min_weight_grams=0,
            max_weight_grams=1000,
            defaults={
                "price": Decimal("2000.00"),
                "currency": self.currencies["XOF"],
                "is_active": True,
            },
        )
        ShippingRate.objects.get_or_create(
            zone=zone_tg,
            method=method_domicile,
            min_weight_grams=1001,
            defaults={
                "price": Decimal("3500.00"),
                "currency": self.currencies["XOF"],
                "is_active": True,
            },
        )
        ShippingRate.objects.get_or_create(
            zone=zone_ue,
            method=method_point,
            min_weight_grams=0,
            max_weight_grams=2000,
            defaults={
                "price": Decimal("4500.00"),
                "currency": self.currencies["XOF"],
                "is_active": True,
            },
        )

        # Commandes
        orders_data = [
            {
                "user_email": "son@yaw.tg",
                "status": Order.Status.DELIVERED,
                "currency": "XOF",
                "shipping_cost": Decimal("2000.00"),
                "promotion_discount": Decimal("0.00"),
                "coupon_discount": Decimal("0.00"),
                "items": [
                    ("SGA54-128-NOIR", 1, Decimal("195000.00"), Decimal("0.00")),
                    ("NK105-4G-NOIR", 2, Decimal("12000.00"), Decimal("0.00")),
                ],
            },
            {
                "user_email": "mawuli.kpotosu@gmail.com",
                "status": Order.Status.SHIPPED,
                "currency": "XOF",
                "shipping_cost": Decimal("3500.00"),
                "promotion_discount": Decimal("75000.00"),
                "coupon_discount": Decimal("0.00"),
                "items": [
                    ("MBA-M2-256-8", 1, Decimal("750000.00"), Decimal("75000.00")),
                ],
            },
            {
                "user_email": "z.toure@outlook.com",
                "status": Order.Status.CONFIRMED,
                "currency": "XOF",
                "shipping_cost": Decimal("4500.00"),
                "promotion_discount": Decimal("0.00"),
                "coupon_discount": Decimal("5000.00"),
                "coupon_code": "LIVRAISONGRATIS",
                "items": [
                    ("IP14-128-NOIR", 1, Decimal("480000.00"), Decimal("0.00")),
                ],
            },
            {
                "user_email": "fatou.diop@orange.sn",
                "status": Order.Status.PENDING,
                "currency": "XOF",
                "shipping_cost": Decimal("4500.00"),
                "promotion_discount": Decimal("48000.00"),
                "coupon_discount": Decimal("0.00"),
                "items": [
                    ("IP14-128-NOIR", 1, Decimal("480000.00"), Decimal("48000.00")),
                    ("TSHIRT-BLANC-M", 3, Decimal("8500.00"), Decimal("0.00")),
                ],
            },
            {
                "user_email": "jean.kouassi@mtm.ci",
                "status": Order.Status.CANCELLED,
                "currency": "XOF",
                "shipping_cost": Decimal("4500.00"),
                "promotion_discount": Decimal("0.00"),
                "coupon_discount": Decimal("0.00"),
                "items": [
                    ("LL8-BLANC", 1, Decimal("220000.00"), Decimal("0.00")),
                ],
            },
        ]

        self.orders = {}
        for i, odata in enumerate(orders_data):
            user = self.users[odata["user_email"]]
            reference = f"BOM-{timezone.now().strftime('%Y%m%d')}-{i+1:03d}"

            subtotal = sum(unit_price * qty for _, qty, unit_price, _ in odata["items"])
            discount_amount = odata["promotion_discount"] + odata["coupon_discount"]
            total_amount = subtotal + odata["shipping_cost"] - discount_amount

            order, _ = Order.objects.get_or_create(
                reference=reference,
                defaults={
                    "user": user,
                    "status": odata["status"],
                    "subtotal": subtotal,
                    "shipping_cost": odata["shipping_cost"],
                    "shipping_weight_grams": 1500,
                    "promotion_discount": odata["promotion_discount"],
                    "coupon_discount": odata["coupon_discount"],
                    "coupon_code": odata.get("coupon_code", ""),
                    "discount_amount": discount_amount,
                    "total_amount": max(total_amount, Decimal("0.00")),
                    "currency": odata["currency"],
                    "notes": f"Commande de test {i+1}",
                },
            )
            self.orders[reference] = order

            # Adresse de commande
            user_addresses = [
                a for key, a in self.addresses.items()
                if key.startswith(f"{odata['user_email']}_")
            ]
            order_address = user_addresses[0] if user_addresses else None

            OrderAddress.objects.get_or_create(
                order=order,
                defaults={
                    "recipient_name": f"{user.first_name} {user.last_name}",
                    "phone": user.phone or "+22800000000",
                    "address_line1": order_address.address_line_1 if order_address else "Adresse test",
                    "address_line2": order_address.address_line_2 or "",
                    "city": order_address.city if order_address else "Lomé",
                    "state": order_address.state or "",
                    "postal_code": order_address.postal_code or "",
                    "country_name": order_address.country if order_address else "Togo",
                    "country_code": order_address.country_ref.code if order_address and order_address.country_ref else "TG",
                },
            )

            # Articles de commande
            for sku, qty, unit_price, disc in odata["items"]:
                variant = self.variants[sku]
                product = variant.product
                OrderItem.objects.get_or_create(
                    order=order,
                    sku=sku,
                    defaults={
                        "variant": variant,
                        "product_name": product.name,
                        "variant_description": variant.sku,
                        "quantity": qty,
                        "unit_price": unit_price,
                        "subtotal": unit_price * qty,
                        "discount_amount": disc,
                    },
                )

            # Paiement
            payment_status = (
                Payment.Status.SUCCESS
                if odata["status"] in (Order.Status.DELIVERED, Order.Status.SHIPPED, Order.Status.CONFIRMED)
                else Payment.Status.PENDING
            )
            payment, _ = Payment.objects.get_or_create(
                reference=f"PAY-{reference}",
                defaults={
                    "order": order,
                    "payment_method": self.payment_methods["MOBILE_MONEY"],
                    "amount": order.total_amount,
                    "currency": order.currency,
                    "status": payment_status,
                    "paid_at": now - timedelta(days=2) if payment_status == Payment.Status.SUCCESS else None,
                },
            )

            # Transaction
            Transaction.objects.get_or_create(
                reference=f"TXN-{reference}",
                defaults={
                    "payment": payment,
                    "external_reference": f"EXT-{timezone.now().strftime('%Y%m%d%H%M%S')}-{i+1}",
                    "amount": order.total_amount,
                    "currency": order.currency,
                    "status": payment_status,
                    "response_message": "Transaction approuvée" if payment_status == Payment.Status.SUCCESS else "En attente",
                },
            )

            # Livraison
            if odata["status"] in (Order.Status.SHIPPED, Order.Status.DELIVERED):
                delivery_status = (
                    Delivery.Status.DELIVERED
                    if odata["status"] == Order.Status.DELIVERED
                    else Delivery.Status.IN_TRANSIT
                )
                Delivery.objects.get_or_create(
                    order=order,
                    defaults={
                        "shipping_method": method_domicile,
                        "tracking_number": f"BN{timezone.now().strftime('%Y%m%d')}{i+1:04d}",
                        "status": delivery_status,
                        "shipped_at": now - timedelta(days=3),
                        "delivered_at": now - timedelta(days=1) if delivery_status == Delivery.Status.DELIVERED else None,
                        "estimated_delivery_date": (now + timedelta(days=2)).date(),
                    },
                )

    # ------------------------------------------------------------------
    # 11. Avis et notifications
    # ------------------------------------------------------------------
    def seed_reviews_notifications(self):
        self.stdout.write("⭐ Avis et notifications...")

        now = timezone.now()
        moderator = self.users["selom.assogba@bombaa.com"]

        reviews_data = [
            {
                "product_slug": "samsung-galaxy-a54",
                "user_email": "son@yaw.tg",
                "rating": 5,
                "comment": "Excellent téléphone, livraison rapide au Togo.",
                "status": Review.Status.APPROVED,
                "moderator": moderator,
            },
            {
                "product_slug": "iphone-14",
                "user_email": "mawuli.kpotosu@gmail.com",
                "rating": 4,
                "comment": "Très bon produit, un peu cher mais la qualité est là.",
                "status": Review.Status.APPROVED,
                "moderator": moderator,
            },
            {
                "product_slug": "nokia-105-4g",
                "user_email": "jean.kouassi@mtm.ci",
                "rating": 3,
                "comment": "Fait le job, autonomie correcte.",
                "status": Review.Status.PENDING,
                "moderator": None,
            },
            {
                "product_slug": "macbook-air-m2",
                "user_email": "fatou.diop@orange.sn",
                "rating": 5,
                "comment": "Parfait pour le travail, léger et rapide.",
                "status": Review.Status.APPROVED,
                "moderator": moderator,
            },
        ]

        for rdata in reviews_data:
            product = self.products[rdata["product_slug"]]
            user = self.users[rdata["user_email"]]
            review, _ = Review.objects.get_or_create(
                user=user,
                product=product,
                defaults={
                    "rating": rdata["rating"],
                    "comment": rdata["comment"],
                    "status": rdata["status"],
                    "is_verified_purchase": True,
                    "moderated_by": rdata["moderator"],
                    "moderated_at": now if rdata["status"] != Review.Status.PENDING else None,
                    "moderation_note": "Avis conforme" if rdata["moderator"] else None,
                },
            )

            # Images d'avis
            ReviewImage.objects.get_or_create(
                review=review,
                image_url=f"https://cdn.bombaa.com/reviews/{review.id}/photo1.jpg",
                defaults={"alt_text": "Photo client"},
            )

        # Notifications
        notifications_data = [
            ("son@yaw.tg", Notification.Event.ORDER_CREATED, "Commande confirmée", "Votre commande BOM-... a été créée avec succès.", "IN_APP"),
            ("mawuli.kpotosu@gmail.com", Notification.Event.ORDER_SHIPPED, "Votre commande est expédiée", "Votre MacBook Air est en cours de livraison.", "IN_APP"),
            ("z.toure@outlook.com", Notification.Event.PAYMENT_CONFIRMED, "Paiement reçu", "Votre paiement a été confirmé. Merci !", "EMAIL"),
            ("fatou.diop@orange.sn", Notification.Event.ORDER_PROCESSING, "Préparation en cours", "Votre commande est en préparation dans notre entrepôt.", "SMS"),
        ]

        for email, event, title, message, channel in notifications_data:
            user = self.users[email]
            order = list(self.orders.values())[0] if self.orders else None
            Notification.objects.get_or_create(
                user=user,
                event=event,
                title=title,
                defaults={
                    "channel": channel,
                    "message": message,
                    "order": order,
                    "is_read": False,
                },
            )

        # Préférences de notification
        for email in ["son@yaw.tg", "mawuli.kpotosu@gmail.com", "z.toure@outlook.com"]:
            user = self.users[email]
            NotificationPreference.objects.get_or_create(
                user=user,
                defaults={
                    "in_app_enabled": True,
                    "email_enabled": True,
                    "sms_enabled": False,
                    "push_enabled": False,
                },
            )

    # ------------------------------------------------------------------
    # 12. Support, retours, audit
    # ------------------------------------------------------------------
    def seed_support_returns_audit(self):
        self.stdout.write("🎧 Support, retours et audit...")

        now = timezone.now()

        # FAQ
        faqs = [
            ("Comment passer une commande ?", "Ajoutez des produits à votre panier, puis validez votre commande et choisissez un mode de paiement.", "Commande", 1),
            ("Quels modes de paiement sont acceptés ?", "Nous acceptons PayDunya, Mobile Money, virement bancaire et espèces à la livraison.", "Paiement", 2),
            ("Comment suivre ma livraison ?", "Un numéro de suivi vous est envoyé par email dès l'expédition de votre commande.", "Livraison", 3),
            ("Puis-je retourner un produit ?", "Oui, vous avez 7 jours après réception pour demander un retour.", "Retour", 4),
        ]
        for q, a, cat, order in faqs:
            FaqEntry.objects.get_or_create(
                question=q,
                defaults={"answer": a, "category": cat, "display_order": order, "is_active": True},
            )

        # Tickets de support
        tickets_data = [
            {
                "user_email": "son@yaw.tg",
                "order_ref": None,
                "type": SupportTicket.Type.QUESTION,
                "status": SupportTicket.Status.RESOLVED,
                "priority": SupportTicket.Priority.NORMAL,
                "subject": "Suivi de ma commande",
                "description": "Je n'ai pas encore reçu mon numéro de suivi.",
                "contact_name": "Esso Lawson",
                "contact_email": "son@yaw.tg",
                "assigned_to_email": "selom.assogba@bombaa.com",
                "resolution": "Numéro de suivi envoyé par email le 15/11/2026.",
            },
            {
                "user_email": "mawuli.kpotosu@gmail.com",
                "order_ref": None,
                "type": SupportTicket.Type.RETURN,
                "status": SupportTicket.Status.IN_PROGRESS,
                "priority": SupportTicket.Priority.HIGH,
                "subject": "Produit défectueux",
                "description": "Le téléphone ne s'allume plus après 2 jours d'utilisation.",
                "contact_name": "Mawuli Kpotosu",
                "contact_email": "mawuli.kpotosu@gmail.com",
                "assigned_to_email": "ama.djigbe@bombaa.com",
                "resolution": "",
            },
            {
                "user_email": "z.toure@outlook.com",
                "order_ref": None,
                "type": SupportTicket.Type.COMPLAINT,
                "status": SupportTicket.Status.OPEN,
                "priority": SupportTicket.Priority.URGENT,
                "subject": "Paiement débité mais commande en attente",
                "description": "Mon compte Mobile Money a été débité mais la commande reste en attente.",
                "contact_name": "Zinab Touré",
                "contact_email": "z.toure@outlook.com",
                "assigned_to_email": None,
                "resolution": "",
            },
        ]

        self.tickets = {}
        for tdata in tickets_data:
            user = self.users[tdata["user_email"]]
            ticket, _ = SupportTicket.objects.get_or_create(
                subject=tdata["subject"],
                user=user,
                defaults={
                    "order": None,
                    "type": tdata["type"],
                    "status": tdata["status"],
                    "priority": tdata["priority"],
                    "description": tdata["description"],
                    "contact_name": tdata["contact_name"],
                    "contact_email": tdata["contact_email"],
                    "contact_phone": user.phone,
                    "assigned_to": self.users.get(tdata["assigned_to_email"]) if tdata["assigned_to_email"] else None,
                    "resolution": tdata["resolution"],
                    "resolved_at": now if tdata["status"] == SupportTicket.Status.RESOLVED else None,
                    "closed_at": now if tdata["status"] == SupportTicket.Status.RESOLVED else None,
                },
            )
            self.tickets[tdata["subject"]] = ticket

            # Message
            SupportMessage.objects.get_or_create(
                ticket=ticket,
                author_name=tdata["contact_name"],
                author_email=tdata["contact_email"],
                body=tdata["description"],
                defaults={"is_internal": False},
            )

            # Événement
            SupportEvent.objects.get_or_create(
                ticket=ticket,
                action=SupportEvent.Action.CREATED,
                actor=user,
                actor_name=tdata["contact_name"],
                new_status=tdata["status"],
                note="Ticket créé",
            )

        # Retours et remboursements
        moderator = self.users["selom.assogba@bombaa.com"]
        livree = None
        for ref, order in self.orders.items():
            if order.status == Order.Status.DELIVERED:
                livree = order
                break

        if livree:
            return_request, _ = ReturnRequest.objects.get_or_create(
                order=livree,
                defaults={
                    "status": ReturnRequest.Status.APPROVED,
                    "reason": "Produit ne correspond pas à la description",
                    "admin_note": "Retour approuvé après inspection.",
                    "total_amount": livree.total_amount,
                    "currency": livree.currency,
                    "processed_by": moderator,
                    "approved_at": now - timedelta(days=1),
                },
            )

            order_item = livree.items.first()
            if order_item:
                ReturnItem.objects.get_or_create(
                    return_request=return_request,
                    order_item=order_item,
                    defaults={
                        "product_name": order_item.product_name,
                        "sku": order_item.sku,
                        "quantity": order_item.quantity,
                        "unit_price": order_item.unit_price,
                        "subtotal": order_item.subtotal,
                    },
                )

            Refund.objects.get_or_create(
                order=livree,
                defaults={
                    "return_request": return_request,
                    "payment": livree.payments.first(),
                    "amount": livree.total_amount,
                    "currency": livree.currency,
                    "reason": "Retour produit non conforme",
                    "method": Refund.Method.ORIGINAL_PAYMENT,
                    "status": Refund.Status.PROCESSED,
                    "external_reference": f"REFUND-{timezone.now().strftime('%Y%m%d')}-001",
                    "notes": "Remboursement effectué sur le moyen de paiement d'origine.",
                    "requested_by": livree.user,
                    "processed_by": moderator,
                    "approved_at": now - timedelta(days=1),
                    "processed_at": now - timedelta(hours=12),
                },
            )

        # Audit logs
        admin_user = self.users["admin@bombaa.com"]
        audit_entries = [
            (admin_user, AuditLog.Action.CREATE, "User", "son@yaw.tg", "Esso Lawson", {"email": "son@yaw.tg", "first_name": "Esso", "last_name": "Lawson"}),
            (admin_user, AuditLog.Action.UPDATE, "Product", "samsung-galaxy-a54", "Samsung Galaxy A54", {"base_price": "195000.00"}),
            (self.users["koffi.mensah@bombaa.com"], AuditLog.Action.STATUS_CHANGE, "Order", "BOM-...", "Commande BOM-...", {"status": "PENDING -> CONFIRMED"}),
        ]
        for actor, action, target_type, target_id, target_repr, changes in audit_entries:
            AuditLog.objects.get_or_create(
                actor=actor,
                action=action,
                target_type=target_type,
                target_id=target_id,
                target_repr=target_repr,
                defaults={
                    "actor_email": actor.email,
                    "changes": changes,
                    "metadata": {},
                    "ip_address": "127.0.0.1",
                    "user_agent": "seed-data/1.0",
                },
            )

    # ------------------------------------------------------------------
    # Résumé
    # ------------------------------------------------------------------
    def print_summary(self):
        self.stdout.write("\n📊 Résumé des données créées :")
        counts = [
            ("Utilisateurs", User.objects.count()),
            ("Rôles", Role.objects.count()),
            ("Pays", Country.objects.count()),
            ("Devises", Currency.objects.count()),
            ("Catégories", Category.objects.count()),
            ("Marques", Brand.objects.count()),
            ("Produits", Product.objects.count()),
            ("Variantes", ProductVariant.objects.count()),
            ("Stocks", Stock.objects.count()),
            ("Adresses", Address.objects.count()),
            ("Moyens de paiement", PaymentMethod.objects.count()),
            ("Paniers", Cart.objects.count()),
            ("Wishlists", Wishlist.objects.count()),
            ("Promotions", Promotion.objects.count()),
            ("Coupons", Coupon.objects.count()),
            ("Commandes", Order.objects.count()),
            ("Paiements", Payment.objects.count()),
            ("Transactions", Transaction.objects.count()),
            ("Livraisons", Delivery.objects.count()),
            ("Avis", Review.objects.count()),
            ("Notifications", Notification.objects.count()),
            ("Tickets support", SupportTicket.objects.count()),
            ("Demandes de retour", ReturnRequest.objects.count()),
            ("Remboursements", Refund.objects.count()),
            ("Journaux d'audit", AuditLog.objects.count()),
        ]
        for label, count in counts:
            self.stdout.write(f"  - {label}: {count}")
        self.stdout.write("")
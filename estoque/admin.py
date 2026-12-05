from django.contrib import admin

from .models import Category, Location, Product, StockItem, StockMovement

# Registra os modelos no painel /admin/
admin.site.register(Location)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(StockItem)
admin.site.register(StockMovement)

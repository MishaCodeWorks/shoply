from django.contrib import admin
from .models import Category, Product, Order, OrderItem

# Register your models here.
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(OrderItem)
class OrderItemAdmin(admin.TabularInline):
    model = OrderItem
    extra = 1
    fields = ('product', 'quantity', 'price')
    readonly_fields = ('price',)
    show_change_link = True

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'updated_at', 'total_price', 'status')
    list_filter = ('status',)
    search_fields = ('user__username',)
    list_editable = ('status',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Основна інформація', {
            'fields': ('id', 'user', 'status', 'total_price'),
        }),
        ('Дати', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    inlines = [OrderItemAdmin]

admin.site.register(Order, OrderAdmin)

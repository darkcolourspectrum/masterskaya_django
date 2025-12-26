from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Client, ApplianceType, Appliance, Component, ServiceType,
    RepairOrder, RepairServiceItem, RepairComponentItem, ComponentPurchase
)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'phone', 'email', 'created_at']
    search_fields = ['full_name', 'phone', 'email']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(ApplianceType)
class ApplianceTypeAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Appliance)
class ApplianceAdmin(admin.ModelAdmin):
    list_display = ['appliance_type', 'brand', 'model', 'client', 'serial_number']
    list_filter = ['appliance_type', 'brand']
    search_fields = ['brand', 'model', 'serial_number', 'client__full_name']
    autocomplete_fields = ['client']


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ['name', 'article', 'price', 'quantity_in_stock', 'min_stock_level', 'stock_status']
    list_filter = ['quantity_in_stock']
    search_fields = ['name', 'article']
    
    def stock_status(self, obj):
        if obj.needs_reorder:
            return format_html('<span style="color: red;">Требуется закупка</span>')
        return format_html('<span style="color: green;">В наличии</span>')
    stock_status.short_description = 'Статус склада'


@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_price', 'description']
    search_fields = ['name', 'description']


class RepairServiceItemInline(admin.TabularInline):
    model = RepairServiceItem
    extra = 1
    fields = ['service_type', 'price', 'quantity', 'notes']


class RepairComponentItemInline(admin.TabularInline):
    model = RepairComponentItem
    extra = 1
    fields = ['component', 'price', 'quantity', 'was_purchased']


@admin.register(RepairOrder)
class RepairOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'client', 'appliance', 'status', 'total_display', 'created_at', 'completed_at']
    list_filter = ['status', 'created_at', 'completed_at']
    search_fields = ['order_number', 'client__full_name', 'appliance__brand', 'appliance__model']
    date_hierarchy = 'created_at'
    inlines = [RepairServiceItemInline, RepairComponentItemInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('order_number', 'client', 'appliance', 'problem_description')
        }),
        ('Статус и даты', {
            'fields': ('status', 'created_at', 'updated_at', 'completed_at', 'issued_at')
        }),
        ('Примечания', {
            'fields': ('master_notes', 'rejection_reason')
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def total_display(self, obj):
        return f"{obj.total_cost:.2f} ₽"
    total_display.short_description = 'Итого'


@admin.register(RepairServiceItem)
class RepairServiceItemAdmin(admin.ModelAdmin):
    list_display = ['repair_order', 'service_type', 'price', 'quantity', 'total_display']
    list_filter = ['service_type']
    search_fields = ['repair_order__order_number']
    
    def total_display(self, obj):
        return f"{obj.total_price:.2f} ₽"
    total_display.short_description = 'Итого'


@admin.register(RepairComponentItem)
class RepairComponentItemAdmin(admin.ModelAdmin):
    list_display = ['repair_order', 'component', 'price', 'quantity', 'was_purchased', 'total_display']
    list_filter = ['was_purchased', 'component']
    search_fields = ['repair_order__order_number', 'component__name']
    
    def total_display(self, obj):
        return f"{obj.total_price:.2f} ₽"
    total_display.short_description = 'Итого'


@admin.register(ComponentPurchase)
class ComponentPurchaseAdmin(admin.ModelAdmin):
    list_display = ['component', 'quantity', 'purchase_price', 'supplier', 'purchase_date', 'total_display']
    list_filter = ['purchase_date', 'component']
    search_fields = ['component__name', 'supplier']
    date_hierarchy = 'purchase_date'
    
    def total_display(self, obj):
        return f"{obj.total_cost:.2f} ₽"
    total_display.short_description = 'Итого'

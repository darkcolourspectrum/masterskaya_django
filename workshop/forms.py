from django import forms
from django.forms import inlineformset_factory
from .models import (
    Client, Appliance, RepairOrder, RepairServiceItem,
    RepairComponentItem, ComponentPurchase, Component, ServiceType, ApplianceType
)


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['full_name', 'phone', 'email', 'address']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ApplianceForm(forms.ModelForm):
    class Meta:
        model = Appliance
        fields = ['client', 'appliance_type', 'brand', 'model', 'serial_number']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'appliance_type': forms.Select(attrs={'class': 'form-control'}),
            'brand': forms.TextInput(attrs={'class': 'form-control'}),
            'model': forms.TextInput(attrs={'class': 'form-control'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control'}),
        }


class RepairOrderForm(forms.ModelForm):
    class Meta:
        model = RepairOrder
        fields = ['client', 'appliance', 'problem_description', 'status', 'master_notes', 'rejection_reason']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control', 'id': 'id_client'}),
            'appliance': forms.Select(attrs={'class': 'form-control', 'id': 'id_appliance'}),
            'problem_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'master_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'rejection_reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.client_id:
            self.fields['appliance'].queryset = Appliance.objects.filter(client=self.instance.client)
        else:
            self.fields['appliance'].queryset = Appliance.objects.none()


class RepairServiceItemForm(forms.ModelForm):
    class Meta:
        model = RepairServiceItem
        fields = ['service_type', 'price', 'quantity', 'notes']
        widgets = {
            'service_type': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and 'service_type' in self.data:
            try:
                service_type_id = int(self.data.get('service_type'))
                service_type = ServiceType.objects.get(pk=service_type_id)
                self.initial['price'] = service_type.base_price
            except (ValueError, ServiceType.DoesNotExist):
                pass
        elif self.instance.pk and not self.instance.price:
            if self.instance.service_type:
                self.initial['price'] = self.instance.service_type.base_price


class RepairComponentItemForm(forms.ModelForm):
    class Meta:
        model = RepairComponentItem
        fields = ['component', 'price', 'quantity', 'was_purchased']
        widgets = {
            'component': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'was_purchased': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and 'component' in self.data:
            try:
                component_id = int(self.data.get('component'))
                component = Component.objects.get(pk=component_id)
                self.initial['price'] = component.price
            except (ValueError, Component.DoesNotExist):
                pass
        elif self.instance.pk and not self.instance.price:
            if self.instance.component:
                self.initial['price'] = self.instance.component.price


RepairServiceItemFormSet = inlineformset_factory(
    RepairOrder,
    RepairServiceItem,
    form=RepairServiceItemForm,
    extra=1,
    can_delete=True
)

RepairComponentItemFormSet = inlineformset_factory(
    RepairOrder,
    RepairComponentItem,
    form=RepairComponentItemForm,
    extra=1,
    can_delete=True
)


class ComponentPurchaseForm(forms.ModelForm):
    class Meta:
        model = ComponentPurchase
        fields = ['quantity', 'purchase_price', 'supplier', 'notes']
        widgets = {
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'supplier': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ComponentForm(forms.ModelForm):
    class Meta:
        model = Component
        fields = ['name', 'article', 'price', 'quantity_in_stock', 'min_stock_level']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'article': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity_in_stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'min_stock_level': forms.NumberInput(attrs={'class': 'form-control'}),
        }

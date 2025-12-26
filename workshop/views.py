from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum, Count, F
from django.http import HttpResponse
from .models import (
    Client, Appliance, RepairOrder, Component, ServiceType,
    RepairServiceItem, RepairComponentItem, ComponentPurchase, ApplianceType
)
from .forms import (
    ClientForm, ApplianceForm, RepairOrderForm, RepairServiceItemFormSet,
    RepairComponentItemFormSet, ComponentPurchaseForm, ComponentForm
)
from .utils import generate_order_number, generate_repair_act_pdf
import json


class DashboardView(ListView):
    model = RepairOrder
    template_name = 'workshop/dashboard.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_queryset(self):
        queryset = RepairOrder.objects.select_related('client', 'appliance').order_by('-created_at')
        status = self.request.GET.get('status')
        search = self.request.GET.get('search')
        
        if status:
            queryset = queryset.filter(status=status)
        if search:
            queryset = queryset.filter(
                Q(order_number__icontains=search) |
                Q(client__full_name__icontains=search) |
                Q(appliance__brand__icontains=search) |
                Q(appliance__model__icontains=search)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_orders'] = RepairOrder.objects.count()
        context['active_orders'] = RepairOrder.objects.exclude(status__in=['completed', 'rejected', 'issued']).count()
        context['completed_orders'] = RepairOrder.objects.filter(status='completed').count()
        context['low_stock_components'] = Component.objects.filter(quantity_in_stock__lt=F('min_stock_level')).count()
        context['status_choices'] = RepairOrder.STATUS_CHOICES
        return context


class ClientListView(ListView):
    model = Client
    template_name = 'workshop/client_list.html'
    context_object_name = 'clients'
    paginate_by = 20

    def get_queryset(self):
        queryset = Client.objects.all()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search) |
                Q(phone__icontains=search) |
                Q(email__icontains=search)
            )
        return queryset


class ClientDetailView(DetailView):
    model = Client
    template_name = 'workshop/client_detail.html'
    context_object_name = 'client'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['appliances'] = self.object.appliances.all()
        context['repair_orders'] = self.object.repair_orders.select_related('appliance').order_by('-created_at')
        return context


class ClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'workshop/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, 'Клиент успешно добавлен')
        return super().form_valid(form)


class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'workshop/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, 'Информация о клиенте обновлена')
        return super().form_valid(form)


class RepairOrderDetailView(DetailView):
    model = RepairOrder
    template_name = 'workshop/repair_order_detail.html'
    context_object_name = 'order'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['service_items'] = self.object.service_items.select_related('service_type').all()
        context['component_items'] = self.object.component_items.select_related('component').all()
        return context


def repair_order_create(request):
    if request.method == 'POST':
        order_form = RepairOrderForm(request.POST)
        
        if order_form.is_valid():
            order = order_form.save(commit=False)
            order.order_number = generate_order_number()
            order.save()
            messages.success(request, f'Заказ {order.order_number} успешно создан')
            return redirect('repair_order_detail', pk=order.pk)
    else:
        order_form = RepairOrderForm()
        
        client_id = request.GET.get('client_id')
        if client_id:
            order_form.fields['client'].initial = client_id

    return render(request, 'workshop/repair_order_form.html', {
        'form': order_form,
    })


def repair_order_update(request, pk):
    order = get_object_or_404(RepairOrder, pk=pk)
    
    if request.method == 'POST':
        order_form = RepairOrderForm(request.POST, instance=order)
        service_formset = RepairServiceItemFormSet(request.POST, instance=order, prefix='services')
        component_formset = RepairComponentItemFormSet(request.POST, instance=order, prefix='components')
        
        if order_form.is_valid() and service_formset.is_valid() and component_formset.is_valid():
            order = order_form.save()
            
            service_formset.save()
            
            for form in component_formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                    component_item = form.save(commit=False)
                    component = component_item.component
                    
                    if form.instance.pk:
                        old_quantity = RepairComponentItem.objects.get(pk=form.instance.pk).quantity
                        quantity_diff = component_item.quantity - old_quantity
                    else:
                        quantity_diff = component_item.quantity
                    
                    if not component_item.was_purchased:
                        if component.quantity_in_stock >= quantity_diff:
                            component.quantity_in_stock -= quantity_diff
                            component.save()
                            component_item.save()
                        else:
                            messages.error(request, f'Недостаточно {component.name} на складе')
                            return render(request, 'workshop/repair_order_update.html', {
                                'order': order,
                                'form': order_form,
                                'service_formset': service_formset,
                                'component_formset': component_formset,
                            })
                    else:
                        component_item.save()
            
            for form in component_formset.deleted_forms:
                if form.instance.pk and not form.instance.was_purchased:
                    component = form.instance.component
                    component.quantity_in_stock += form.instance.quantity
                    component.save()
            
            if order.status in ['completed', 'rejected'] and not order.completed_at:
                order.completed_at = timezone.now()
                order.save()
            
            messages.success(request, 'Заказ успешно обновлён')
            return redirect('repair_order_detail', pk=order.pk)
    else:
        order_form = RepairOrderForm(instance=order)
        service_formset = RepairServiceItemFormSet(instance=order, prefix='services')
        component_formset = RepairComponentItemFormSet(instance=order, prefix='components')

    return render(request, 'workshop/repair_order_update.html', {
        'order': order,
        'form': order_form,
        'service_formset': service_formset,
        'component_formset': component_formset,
    })


def generate_repair_act(request, pk):
    order = get_object_or_404(RepairOrder, pk=pk)
    
    if order.status not in ['completed', 'issued']:
        messages.error(request, 'Акт можно сформировать только для завершённых заказов')
        return redirect('repair_order_detail', pk=pk)
    
    pdf = generate_repair_act_pdf(order)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="act_{order.order_number}.pdf"'
    
    if order.status == 'completed':
        order.status = 'issued'
        order.issued_at = timezone.now()
        order.save()
        messages.success(request, 'Акт сформирован, заказ переведён в статус "Выдано клиенту"')
    
    return response


class ComponentListView(ListView):
    model = Component
    template_name = 'workshop/component_list.html'
    context_object_name = 'components'
    paginate_by = 20

    def get_queryset(self):
        queryset = Component.objects.all()
        search = self.request.GET.get('search')
        low_stock = self.request.GET.get('low_stock')
        
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(article__icontains=search)
            )
        if low_stock:
            queryset = queryset.filter(quantity_in_stock__lt=F('min_stock_level'))
        
        return queryset


class ComponentCreateView(CreateView):
    model = Component
    form_class = ComponentForm
    template_name = 'workshop/component_form.html'
    success_url = reverse_lazy('component_list')

    def form_valid(self, form):
        messages.success(self.request, 'Компонент успешно добавлен')
        return super().form_valid(form)


class ComponentUpdateView(UpdateView):
    model = Component
    form_class = ComponentForm
    template_name = 'workshop/component_form.html'
    success_url = reverse_lazy('component_list')

    def form_valid(self, form):
        messages.success(self.request, 'Компонент успешно обновлён')
        return super().form_valid(form)


def component_purchase(request, pk):
    component = get_object_or_404(Component, pk=pk)
    
    if request.method == 'POST':
        form = ComponentPurchaseForm(request.POST)
        if form.is_valid():
            purchase = form.save(commit=False)
            purchase.component = component
            purchase.save()
            
            component.quantity_in_stock += purchase.quantity
            component.save()
            
            messages.success(request, f'Закупка компонента {component.name} успешно оформлена')
            return redirect('component_list')
    else:
        form = ComponentPurchaseForm()

    return render(request, 'workshop/component_purchase_form.html', {
        'form': form,
        'component': component,
    })


class ApplianceCreateView(CreateView):
    model = Appliance
    form_class = ApplianceForm
    template_name = 'workshop/appliance_form.html'

    def get_success_url(self):
        return reverse_lazy('client_detail', kwargs={'pk': self.object.client.pk})

    def get_initial(self):
        initial = super().get_initial()
        client_id = self.request.GET.get('client_id')
        if client_id:
            initial['client'] = client_id
        return initial

    def form_valid(self, form):
        messages.success(self.request, 'Техника успешно добавлена')
        return super().form_valid(form)


def get_client_appliances(request, client_id):
    appliances = Appliance.objects.filter(client_id=client_id).values('id', 'appliance_type__name', 'brand', 'model')
    appliances_list = [
        {
            'id': a['id'],
            'text': f"{a['appliance_type__name']} {a['brand']} {a['model']}"
        }
        for a in appliances
    ]
    return HttpResponse(json.dumps(appliances_list), content_type='application/json')

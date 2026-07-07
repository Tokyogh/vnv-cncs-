from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.views import View
from apps.vehicles.selectors import vehicle_catalog_queryset
class VehicleCatalogView(LoginRequiredMixin, View):
    template_name = 'vehicles/catalog.html'
    def get(self, request):
        qs = vehicle_catalog_queryset(); query = request.GET.get('q')
        if query: qs = qs.filter(Q(model__name__icontains=query) | Q(brand__name__icontains=query) | Q(vin__icontains=query))
        page = Paginator(qs, 12).get_page(request.GET.get('page'))
        return render(request, self.template_name, {'page': page, 'query': query or ''})
class VehicleDetailModalView(LoginRequiredMixin, View):
    template_name = 'vehicles/partials/vehicle_detail_modal.html'
    def get(self, request, pk):
        return render(request, self.template_name, {'vehicle': get_object_or_404(vehicle_catalog_queryset(), pk=pk)})

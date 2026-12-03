import json
from django.shortcuts import render
from .models import HealthcareCenter
from .seed import seed_default_centers


def locator_view(request):
    if not HealthcareCenter.objects.exists():
        seed_default_centers()

    center_type = request.GET.get('type', '').strip()
    district = request.GET.get('district', '').strip()
    search = request.GET.get('q', '').strip()

    centers = HealthcareCenter.objects.all()

    if center_type:
        centers = centers.filter(center_type=center_type)
    if district:
        centers = centers.filter(district__iexact=district)
    if search:
        centers = centers.filter(name__icontains=search)

    # Prepare map markers JSON
    map_markers = []
    for c in centers:
        if c.latitude and c.longitude:
            map_markers.append({
                'name': c.name,
                'type': c.get_center_type_display(),
                'address': c.address,
                'phone': c.contact_number,
                'lat': float(c.latitude),
                'lng': float(c.longitude),
                'timings': c.timings,
                'is_free': c.is_free_care_available,
                'is_ayushman': c.ayushman_bharat_empanelled
            })

    districts = HealthcareCenter.objects.values_list('district', flat=True).distinct().order_by('district')
    center_types = HealthcareCenter.CENTER_TYPES

    return render(request, 'locator/locator.html', {
        'centers': centers,
        'districts': districts,
        'center_types': center_types,
        'selected_type': center_type,
        'selected_district': district,
        'search_query': search,
        'map_markers_json': json.dumps(map_markers),
    })

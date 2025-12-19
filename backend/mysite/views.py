import os
from django.shortcuts import render
from django.http import Http404, HttpResponseRedirect
from django.conf import settings
from django.template.loader import get_template
from django.template import TemplateDoesNotExist
from django.contrib.auth.decorators import login_required

def pages_view(request, route='index'):
    if not route or route == '/':
        route = 'index'
    
    route = os.path.normpath(route).lstrip(os.sep)
    
    protected_prefixes = ['dashboard']
    is_protected = any(route.startswith(prefix) for prefix in protected_prefixes)
    
    if is_protected and not request.user.is_authenticated:
        return render(request, 'pages/index.html', {'trigger_login': True})


    template_candidates = [
        f"pages/{route}.html",
        f"pages/{route}/index.html",
    ]
    
    for template_name in template_candidates:
        try:
            get_template(template_name)
            context = {}
            if 'dashboard' in route:
                from api.models import Pitch, MaintenanceEntry
                from django.db.models import Sum
                context['pitches'] = Pitch.objects.all()
                context['logs'] = MaintenanceEntry.objects.all().order_by('-created_at')[:5]
                context['total_cost'] = MaintenanceEntry.objects.aggregate(total=Sum('cost'))['total'] or 0
                
                if 'finance' in route or 'calculus' in route:
                    from django.utils import timezone
                    import datetime
                    
                    now = timezone.now()
                    this_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                    last_month_end = this_month_start - datetime.timedelta(seconds=1)
                    last_month_start = last_month_end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                    
                    current_month_cost = MaintenanceEntry.objects.filter(created_at__gte=this_month_start).aggregate(s=Sum('cost'))['s'] or 0
                    prev_month_cost = MaintenanceEntry.objects.filter(created_at__gte=last_month_start, created_at__lte=last_month_end).aggregate(s=Sum('cost'))['s'] or 0
                    
                    if prev_month_cost > 0:
                        context['evolution'] = ((current_month_cost - prev_month_cost) / prev_month_cost) * 100
                    else:
                        context['evolution'] = 0

                    context['avg_cost_per_pitch'] = context['total_cost'] / (Pitch.objects.count() or 1)

                    cats = {
                        'LABOR': {'label': 'Main d\'œuvre', 'color': 'primary'},
                        'WATER': {'label': 'Arrosage', 'color': 'blue-400'},
                        'FERTILIZER': {'label': 'Engrais', 'color': 'purple-400'},
                        'REPAIR': {'label': 'Réparation', 'color': 'orange-400'},
                        'OTHER': {'label': 'Autre', 'color': 'slate-400'},
                    }
                    cat_data = []
                    for code, info in cats.items():
                        total = MaintenanceEntry.objects.filter(category=code).aggregate(s=Sum('cost'))['s'] or 0
                        percent = (total / context['total_cost'] * 100) if context['total_cost'] > 0 else 0
                        cat_data.append({
                            'label': info['label'],
                            'total': total,
                            'percent': int(percent),
                            'color': info['color']
                        })
                    context['category_data'] = sorted(cat_data, key=lambda x: x['total'], reverse=True)

            return render(request, template_name, context)
        except TemplateDoesNotExist:
            continue
            
    raise Http404("Page non trouvée")

from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required

def navbar(request):
    """Returns the navbar fragment with auth state."""
    return render(request, 'components/navbar.html')

def hero(request):
    """Returns the hero fragment."""
    return render(request, 'components/hero.html')

def features(request):
    """Returns the features fragment."""
    return render(request, 'components/features.html')

def footer(request):
    """Returns the footer fragment."""
    return render(request, 'components/footer.html')

def login_form(request):
    """Returns the login form fragment."""
    return render(request, 'auth/login_form.html')

def register_form(request):
    """Returns the register form fragment."""
    return render(request, 'auth/register_form.html')

@require_http_methods(["GET", "POST"])
def login_view(request):
    """Handles login and returns form or redirect."""
    error = None
    if request.method == "POST":
        login_id = request.POST.get("username")
        password = request.POST.get("password")
        
        # Try to find user by email if login_id looks like an email
        if "@" in login_id:
            try:
                user_obj = User.objects.get(email=login_id)
                username = user_obj.username
            except User.DoesNotExist:
                username = login_id
        else:
            username = login_id

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            response = HttpResponse()
            response['HX-Redirect'] = '/dashboard/'
            return response
        else:
            error = "Identifiants invalides."
    
    return render(request, 'auth/login_form.html', {'error': error})

@require_http_methods(["GET", "POST"])
def register_view(request):
    """Handles user registration and returns form or redirect."""
    error = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        password_confirm = request.POST.get("password_confirm")
        email = request.POST.get("email")

        if password != password_confirm:
            error = "Les mots de passe ne correspondent pas."
        elif User.objects.filter(username=username).exists():
            error = "Ce nom d'utilisateur est déjà pris."
        elif User.objects.filter(email=email).exists():
            error = "Cette adresse email est déjà utilisée."
        else:
            user = User.objects.create_user(username=username, password=password, email=email)
            login(request, user)
            response = HttpResponse()
            response['HX-Redirect'] = '/dashboard/'
            return response
    
    return render(request, 'auth/register_form.html', {'error': error})

@login_required
def logout_view(request):
    """Handles logout."""
    logout(request)
    response = HttpResponse()
    response['HX-Redirect'] = '/'
    return response
@login_required
@require_http_methods(["POST"])
def ingest_view(request):
    """Handles CSV ingestion for Pitches or Maintenance logs."""
    import csv
    import io
    from .models import Pitch, MaintenanceEntry

    data_type = request.POST.get('data_type')
    csv_file = request.FILES.get('file')

    if not csv_file:
        return HttpResponse('<p class="text-red-400 text-sm">Veuillez sélectionner un fichier.</p>')

    if not csv_file.name.endswith('.csv'):
        return HttpResponse('<p class="text-red-400 text-sm">Le fichier doit être au format CSV.</p>')

    try:
        decoded_file = csv_file.read().decode('utf-8')
        io_string = io.StringIO(decoded_file)
        reader = csv.DictReader(io_string)
        
        count = 0
        if data_type == 'pitch':
            for row in reader:
                Pitch.objects.update_or_create(
                    name=row['name'],
                    defaults={
                        'location': row.get('location', 'Inconnu'),
                        'grass_health_index': int(row.get('ghi', 100))
                    }
                )
                count += 1
        else:
            for row in reader:
                pitch = Pitch.objects.get(name=row['pitch_name'])
                MaintenanceEntry.objects.create(
                    pitch=pitch,
                    category=row.get('category', 'OTHER'),
                    type=row['type'],
                    cost=float(row['cost']),
                    description=row.get('description', ''),
                    performed_by=request.user
                )
                count += 1
        
        return HttpResponse(f'<p class="text-emerald-400 text-sm">Succès: {count} entrées importées.</p>')
    except Exception as e:
        return HttpResponse(f'<p class="text-red-400 text-sm">Erreur: {str(e)}</p>')

@login_required
@require_http_methods(["POST"])
def run_sim_view(request):
    import requests
    from .models import Pitch
    
    pitch_id = request.POST.get('pitch_id')
    pitch = Pitch.objects.get(id=pitch_id)
    
    try:
        response = requests.post(
            'http://calcul:8080/simulate', 
            json={'start_ghi': float(pitch.grass_health_index), 'days': 30},
            timeout=5
        )
        data = response.json()
        
        prob = int(data['survival_probability'] * 100)
        color = "text-emerald-400" if prob > 70 else "text-orange-400" if prob > 30 else "text-red-400"
        
        html = f"""
        <div class="mt-6 p-6 bg-white/5 rounded-2xl border border-white/5 animate-in fade-in slide-in-from-bottom-2">
            <h4 class="text-sm font-bold text-slate-500 uppercase mb-4 text-center">Rapport de Simulation</h4>
            <div class="flex flex-col items-center justify-center space-y-4">
                <div class="relative w-24 h-24 flex items-center justify-center">
                    <svg class="absolute inset-0 w-full h-full -rotate-90">
                        <circle cx="48" cy="48" r="40" fill="none" stroke="rgba(255,255,255,0.05)" stroke-width="8"></circle>
                        <circle cx="48" cy="48" r="40" fill="none" stroke="currentColor" stroke-width="8" 
                                stroke-dasharray="251" stroke-dashoffset="{251 - (251 * prob / 100)}" class="{color} transition-all duration-1000"></circle>
                    </svg>
                    <span class="text-xl font-black {color}">{prob}%</span>
                </div>
                <div class="text-center">
                    <p class="text-xs text-slate-400">Probabilité de survie (30j)</p>
                    <p class="text-[10px] font-mono mt-1 {color} opacity-80">
                        {"RISQUE FAIBLE" if prob > 85 else "RISQUE MODÉRÉ" if prob > 60 else "ALERTE SÉVÈRE"}
                    </p>
                </div>
            </div>
            <p class="mt-6 text-[10px] text-slate-500 italic text-center border-t border-white/5 pt-4">
                Calculé par Monte Carlo (100k itérations) sur le moteur natif.
            </p>
        </div>
        """
        return HttpResponse(html)
    except Exception as e:
        return HttpResponse(f'<p class="text-red-400 text-sm">Service R&D indisponible: {str(e)}</p>')

@login_required
@require_http_methods(["POST"])
def run_npv_view(request):
    import requests
    
    try:
        payload = {
            'initial_investment': float(request.POST.get('investment')),
            'annual_maintenance': float(request.POST.get('maintenance')),
            'expected_revenue': float(request.POST.get('revenue')),
            'discount_rate': 0.05,
            'years': int(request.POST.get('years'))
        }
        
        response = requests.post('http://calcul:8080/npv', json=payload, timeout=5)
        data = response.json()
        npv = int(data['npv'])
        
        html = f"""
        <div class="mt-6 p-6 bg-blue-500/10 rounded-2xl border border-blue-500/20 animate-in fade-in zoom-in-95">
            <h4 class="text-sm font-bold text-blue-400 uppercase mb-2">Analyse ROI</h4>
            <div class="text-3xl font-black text-white">{npv:,.0f} €</div>
            <p class="text-xs text-slate-400 mt-1">Valeur Actuelle Nette (NPV) estimée sur la période choisie.</p>
        </div>
        """
        return HttpResponse(html)
    except Exception as e:
        return HttpResponse(f'<p class="text-red-400 text-sm">Erreur calcul: {str(e)}</p>')

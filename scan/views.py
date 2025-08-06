from django.shortcuts import render
from .forms import URLForm
from .logic import scan_url

def scan(request):
    results = None
    if request.method == 'POST':
        form = URLForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            results = scan_url(url)
    else:
        form = URLForm()
    
    return render(request, 'scan/results.html', {'form': form, 'results': results})

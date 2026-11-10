from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from finansas.models import *
from finansas.form import *

@login_required
def kustu_tama_sai_list(request):
    data_tama = KasTama.objects.all().order_by('-data_transaksaun')
    data_sai = KasSai.objects.all().order_by('-data_transaksaun')
    
    form_tama = FormKasTama()
    form_sai = KasSaiForm()

    if request.method == 'POST':
        if 'submit_tama' in request.POST:
            form_tama = FormKasTama(request.POST)
            if form_tama.is_valid():
                kas = form_tama.save(commit=False)
                kas.sumber = 'MANUAL' 
                kas.save()
                return redirect('finansas:kustu_tama_sai_list')
        elif 'submit_sai' in request.POST:
            form_sai = KasSaiForm(request.POST)
            if form_sai.is_valid():
                kas = form_sai.save(commit=False)
                kas.sumber = 'MANUAL'
                kas.save()
                return redirect('finansas:kustu_tama_sai_list')

    context = {
        'title': 'Kustu Tama & Sai', 
        'data_tama': data_tama, 
        'data_sai': data_sai,
        'form_tama': form_tama,
        'form_sai': form_sai
    }
    return render(request, 'kas_tama_sai/kustu_tama_sai.html', context)
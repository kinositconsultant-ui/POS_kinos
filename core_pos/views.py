from django.shortcuts import render


def custom_403(request, exception):
    return render(
        request,
        "403.html",
        {
            "code": 403,
            "badge": "Asesu Bandu / Forbidden",
            "title": "Ita laiha lisensa atu asesu pájina ne'e",
            "message": "Konta ne'ebé ita uza laiha direitu atu haree ka halo asaun iha pájina ida-ne'e.",
        },
        status=403,
    )


def custom_404(request, exception):
    return render(
        request,
        "404.html",
        {
            "code": 404,
            "badge": "Pájina Laiha / Not Found",
            "title": "Pájina ne'ebe ita boot buka laiha!",
            "message": "link (URL) ne'ebé ita buka la eziste iha sistema! Favor Verifika fali url refere📌",
        },
        status=404,
    )


def custom_500(request):
    return render(
        request,
        "500.html",
        {
            "code": 500,
            "badge": "Sala iha Servidór / Server Error",
            "title": "Iha problema tékniku iha servidór",
            "message": "Sistema hasoru sala bainhira prosesa pedidu. Favor koko fali uitoan ka kontaktu administradór.",
        },
        status=500,
    )
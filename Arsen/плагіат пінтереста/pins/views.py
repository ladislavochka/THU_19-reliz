from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator

from .forms import PinForm
from .models import Pin

def pin_list(request):
    pins = Pin.objects.select_related(
        "author"
    ).prefetch_related(
        "tags"
    ).order_by("-created_at", "-id")

    paginator = Paginator(pins, 12)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "pins/pin_list.html",
        {"pins": page}
    )

    return render(request, "pins/pin_list.html", {"pins": pins})


def pin_detail(request, pk):
    pin = get_object_or_404(
        Pin.objects.select_related("author").prefetch_related("tags"), pk=pk
    )
    return render(request, "pins/pin_detail.html", {"pin": pin})

@login_required
def pin_create(request):
    if request.method == "POST":
        form = PinForm(request.POST, request.FILES)
        if form.is_valid():
            pin = form.save(commit=False)
            pin.author = request.user
            pin.save()
            form.save_m2m()  # зберігає теги після commit=False
            return redirect("pin_detail", pk=pin.pk)
    else:
        form = PinForm()

    return render(request, "pins/pin_form.html", {"form": form})


@login_required
def pin_edit(request, pk):
    pin = get_object_or_404(Pin, pk=pk, author=request.user)

    if request.method == "POST":
        form = PinForm(request.POST, request.FILES, instance=pin)
        if form.is_valid():
            form.save()
            return redirect("pin_detail", pk=pin.pk)
    else:
        form = PinForm(instance=pin)

    return render(request, "pins/pin_form.html", {"form": form, "pin": pin})
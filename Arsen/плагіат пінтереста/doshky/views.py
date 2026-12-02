
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BoardForm, SavePinForm
from .models import Board, Save
from pins.models import Pin


@login_required
def board_create(request):
    if request.method == "POST":
        form = BoardForm(request.POST)

        if form.is_valid():
            board = form.save(commit=False)
            board.owner = request.user
            board.save()
            return redirect("board_detail", username=request.user.username, slug=board.slug)
    else:
        form = BoardForm()

    return render(request, "doshky/board_form.html", {"form": form})


@login_required
def save_pin(request, pk):
    pin = get_object_or_404(Pin, pk=pk)

    if request.method == "POST":
        form = SavePinForm(request.POST, user=request.user)

        if form.is_valid():
            board = form.cleaned_data["board"]

            Save.objects.get_or_create(
                board=board,
                pin=pin,
                saved_by=request.user
            )

            return redirect("pin_detail", pk=pin.pk)
    else:
        form = SavePinForm(user=request.user)

    return render(
        request,
        "doshky/save_pin.html",
        {"form": form, "pin": pin}
    )


def board_list(request, username):
    user = get_object_or_404(User, username=username)

    boards = Board.objects.filter(owner=user)

    if request.user != user:
        boards = boards.filter(is_private=False)

    return render(
        request,
        "doshky/board_list.html",
        {"boards": boards, "profile_user": user}
    )


def board_detail(request, username, slug):
    user = get_object_or_404(User, username=username)

    board = get_object_or_404(
        Board,
        owner=user,
        slug=slug
    )

    if board.is_private and request.user != user:
        from django.http import Http404
        raise Http404

    saves = board.saves.select_related(
        "pin", "pin__author"
    ).prefetch_related("pin__tags")

    return render(
        request,
        "doshky/board_detail.html",
        {"board": board, "saves": saves}
    )

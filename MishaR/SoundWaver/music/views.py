from django.shortcuts import render
from django.db.models import Q
from .models import Song, Artist, Album, Playlist


def home(request):
    query = request.GET.get('q', '')

    songs = Song.objects.select_related(
        'artist', 'album'
    ).all().order_by('-created_at')

    if query:
        songs = songs.filter(
            Q(title__icontains=query) |
            Q(artist__name__icontains=query) |
            Q(album__title__icontains=query)
        )

    context = {
        'songs': songs,
        'artists': Artist.objects.all(),
        'albums': Album.objects.all(),
        'playlists': Playlist.objects.prefetch_related('songs').all(),
        'query': query,
    }

    return render(request, 'home.html', context)

def library(request):
    songs = Song.objects.select_related('artist', 'album').all()
    return render(request, 'library.html', {'songs': songs})


def playlists(request):
    playlists = Playlist.objects.prefetch_related(
        'songs', 'songs__artist'
    ).all()
    return render(request, 'playlists.html', {'playlists': playlists})
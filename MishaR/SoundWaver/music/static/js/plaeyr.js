const audio = document.getElementById("audio-player");
const playButton = document.getElementById("play-button");
const volume = document.getElementById("volume");

const title = document.getElementById("player-title");
const artist = document.getElementById("player-artist");
const cover = document.getElementById("player-cover");

let currentSong = null;

document.querySelectorAll(".song-play").forEach(button => {
    button.addEventListener("click", () => {
        const songUrl = button.dataset.audio;

        if (currentSong === songUrl) {
            if (audio.paused) audio.play();
            else audio.pause();
            return;
        }

        currentSong = songUrl;
        audio.src = songUrl;
        audio.volume = volume.value;

        title.textContent = button.dataset.title;
        artist.textContent = button.dataset.artist;

        if (button.dataset.cover) {
            cover.innerHTML = `<img src="${button.dataset.cover}" alt="">`;
        } else {
            cover.textContent = "♫";
        }

        audio.play();
    });
});

playButton.addEventListener("click", () => {
    if (!audio.src) return;

    if (audio.paused) audio.play();
    else audio.pause();
});

audio.addEventListener("play", () => {
    playButton.textContent = "Ⅱ";
});

audio.addEventListener("pause", () => {
    playButton.textContent = "▶";
});

volume.addEventListener("input", () => {
    audio.volume = volume.value;
});

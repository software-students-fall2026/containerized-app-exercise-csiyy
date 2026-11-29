const container = document.querySelector(".container");
const imageId = container.dataset.imageId;
const title = document.querySelector("#waiting-title");
const message = document.querySelector("#waiting-message");
const loader = document.querySelector("#loader");
const note = document.querySelector("#waiting-note");
const backLink = document.querySelector("#back-link");

const POLL_MS = 2000;
const TIMEOUT_MS = 60000;
const startedAt = Date.now();

function stop(heading, text) {
    title.textContent = heading;
    message.textContent = text;
    loader.hidden = true;
    note.hidden = true;
    backLink.hidden = false;
}

async function checkStatus() {
    try {
        const response = await fetch(`/status/${encodeURIComponent(imageId)}`);
        if (response.status === 404) {
            stop("Photo not found", "We couldn't find that photo. Take a new one.");
            return;
        }
        if (!response.ok) throw new Error("Status check failed");

        const { status } = await response.json();
        if (status === "completed") {
            const query = new URLSearchParams({ image_id: imageId });
            window.location.assign(`/results?${query}`);
            return;
        }
        if (status === "failed") {
            stop("Analysis failed", "We couldn't read the colors in that photo. Try another one.");
            return;
        }
    } catch {
        // Network hiccup: keep trying until the timeout.
    }

    if (Date.now() - startedAt > TIMEOUT_MS) {
        stop("Still working...", "This is taking longer than expected. Try again in a moment.");
        return;
    }
    setTimeout(checkStatus, POLL_MS);
}

checkStatus();

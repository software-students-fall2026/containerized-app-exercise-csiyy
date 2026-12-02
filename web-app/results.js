const container = document.querySelector(".container");
const imageId = container.dataset.imageId;
const palette = document.querySelector("#color-palette");
const bar = document.querySelector("#distribution-bar");
const message = document.querySelector("#message");
const captureAgain = document.querySelector("#capture-again");
const savedColors = document.querySelector("#saved-colors");

captureAgain.addEventListener("click", () => {
    window.location.assign("/webcam");
});

function colorCard(color, rank) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "color-card";
    card.setAttribute("aria-label", `Copy ${color.hex}`);

    const rankLabel = document.createElement("div");
    rankLabel.className = "color-rank";
    rankLabel.textContent = `#${rank}`;

    const swatch = document.createElement("div");
    swatch.className = "color-swatch";
    swatch.style.backgroundColor = color.hex;

    const hex = document.createElement("div");
    hex.className = "color-hex";
    hex.textContent = color.hex;

    const percentage = document.createElement("div");
    percentage.className = "color-percentage";
    percentage.textContent = `${color.percentage.toFixed(1)}%`;

    card.append(rankLabel, swatch, hex, percentage);
    card.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(color.hex);
            message.textContent = `Copied ${color.hex} to your clipboard.`;
        } catch {
            message.textContent = `Copy failed. The HEX code is ${color.hex}.`;
        }
    });
    return card;
}

function barSegment(color) {
    const segment = document.createElement("div");
    segment.style.backgroundColor = color.hex;
    segment.style.width = `${color.percentage}%`;
    segment.title = `${color.hex}: ${color.percentage.toFixed(1)}%`;
    return segment;
}

async function loadColors() {
    if (!imageId) {
        message.textContent = "No photo selected. Capture a photo to see its colors.";
        return;
    }

    try {
        const response = await fetch(`/colors/${encodeURIComponent(imageId)}`);
        if (!response.ok) throw new Error("Colors not found");

        const { colors } = await response.json();
        if (!Array.isArray(colors) || colors.length === 0) throw new Error("No colors");

        palette.replaceChildren(...colors.map((color, index) => colorCard(color, index + 1)));
        bar.replaceChildren(...colors.map(barSegment));
    } catch {
        message.textContent = "We couldn't load the colors for this photo. Try capturing another one.";
    }
}

loadColors();

if (savedColors) {
    savedColors.addEventListener("click", () => {
        window.location.assign("/saved-colors");
    });
}

const message = document.querySelector("#message");
const captureAgain = document.querySelector("#capture-again");

document.querySelectorAll(".color-card").forEach((card) =>{
    card.addEventListener("click", async () => {
        const hex = card.dataset.hex;
        try {
            await navigator.clipboard.writeText(hex);
            message.textContent = `Copied ${hex} to your clipboard.`;
        } catch {
            message.textContent = `Copy failed. The HEX code is ${hex}.`;
        }
    });
})


captureAgain.addEventListener("click", () => {
    window.location.assign("/webcam");
});

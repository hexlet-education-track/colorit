const statusRegion = document.querySelector("#copy-status");

async function copyText(value) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(value);
    return;
  }

  const temporaryInput = document.createElement("textarea");
  temporaryInput.value = value;
  temporaryInput.setAttribute("readonly", "");
  temporaryInput.style.position = "fixed";
  temporaryInput.style.opacity = "0";
  document.body.appendChild(temporaryInput);
  temporaryInput.select();
  const copied = document.execCommand("copy");
  temporaryInput.remove();

  if (!copied) {
    throw new Error("copy failed");
  }
}

document.querySelectorAll("[data-copy]").forEach((button) => {
  button.addEventListener("click", async () => {
    const originalLabel = button.textContent;
    try {
      await copyText(button.dataset.copy);
      button.textContent = "Скопировано";
      statusRegion.textContent = `Цвет ${button.dataset.copy} скопирован.`;
    } catch {
      button.textContent = "Не удалось";
      statusRegion.textContent = `Не удалось скопировать ${button.dataset.copy}. Выделите значение вручную.`;
    }

    window.setTimeout(() => {
      button.textContent = originalLabel;
    }, 1600);
  });
});

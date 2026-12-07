(() => {
  let installPrompt = null;
  const button = document.getElementById("install-app");
  const help = document.getElementById("install-help");
  if (!button) return;

  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent)
    || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

  if (window.matchMedia("(display-mode: standalone)").matches || navigator.standalone) {
    button.querySelector("span").textContent = "App is already installed";
    button.disabled = true;
    help.textContent = "Food Safety Watch is already installed on this device.";
  }

  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    installPrompt = event;
  });

  button.addEventListener("click", async () => {
    if (installPrompt) {
      installPrompt.prompt();
      await installPrompt.userChoice;
      installPrompt = null;
      return;
    }

    if (isIOS) {
      help.textContent = "In Safari, tap the Share button, scroll down, then tap Add to Home Screen.";
    } else {
      help.textContent = "Open this page in Chrome, tap ⋮, then choose Install app or Add to Home screen.";
    }
    help.focus?.();
  });

  window.addEventListener("appinstalled", () => {
    button.querySelector("span").textContent = "App installed";
    button.disabled = true;
    help.textContent = "Food Safety Watch is ready on your home screen.";
  });

  if ("serviceWorker" in navigator && location.protocol !== "file:") {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    });
  }
})();

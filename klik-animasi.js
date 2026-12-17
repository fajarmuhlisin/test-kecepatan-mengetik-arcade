(() => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  document.addEventListener("click", (event) => {
    const button = event.target instanceof Element
      ? event.target.closest("button")
      : null;

    if (!button || reducedMotion.matches || typeof button.animate !== "function") {
      return;
    }

    requestAnimationFrame(() => {
      const isVisible = button.isConnected && !button.closest("[hidden]");
      if (!isVisible) return;

      button.animate(
        [
          { transform: "scale(1)", filter: "brightness(1)" },
          { transform: "scale(.985)", filter: "brightness(1.08)", offset: 0.45 },
          { transform: "scale(1)", filter: "brightness(1)" },
        ],
        { duration: 260, easing: "cubic-bezier(.2, .8, .2, 1)" },
      );
    });
  });
})();

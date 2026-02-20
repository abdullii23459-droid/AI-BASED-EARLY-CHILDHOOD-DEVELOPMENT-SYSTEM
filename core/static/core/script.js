document.addEventListener("DOMContentLoaded", () => {
  const revealItems = document.querySelectorAll(".reveal");
  revealItems.forEach((item, idx) => {
    setTimeout(() => item.classList.add("is-visible"), 90 * idx);
  });

  const staggerItems = document.querySelectorAll(".stagger");
  staggerItems.forEach((item, idx) => {
    setTimeout(() => item.classList.add("is-visible"), 320 + 70 * idx);
  });
});

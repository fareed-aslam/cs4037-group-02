"use strict";

const navigation = document.querySelector("#main-nav");
const menuToggle = document.querySelector(".menu-toggle");
const compactNavigation = window.matchMedia("(max-width: 47.99rem)");

function setMenuOpen(isOpen) {
  navigation.hidden = !isOpen;
  menuToggle.setAttribute("aria-expanded", String(isOpen));
}

function updateNavigation() {
  const focusWasInside = navigation.contains(document.activeElement);
  const toggleHadFocus = document.activeElement === menuToggle;

  menuToggle.hidden = !compactNavigation.matches;
  setMenuOpen(!compactNavigation.matches);

  if (compactNavigation.matches && focusWasInside) {
    menuToggle.focus();
  } else if (!compactNavigation.matches && toggleHadFocus) {
    navigation.querySelector("a").focus();
  }
}

menuToggle.addEventListener("click", () => {
  setMenuOpen(navigation.hidden);
});

navigation.addEventListener("click", (event) => {
  const link = event.target.closest("a");
  if (!compactNavigation.matches || !link) return;

  const destination = document.querySelector(link.hash);
  destination.setAttribute("tabindex", "-1");
  destination.focus({ preventScroll: true });
  setMenuOpen(false);
});

document.querySelector(".masthead").addEventListener("keydown", (event) => {
  if (event.key === "Escape" && compactNavigation.matches && !navigation.hidden) {
    setMenuOpen(false);
    menuToggle.focus();
  }
});

compactNavigation.addEventListener("change", updateNavigation);
updateNavigation();

const regionFilter = document.querySelector(".region-filter");
const regionButtons = [...regionFilter.querySelectorAll("[data-filter]")];
const dispatches = [...document.querySelectorAll(".dispatch[data-region]")];
const filterStatus = document.querySelector("#filter-status");

regionFilter.addEventListener("click", (event) => {
  const selectedButton = event.target.closest("[data-filter]");
  if (!selectedButton || selectedButton.getAttribute("aria-pressed") === "true") return;

  const selectedRegion = selectedButton.dataset.filter;
  let visibleCount = 0;

  for (const button of regionButtons) {
    button.setAttribute("aria-pressed", String(button === selectedButton));
  }

  for (const dispatch of dispatches) {
    dispatch.hidden = selectedRegion !== "all" && dispatch.dataset.region !== selectedRegion;
    if (!dispatch.hidden) visibleCount += 1;
  }

  const noun = visibleCount === 1 ? "dispatch" : "dispatches";
  filterStatus.textContent = `${visibleCount} ${noun} shown.`;
});

regionFilter.hidden = false;

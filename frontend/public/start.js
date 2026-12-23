// The page can be read without this file. It lets people move the line and closes the menu on a phone.
const gate = document.querySelector(".gate");
const range = gate.querySelector(".gate__range");
const arrival = gate.getAnimations()[0]; // the line coming in from the right, made in start.css

function moveLine() {
  arrival?.finish();
  // The middle of the handle: it is 96px wide and stays inside the sheet.
  gate.style.setProperty("--cut", `calc(48px + ${range.value / 100} * (100% - 96px))`);
}

range.hidden = false;
range.addEventListener("input", moveLine);

// Every new message comes in with its real values first, and then the line covers them.
gate.querySelector("fieldset").addEventListener("change", () => {
  range.value = 50;
  moveLine();
  arrival?.play();
});

const menu = document.getElementById("menu");
menu.addEventListener("click", () => menu.matches(":popover-open") && menu.hidePopover());

// Marks the part you are reading in the list on the left. Between two parts, the last one stays marked.
const links = [...document.querySelectorAll(".parts__list a")];
const reading = new IntersectionObserver(
  (parts) => {
    const part = parts.find(({ isIntersecting }) => isIntersecting);
    if (!part) return;
    links.forEach((link) => link.removeAttribute("aria-current"));
    links.find((link) => link.hash === `#${part.target.id}`).setAttribute("aria-current", "true");
  },
  { rootMargin: "-35% 0px -65%" }, // a part counts when it lies on a line a third down the window
);
document.querySelectorAll(".part").forEach((part) => reading.observe(part));

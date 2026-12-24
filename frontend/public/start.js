// The page can be read without this file. It lets people move the line and closes the menu on a phone.
const gate = document.querySelector(".gate");
const sheet = gate.querySelector(".gate__sheet");
const range = gate.querySelector(".gate__range"); // has three steps, one for each place where the line may rest
const arrival = gate.getAnimations()[0]; // the line coming in from the right, made in start.css
const RESTS = { 0: "-2px", 50: "50%", 100: "calc(100% + 2px)" }; // at both ends the line leaves the sheet

function moveLine(place) {
  arrival?.finish();
  gate.style.setProperty("--cut", place);
}

function rest() {
  moveLine(RESTS[range.value]);
}

function follow(event) {
  const { left, width } = sheet.getBoundingClientRect();
  range.value = ((event.clientX - left) / width) * 100; // the browser rounds it to the nearest step
  moveLine(`${event.clientX - left}px`);
}

range.hidden = false;
range.addEventListener("input", rest);
sheet.addEventListener("pointerdown", (event) => {
  sheet.setPointerCapture(event.pointerId); // so that the line also follows outside the sheet
  gate.classList.add("gate--held");
  follow(event);
});
sheet.addEventListener("pointermove", (event) => sheet.hasPointerCapture(event.pointerId) && follow(event));
sheet.addEventListener("lostpointercapture", () => {
  gate.classList.remove("gate--held");
  rest();
});

// Every new message comes in with its real values first, and then the line covers them.
gate.querySelector("fieldset").addEventListener("change", () => {
  range.value = 50;
  rest();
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

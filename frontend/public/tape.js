// The first picture: the slider moves the edge of the tape over the letter. Dragging anywhere works, too.
const slider = document.querySelector("#tape-slider");
const letter = document.querySelector(".letter");
const move = () => letter.style.setProperty("--cut", `${slider.value}%`);
slider.addEventListener("input", move);
letter.addEventListener("pointermove", (event) => {
  if (event.buttons !== 1 || event.target === slider) return;
  const box = letter.getBoundingClientRect();
  slider.value = ((event.clientX - box.left) / box.width) * 100;
  move();
});
move();

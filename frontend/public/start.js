// Runs before the first paint. It only adds class names: they let the text wait for its entrance, and the
// timers show everything if a script is late or missing.
const root = document.documentElement;
root.classList.add("m-enter", "mo-js", "sc-js");
setTimeout(() => root.classList.add("m-enter-done"), 700);
setTimeout(() => root.classList.add("mo-safe", "sc-safe"), 2500);

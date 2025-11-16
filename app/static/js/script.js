// Dark / Light Theme Toggle
const root = document.documentElement;
const toggleButton = document.getElementById("theme-toggle");

if (localStorage.getItem("theme") === "light") {
    root.setAttribute("data-theme", "light");
    toggleButton.textContent = "🌙";
} else {
    root.setAttribute("data-theme", "dark");
    toggleButton.textContent = "☀️";
}

toggleButton.addEventListener("click", () => {
    const current = root.getAttribute("data-theme");
    const newTheme = current === "dark" ? "light" : "dark";

    root.setAttribute("data-theme", newTheme);
    localStorage.setItem("theme", newTheme);

    toggleButton.textContent = newTheme === "dark" ? "☀️" : "🌙";
});

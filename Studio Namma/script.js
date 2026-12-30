// Menu Toggle
const menuBtn = document.querySelector("#menuBtn");
const fixedMenu = document.querySelector(".fixed-menu");

menuBtn.addEventListener("click", () => {
  const isOpen = fixedMenu.style.top === "0%";
  fixedMenu.style.top = isOpen ? "-110%" : "0%";
});

// Cursor Tracking Elements
const box = document.querySelector(".cursor-box");
const pointer = document.querySelector(".pointer");
const hero = document.querySelector(".hero");

// Global Pointer Movement
window.addEventListener("mousemove", (e) => {
  pointer.style.left = `${e.clientX}px`;
  pointer.style.top = `${e.clientY}px`;
});

// Hero Section Cursor Box Hover
hero.addEventListener("mousemove", (e) => {
  box.style.left = `${e.clientX}px`;
  box.style.top = `${e.clientY}px`;
  box.style.visibility = "visible";
  pointer.style.visibility = "hidden";
});

hero.addEventListener("mouseleave", () => {
  box.style.visibility = "hidden";
  pointer.style.visibility = "visible";
});

// Hide Pointer over Vimeo Frame
const videoShell = document.querySelector(".videoshell");
videoShell.addEventListener("mouseenter", () => {
  pointer.style.visibility = "hidden";
});

videoShell.addEventListener("mouseleave", () => {
  pointer.style.visibility = "visible";
});

// Custom Pointer Hover Effect on Box1
const matera = document.querySelector(".box1");

matera.addEventListener("mouseenter", () => {
  pointer.textContent = "MATERA";
  pointer.style.width = "150px";
  pointer.style.height = "50px";
  pointer.style.color = "white";
  pointer.style.fontFamily = "sans-serif";
  pointer.style.fontWeight = "700";
  pointer.style.fontSize = "20px";
  pointer.style.borderRadius = "8px";
});

matera.addEventListener("mouseleave", () => {
  pointer.textContent = "";
  pointer.style.borderRadius = "50%";
  pointer.style.width = "20px";
  pointer.style.height = "20px";
});

const triggers = document.querySelectorAll(".hover-trigger");

triggers.forEach((trigger) => {
  const cards = trigger.querySelectorAll(".stack-card");
  let timeouts = [];
  const rotations = [-6, 4, -8, 6]; 

  trigger.addEventListener("mouseenter", () => {
    timeouts.forEach((t) => clearTimeout(t));
    timeouts = [];

    cards.forEach((card, index) => {
      card.style.setProperty("--rotation", `${rotations[index % rotations.length]}deg`);

      const timer = setTimeout(() => {
        card.classList.add("show");
      }, index * 50);

      timeouts.push(timer);
    });
  });

  trigger.addEventListener("mouseleave", () => {
    timeouts.forEach((t) => clearTimeout(t));
    timeouts = [];
    cards.forEach((card) => card.classList.remove("show"));
  });
});

const list = document.querySelector('.services-list');
const items = document.querySelectorAll('.service-item');
const videos = document.querySelectorAll('.bg-video');

items.forEach(item => {
  // Use 'mouseenter'/'mouseleave' for hover behavior, or 'click' for click behavior
  item.addEventListener('mouseenter', () => {
    const targetVideoId = item.getAttribute('data-video');
    const targetVideo = document.getElementById(targetVideoId);

    // Dim other list items
    list.classList.add('has-active');
    item.classList.add('active');

    // Show and play target video
    if (targetVideo) {
      targetVideo.currentTime = 0; // Reset video to start
      targetVideo.play();
      targetVideo.classList.add('active');
    }
  });

  item.addEventListener('mouseleave', () => {
    const targetVideoId = item.getAttribute('data-video');
    const targetVideo = document.getElementById(targetVideoId);

    // Reset list opacity
    list.classList.remove('has-active');
    item.classList.remove('active');

    // Hide and pause target video
    if (targetVideo) {
      targetVideo.pause();
      targetVideo.classList.remove('active');
    }
  });
});
const PRESETS = [
  {
    id: "everforest",
    name: "Everforest Dark",
    mode: "Oscuro",
    bg: "#1e2428",
    bgAlt: "#232a2e",
    surface: "#272e33",
    surface2: "#2d353b",
    border: "#3b454b",
    fg: "#d3c6aa",
    fgMuted: "#9da9a0",
    accent: "#a7c080",
    accent2: "#83c092",
    accentFg: "#1e2428",
    red: "#e67e80",
    yellow: "#dbbc7f",
    green: "#a7c080"
  },
  {
    id: "tokyo-night",
    name: "Tokyo Night",
    mode: "Oscuro",
    bg: "#16161e",
    bgAlt: "#1a1b26",
    surface: "#1f2335",
    surface2: "#24283b",
    border: "#3b4261",
    fg: "#c0caf5",
    fgMuted: "#7aa2f7",
    accent: "#7aa2f7",
    accent2: "#bb9af7",
    accentFg: "#16161e",
    red: "#f7768e",
    yellow: "#e0af68",
    green: "#9ece6a"
  },
  {
    id: "catppuccin-mocha",
    name: "Catppuccin Mocha",
    mode: "Oscuro",
    bg: "#11111b",
    bgAlt: "#181825",
    surface: "#1e1e2e",
    surface2: "#313244",
    border: "#45475a",
    fg: "#cdd6f4",
    fgMuted: "#a6adc8",
    accent: "#cba6f7",
    accent2: "#f5c2e7",
    accentFg: "#11111b",
    red: "#f38ba8",
    yellow: "#f9e2af",
    green: "#a6e3a1"
  },
  {
    id: "nord",
    name: "Nord Dark",
    mode: "Oscuro",
    bg: "#242933",
    bgAlt: "#2e3440",
    surface: "#3b4252",
    surface2: "#434c5e",
    border: "#4c566a",
    fg: "#eceff4",
    fgMuted: "#d8dee9",
    accent: "#88c0d0",
    accent2: "#81a1c1",
    accentFg: "#242933",
    red: "#bf616a",
    yellow: "#ebcb8b",
    green: "#a3be8c"
  },
  {
    id: "rose-pine",
    name: "Rosé Pine",
    mode: "Oscuro",
    bg: "#191724",
    bgAlt: "#1f1d2e",
    surface: "#26233a",
    surface2: "#2a273f",
    border: "#403d52",
    fg: "#e0def4",
    fgMuted: "#908caa",
    accent: "#ebbcba",
    accent2: "#c4a7e7",
    accentFg: "#191724",
    red: "#eb6f92",
    yellow: "#f6c177",
    green: "#9ccfd8"
  },
  {
    id: "gruvbox",
    name: "Gruvbox Dark",
    mode: "Oscuro",
    bg: "#1d2021",
    bgAlt: "#282828",
    surface: "#32302f",
    surface2: "#3c3836",
    border: "#504945",
    fg: "#ebdbb2",
    fgMuted: "#bdae93",
    accent: "#fe8019",
    accent2: "#fabd2f",
    accentFg: "#1d2021",
    red: "#fb4934",
    yellow: "#fabd2f",
    green: "#b8bb26"
  },
  {
    id: "dracula",
    name: "Dracula",
    mode: "Oscuro",
    bg: "#1e1f29",
    bgAlt: "#282a36",
    surface: "#303341",
    surface2: "#3b3e4f",
    border: "#44475a",
    fg: "#f8f8f2",
    fgMuted: "#bd93f9",
    accent: "#ff79c6",
    accent2: "#bd93f9",
    accentFg: "#1e1f29",
    red: "#ff5555",
    yellow: "#f1fa8c",
    green: "#50fa7b"
  },
  {
    id: "adwaita-light",
    name: "Adwaita Light",
    mode: "Claro",
    bg: "#f6f5f4",
    bgAlt: "#ebebeb",
    surface: "#ffffff",
    surface2: "#f0f0f0",
    border: "#d5d3cf",
    fg: "#2e3436",
    fgMuted: "#5e5c64",
    accent: "#3584e4",
    accent2: "#1c71d8",
    accentFg: "#ffffff",
    red: "#e01b24",
    yellow: "#e5a50a",
    green: "#2ec27e"
  }
];

const DISTRO_COMMANDS = {
  fedora: "sudo dnf install python3-gobject gtk4 libadwaita sassc gnome-shell-extension-user-theme",
  ubuntu: "sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 sassc gnome-shell-extension-user-theme",
  arch: "sudo pacman -S python-gobject gtk4 libadwaita sassc gnome-shell-extensions"
};

let activePresetIndex = 0;

function applyPreset(preset) {
  const root = document.documentElement;
  root.style.setProperty("--bg", preset.bg);
  root.style.setProperty("--bg-alt", preset.bgAlt);
  root.style.setProperty("--surface", preset.surface);
  root.style.setProperty("--surface-2", preset.surface2);
  root.style.setProperty("--border", preset.border);
  root.style.setProperty("--fg", preset.fg);
  root.style.setProperty("--fg-muted", preset.fgMuted);
  root.style.setProperty("--accent", preset.accent);
  root.style.setProperty("--accent-2", preset.accent2);
  root.style.setProperty("--accent-fg", preset.accentFg);
  root.style.setProperty("--red", preset.red);
  root.style.setProperty("--yellow", preset.yellow);
  root.style.setProperty("--green", preset.green);

  document.getElementById("current-theme-label").textContent = preset.name;
  document.getElementById("preview-preset-name").textContent = preset.name;

  document.querySelectorAll(".preset-card").forEach((card) => {
    card.classList.toggle("active", card.dataset.presetId === preset.id);
  });
}

function renderPresets() {
  const grid = document.getElementById("presets-grid");
  grid.innerHTML = "";

  PRESETS.forEach((preset, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "preset-card" + (idx === 0 ? " active" : "");
    btn.dataset.presetId = preset.id;

    btn.innerHTML = `
      <div class="preset-card-head">
        <span class="preset-name">${preset.name}</span>
        <span class="preset-mode">${preset.mode}</span>
      </div>
      <div class="preset-palette">
        <span style="background:${preset.bg}"></span>
        <span style="background:${preset.surface}"></span>
        <span style="background:${preset.accent}"></span>
        <span style="background:${preset.red}"></span>
        <span style="background:${preset.yellow}"></span>
        <span style="background:${preset.green}"></span>
      </div>
    `;

    btn.addEventListener("click", () => {
      activePresetIndex = idx;
      applyPreset(preset);
    });

    grid.appendChild(btn);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  renderPresets();
  applyPreset(PRESETS[0]);

  // Cycle themes from navbar pill
  document.getElementById("theme-cycle-btn").addEventListener("click", () => {
    activePresetIndex = (activePresetIndex + 1) % PRESETS.length;
    applyPreset(PRESETS[activePresetIndex]);
  });

  // Live border radius slider
  const radiusSlider = document.getElementById("radius-slider");
  const radiusValue = document.getElementById("radius-value");
  radiusSlider.addEventListener("input", (e) => {
    const val = `${e.target.value}px`;
    radiusValue.textContent = val;
    document.documentElement.style.setProperty("--radius", val);
  });

  // Window controls style toggle
  const winControls = document.getElementById("win-controls");
  document.querySelectorAll("#controls-toggle button").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#controls-toggle button").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const isGnome = btn.dataset.style === "gnome";
      winControls.classList.toggle("gnome-style", isGnome);
      winControls.classList.toggle("gnome-right", isGnome);
    });
  });

  // Distro tabs
  const depsCmd = document.getElementById("deps-cmd");
  document.querySelectorAll(".tab-btn").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      depsCmd.textContent = DISTRO_COMMANDS[tab.dataset.distro];
    });
  });

  // Copy buttons
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.getElementById(btn.dataset.copyTarget);
      if (!target) return;
      try {
        await navigator.clipboard.writeText(target.textContent);
        const orig = btn.textContent;
        btn.textContent = "¡Copiado!";
        setTimeout(() => {
          btn.textContent = orig;
        }, 1600);
      } catch {
        btn.textContent = "Error";
      }
    });
  });
});

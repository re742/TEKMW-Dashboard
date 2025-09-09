// Upload functionality (unchanged)
document.getElementById("uploadForm")?.addEventListener("submit", function (e) {
  e.preventDefault();

  const fileInput = document.getElementById("file");
  const file = fileInput.files[0];
  const allowedExtensions = ["csv", "json", "xml", "xls", "xlsx"];

  if (!file) {
    showFlash("⚠️ Please select a file.", "warning");
    return;
  }

  const ext = file.name.split(".").pop().toLowerCase();
  if (!allowedExtensions.includes(ext)) {
    showFlash("❌ Only CSV, JSON, XML, XLS or XLSX files are allowed.", "error");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  const progressContainer = document.querySelector(".progress-container");
  const progressBar = document.getElementById("progressBar");
  const progressText = document.getElementById("progressText");
  const uploadBtn = document.getElementById("uploadBtn");

  progressContainer.style.display = "flex";
  progressBar.style.width = "0%";
  progressText.textContent = "0%";
  uploadBtn.disabled = true;

  let percent = 0;
  const interval = setInterval(() => {
    if (percent < 95) {
      percent += 2;
      progressBar.style.width = percent + "%";
      progressText.textContent = percent + "%";
    }
  }, 30);

  fetch("/upload", {
    method: "POST",
    body: formData,
  })
    .then((response) => response.text())
    .then((html) => {
      clearInterval(interval);
      progressBar.style.width = "100%";
      progressText.textContent = "100%";

      setTimeout(() => {
        progressContainer.style.display = "none";
        progressBar.style.width = "0%";
        progressText.textContent = "0%";
      }, 800);

      uploadBtn.disabled = false;

      document.open();
      document.write(html);
      document.close();
    })
    .catch(() => {
      clearInterval(interval);
      uploadBtn.disabled = false;
      progressContainer.style.display = "none";
      progressBar.style.width = "0%";
      progressText.textContent = "0%";
      showFlash("❌ Upload failed. Try again.", "error");
    });
});

// ✅ Auto-hide Flask flash messages
window.addEventListener("load", () => {
  setTimeout(() => {
    document.querySelectorAll('.flash').forEach(flash => {
      flash.style.opacity = '0';   // trigger fade
      setTimeout(() => flash.remove(), 500); // remove after fade
    });
  }, 3000);
});

// ✅ Profile dropdown toggle
document.getElementById("profileBtn")?.addEventListener("click", function (e) {
  e.stopPropagation(); // stop bubbling to window
  document.getElementById("dropdownMenu").classList.toggle("show");
});

// ✅ Close dropdown when clicking outside
window.addEventListener("click", function (e) {
  if (!e.target.closest(".profile-container")) {
    document.getElementById("dropdownMenu").classList.remove("show");
  }
});

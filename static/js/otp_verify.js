document.addEventListener("DOMContentLoaded", () => {
  let timerBox = document.getElementById("timerBox");
  let timeLeft = 120// 2minutes=120seconds

  function updateTimerDisplay(seconds) {
    const minutes = String(Math.floor(seconds / 60)).padStart(2, "0");
    const secs = String(seconds % 60).padStart(2, "0");
    timerBox.textContent = `${minutes}:${secs}`;
  }

  updateTimerDisplay(timeLeft);

  const countdown = setInterval(() => {
    timeLeft--;
    updateTimerDisplay(timeLeft);

    if (timeLeft <= 0) {
      clearInterval(countdown);
      timerBox.textContent = "OTP expired";
      timerBox.style.color = "red";
      document.getElementById("verifyBtn").disabled = true;
    }
  }, 1000);
});

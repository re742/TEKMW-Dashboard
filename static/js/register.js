function togglePassword(fieldId, iconElement) {
  const field = document.getElementById(fieldId);
  if (field.type === "password") {
    field.type = "text";
    iconElement.textContent = "🙈";
  } else {
    field.type = "password";
    iconElement.textContent = "👁️";
  }
}

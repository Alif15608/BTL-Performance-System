document.addEventListener("DOMContentLoaded", function() {
    document.getElementById("changePasswordBtn").addEventListener("click", function() {
        const formContainer = document.getElementById("passwordFormContainer");
        formContainer.style.display = formContainer.style.display === "none" ? "block" : "none";
    });
    document.querySelector('form').addEventListener('submit', function(e) {
        e.preventDefault();
        const oldPassword = document.querySelector('input[name="old_password"]').value;
        const newPassword = document.querySelector('input[name="new_password"]').value;
        const newPasswordConfirm = document.querySelector('input[name="new_password_confirm"]').value;
        const csrfToken = document.querySelector('input[name="csrfmiddlewaretoken"]').value; 
        const form = document.querySelector('form');
        const url = form.getAttribute('data-url');
        const loginUrl = this.getAttribute('data-login-url');
        fetch(url, {
            method: "POST",
            headers: {
                "X-CSRFToken": csrfToken,
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                old_password: oldPassword,
                new_password: newPassword,
                new_password_confirm: newPasswordConfirm
            })
        })
        .then(response => response.json())
        .then(data => {
            document.querySelectorAll('.error-message').forEach(el => el.remove());
            if (data.success) {
                window.location.href = loginUrl; 
            } else {
                if (data.errors.old_password_error) {
                    showError("old_password", data.errors.old_password_error);
                }
                if (data.errors.new_password_error) {
                    showError("new_password", data.errors.new_password_error);
                }
                if (data.errors.new_password_confirm_error) {
                    showError("new_password_confirm", data.errors.new_password_confirm_error);
                }
            }
        })
        .catch(error => console.error("Error:", error));
    });
    function showError(fieldName, message) {
        const inputField = document.querySelector(`input[name="${fieldName}"]`);
        const errorEl = document.createElement("small");
        errorEl.classList.add("text-danger", "error-message");
        errorEl.textContent = message;
        inputField.parentNode.insertBefore(errorEl, inputField.nextSibling);
    }
});
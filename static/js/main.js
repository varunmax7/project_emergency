// Basic JavaScript for AlertAI

// Prevent double form submission
document.addEventListener('submit', function (e) {
    const form = e.target;
    if (form.querySelector('button[type="submit"]')) {
        const submitButton = form.querySelector('button[type="submit"]');
        submitButton.disabled = true;
        submitButton.textContent = 'Please wait...';
    }
});

// Auto-hide alerts after 5 seconds
setTimeout(function () {
    document.querySelectorAll('.alert').forEach(function (alert) {
        alert.style.display = 'none';
    });
}, 5000);
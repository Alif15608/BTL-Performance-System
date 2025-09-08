
document.addEventListener("DOMContentLoaded", function () {
    const paginationForms = document.querySelectorAll('.pagination form');
    const spinner = document.getElementById('loadingSpinner');

    paginationForms.forEach(form => {
        form.addEventListener('submit', function () {
            if (spinner) {
                spinner.style.display = 'block';
            }
        });
    });
});

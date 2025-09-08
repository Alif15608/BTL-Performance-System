document.addEventListener('DOMContentLoaded', function () {
    const form = document.querySelector('form');
    const searchBtn = form.querySelector('button[type="submit"]');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const resultsContainer = document.getElementById('resultsContainer');

    form.addEventListener('submit', function () {
        // Show the loading spinner
        loadingSpinner.style.display = 'block';

        // Hide previous results if present
        if (resultsContainer) {
            resultsContainer.style.display = 'none';
        }

        // Disable the button to prevent multiple clicks
        searchBtn.disabled = true;
        searchBtn.innerText = 'Searching...';
    });
});
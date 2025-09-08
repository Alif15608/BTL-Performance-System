document.addEventListener('DOMContentLoaded', function () {
    const ctx = document.getElementById('callChart').getContext('2d');

    // Fetch call statistics from the Django API
    fetch('/home/')
        .then(response => response.json())
        .then(data => {
            // Prepare data for the chart
            const labels = data.dates;
            const successfulCalls = data.successful_calls;
            const unsuccessfulCalls = data.unsuccessful_calls;

            // Create the chart
            const callChart = new Chart(ctx, {
                type: 'bar', // You can change this to 'line', 'pie', etc.
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: 'Successful Calls',
                            data: successfulCalls,
                            backgroundColor: 'rgba(75, 192, 192, 0.2)',
                            borderColor: 'rgba(75, 192, 192, 1)',
                            borderWidth: 1
                        },
                        {
                            label: 'Unsuccessful Calls',
                            data: unsuccessfulCalls,
                            backgroundColor: 'rgba(255, 99, 132, 0.2)',
                            borderColor: 'rgba(255, 99, 132, 1)',
                            borderWidth: 1
                        }
                    ]
                },
                options: {
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        })
        .catch(error => console.error('Error fetching call statistics:', error)); // Error handling
});

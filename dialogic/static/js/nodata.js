function fetchResults() {
    $('#loading').show();  // Show spinner
    $('#resultsContainer').hide();  // Hide old table
    $('#noDataMessage').addClass('d-none');  // Hide "No Data" message

    $.ajax({
        url: '/your-fetch-url/',
        type: 'GET',
        data: $('#your-filter-form').serialize(), // Modify if you're using a different form
        success: function (data) {
            $('#loading').hide();  // Hide spinner

            if ($(data).find('tbody tr').length > 0) {
                $('#resultsContainer').html($(data).find('#resultsContainer').html()).show();
            } else {
                $('#noDataMessage').removeClass('d-none'); // Show "No Data Found"
            }
        },
        error: function () {
            $('#loading').hide();
            $('#noDataMessage').removeClass('d-none').html('<div class="alert alert-danger">Error fetching data</div>');
        }
    });
}

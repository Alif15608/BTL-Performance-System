document.getElementById('exportButton').addEventListener('click', function() {
    // Get the table element
    var table = document.getElementById('resultsTable');
    // Create a new workbook and add the table data
    var wb = XLSX.utils.table_to_book(table, { sheet: "Results" });
    // Ask the user for a file name
    var fileName = prompt("Please enter the file name");
    if (fileName) {
        XLSX.writeFile(wb, fileName + '.xlsx');
    } else {
        XLSX.writeFile(wb, 'results.xlsx'); // Default name 
    }
});
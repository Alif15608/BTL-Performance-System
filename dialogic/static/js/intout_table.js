document.addEventListener('DOMContentLoaded', function() {
    const exportButton = document.getElementById('exportButton');
    if (!exportButton) return;

    exportButton.addEventListener('click', async function() {
        const btn = this;
        const originalText = btn.innerHTML;
        
        try {
            // Set loading state
            btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Exporting...';
            btn.disabled = true;
            
            // Collect all filter parameters
            const form = document.querySelector('form');
            const formData = new FormData(form);
            const params = new URLSearchParams();
            
            // Add all form values except CSRF token
            for (const [key, value] of formData.entries()) {
                if (value && key !== 'csrfmiddlewaretoken') {
                    params.append(key, value);
                }
            }
            
            // Get export format
            const useExcel = confirm("Export Format:\n\nClick OK for Excel (XLSX)\nClick Cancel for CSV");
            const exportFormat = useExcel ? 'xlsx' : 'csv';
            params.append('format', exportFormat);
            
            // Get total records count from page
            const totalText = document.querySelector('.pagination')?.textContent || '';
            const totalMatch = totalText.match(/of (\d+)/);
            const totalRecords = totalMatch ? parseInt(totalMatch[1]) : 0;
            
            // Set default filename with timestamp (UTC+6)
            const now = new Date();
            const bdTime = new Date(now.getTime() + (now.getTimezoneOffset() * 60000) + (6 * 60 * 60 * 1000));
            const timestamp = bdTime.toISOString().slice(0, 19).replace(/[:T]/g, '-');
            const defaultName = `IntOut-${timestamp}`;
            
            // Get filename from user
            const fileName = prompt("Enter file name (without extension)", defaultName) || defaultName;
            params.append('filename', fileName);
            
            // Warn for large exports
            if (totalRecords > 100000) {
                const shouldContinue = confirm(
                    `Preparing to export ${totalRecords.toLocaleString()} records.\n\n` +
                    `This may take several minutes for ${exportFormat.toUpperCase()} format.\n` +
                    `For faster export, consider using CSV format for large datasets.\n\n` +
                    `Click OK to continue or Cancel to abort.`
                );
                if (!shouldContinue) return;
            }
            
            // Start export - CORRECTED URL TO MATCH YOUR URL PATTERN
            const response = await fetch(`/intout/export/?${params.toString()}`);
            
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(errorText || 'Export failed');
            }
            
            // Download the file
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${fileName}.${exportFormat}`;
            document.body.appendChild(a);
            a.click();
            
            // Clean up
            setTimeout(() => {
                URL.revokeObjectURL(url);
                document.body.removeChild(a);
            }, 100);
            
        } catch (error) {
            console.error('Export error:', error);
            alert(`Export failed: ${error.message}`);
        } finally {
            // Reset button state
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
});
// Incoming Trunk  
document.getElementById('incomingANS').addEventListener('change', function() {
    const providerSelect = document.getElementById('providerSelect');
    providerSelect.disabled = !this.checked;
});
// Outgoing TG
document.getElementById('outgoingANS').addEventListener('change', function() {
    const outgoingProviderSelect = document.getElementById('outgoingProviderSelect');
    outgoingProviderSelect.disabled = !this.checked;
}); 
// Incoming IP
document.getElementById('incomingANSroute').addEventListener('change', function() {
    const incomingANSrouteSelect = document.getElementById('incomingANSrouteSelect');
    incomingANSrouteSelect.disabled = !this.checked;
});                                        
// Outgoing IP
document.getElementById('outgoingANSroute').addEventListener('change', function() {
    const outgoingANSrouteInput = document.getElementById('outgoingANSrouteInput');
    outgoingANSrouteInput.disabled = !this.checked;
});
// Incoming IP select
document.getElementById('providerSelect').addEventListener('change', function() {
    const providerId = this.value;
    const routeSelect = document.getElementById('incomingANSrouteSelect');
    fetchRoutes(providerId, routeSelect);
});
// Outgoing IP select
document.getElementById('outgoingProviderSelect').addEventListener('change', function() {
    const outproviderId = this.value;
    const routeSelect = document.getElementById('outgoingANSrouteInput');
    fetchRoutes(outproviderId, routeSelect);
});                        
// refetching the IP again
document.addEventListener('DOMContentLoaded', function() {
    const providerSelect = document.getElementById('providerSelect');
    const outproviderSelect = document.getElementById('outgoingProviderSelect');
    const incomingRouteSelect = document.getElementById('incomingANSrouteSelect');
    const outgoingRouteSelect = document.getElementById('outgoingANSrouteInput');
    // Check if a provider is already selected
    if (providerSelect.value) {
        // Fetch routes for the selected provider
        fetchRoutes(providerSelect.value, incomingRouteSelect);  // For incoming routes
    }
    if (outproviderSelect.value)
    {
        fetchRoutes(outproviderSelect.value, outgoingRouteSelect); // For outgoing routes
    }
    // Dynamic route fetching when provider changes
    providerSelect.addEventListener('change', function() {
        const providerId = this.value;
        // Fetch incoming routes
        fetchRoutes(providerId, incomingRouteSelect);
    });
    outproviderSelect.addEventListener('change', function() {
        const providerId = this.value;
        // Fetch outgoing routes
        fetchRoutes(providerId, outgoingRouteSelect);
    });
});
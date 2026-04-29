// UNIFIED TIME FORMATTING FUNCTION
// This ensures both popup and table use EXACTLY the same formatting

function formatTimeUnified(timeString) {
    if (!timeString) return 'Unknown';
    
    console.log('Formatting time:', timeString);
    
    const emergencyTime = new Date(timeString);
    
    // Format using EXACT same options for both popup and table
    const timeStr = emergencyTime.toLocaleString('en-US', {
        month: 'short',
        day: '2-digit', 
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false
    });
    
    console.log('Formatted time:', timeStr);
    return timeStr;
}

// Export for use in both popup and table
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { formatTimeUnified };
}

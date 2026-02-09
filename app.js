// Mock Database Mapping Spot IDs to Owners
const PARKING_DB = {
    "101": { owner: "John Doe", plate: "NY-789-A", phone: "+1XXX-XXX-101" },
    "102": { owner: "Alice Smith", plate: "CA-456-B", phone: "+1XXX-XXX-102" },
    "103": { owner: "Bob Wilson", plate: "TX-221-C", phone: "+1XXX-XXX-103" }
};

document.addEventListener('DOMContentLoaded', () => {
    // 1. Get Spot ID from URL (e.g., index.html?id=101)
    const urlParams = new URLSearchParams(window.location.search);
    const spotId = urlParams.get('id') || "101"; // Fallback to 101 for demo

    const spotInfo = PARKING_DB[spotId] || { owner: "Unknown", plate: "N/A", phone: "N/A" };

    // 2. Update UI
    const spotEl = document.getElementById('spot-number');
    const plateEl = document.getElementById('authorized-plate');
    const statusText = document.getElementById('status-text');
    const alertSpot = document.getElementById('alert-spot');

    spotEl.innerText = `Spot #${spotId}`;
    plateEl.innerText = spotInfo.plate;
    statusText.innerText = "Active • Monitored";
    alertSpot.innerText = spotId;

    // 3. Handle Reporting & Arrival
    const arrivalBtn = document.getElementById('arrival-btn');
    const reportBtn = document.getElementById('report-btn');
    const modal = document.getElementById('notification-modal');
    const modalTitle = modal.querySelector('h2');
    const modalText = modal.querySelector('p');
    const closeBtn = document.getElementById('close-modal');

    // Arrival Notification
    arrivalBtn.addEventListener('click', () => {
        fireArrivalMessage(spotId, spotInfo);
        modalTitle.innerText = "Check-in Successful!";
        modalText.innerText = `The owner (${spotInfo.owner}) has been notified that a car has arrived at Spot #${spotId}.`;
        modal.classList.remove('hidden');
    });

    // Violation Reporting
    reportBtn.addEventListener('click', () => {
        fireViolationMessage(spotId, spotInfo);
        modalTitle.innerText = "Violation Reported!";
        modalText.innerText = `Alert sent to the owner. They are on their way to check Spot #${spotId}.`;
        modal.classList.remove('hidden');
    });

    closeBtn.addEventListener('click', () => {
        modal.classList.add('hidden');
    });
});

/**
 * Fires arrival message (Simulates SMS/Push)
 */
function fireArrivalMessage(spotId, info) {
    console.log(`%c[SMS FIRE] To: ${info.phone}`, "color: #10b981; font-weight: bold; font-size: 1.2rem;");
    console.log(`MESSAGE CONTENT: "Hello ${info.owner}, a car has just ARRIVED and checked into your parking Spot #${spotId}."`);
}

/**
 * Fires violation message (Simulates SMS/Push)
 */
function fireViolationMessage(spotId, info) {
    console.log(`%c[SMS FIRE] To: ${info.phone}`, "color: #ef4444; font-weight: bold; font-size: 1.2rem;");
    console.log(`MESSAGE CONTENT: "URGENT: ${info.owner}, someone reported an unauthorized car at your Spot #${spotId}. Please check immediately."`);
}

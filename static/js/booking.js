// static/js/booking.js - Live Fare & Add-on Recalculation Engine

function updateLiveSummary(baseFare, taxes) {
  let mealPrice = 0.0;
  let baggagePrice = 0.0;

  // Selected meal calculation
  const selectedMeal = document.querySelector('input[name="meal_id"]:checked');
  if (selectedMeal && selectedMeal.dataset.price) {
    mealPrice = parseFloat(selectedMeal.dataset.price);
  }

  // Selected baggage calculation
  const selectedBaggage = document.querySelector('input[name="baggage_id"]:checked');
  if (selectedBaggage && selectedBaggage.dataset.price) {
    baggagePrice = parseFloat(selectedBaggage.dataset.price);
  }

  const grandTotal = parseFloat(baseFare) + mealPrice + baggagePrice + parseFloat(taxes);
  
  const displayElem = document.getElementById('live-grand-total');
  if (displayElem) {
    displayElem.innerText = '$' + grandTotal.toFixed(2);
  }
}

// Hook change events on radio buttons
document.addEventListener('DOMContentLoaded', () => {
  const radioInputs = document.querySelectorAll('input[name="meal_id"], input[name="baggage_id"]');
  radioInputs.forEach(input => {
    input.addEventListener('change', () => {
      const baseFare = parseFloat(document.getElementById('base-fare-val')?.value || 280.0);
      const taxes = parseFloat(document.getElementById('taxes-val')?.value || 45.0);
      updateLiveSummary(baseFare, taxes);
    });
  });
});

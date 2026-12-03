// static/js/seat_map.js - Interactive Aircraft Seat Selection Logic
let currentSelectedId = null;

function selectSeat(id, seatNumber, extraFee) {
  // Deselect previously selected seat button
  if (currentSelectedId) {
    const prevBtn = document.getElementById(`seat-btn-${currentSelectedId}`);
    if (prevBtn) {
      prevBtn.classList.remove('seat-selected', 'bg-indigo-600', 'text-white');
    }
  }

  // Highlight newly selected seat button
  currentSelectedId = id;
  const newBtn = document.getElementById(`seat-btn-${id}`);
  if (newBtn) {
    newBtn.classList.add('seat-selected', 'bg-indigo-600', 'text-white');
  }

  // Update hidden form input
  const hiddenInput = document.getElementById('selected_seat_id');
  if (hiddenInput) {
    hiddenInput.value = id;
  }

  // Update live display label
  const seatLabel = document.getElementById('chosen-seat-label');
  if (seatLabel) {
    seatLabel.innerText = `${seatNumber} (+$${parseFloat(extraFee).toFixed(2)})`;
    seatLabel.classList.remove('text-slate-400');
    seatLabel.classList.add('text-indigo-900');
  }

  // Enable the continue button
  const continueBtn = document.getElementById('continue-btn');
  if (continueBtn) {
    continueBtn.disabled = false;
    continueBtn.classList.remove('cursor-not-allowed', 'opacity-50');
  }
}

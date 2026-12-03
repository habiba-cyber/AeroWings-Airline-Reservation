// static/js/search.js - Flight Search Client-side Validation & Dynamic Helpers

document.addEventListener('DOMContentLoaded', () => {
  const originSelect = document.querySelector('select[name="origin"]');
  const destSelect = document.querySelector('select[name="destination"]');
  const searchForm = document.getElementById('flight-search-form');

  // Prevent selecting identical origin and destination
  if (searchForm) {
    searchForm.addEventListener('submit', (e) => {
      if (originSelect && destSelect && originSelect.value && destSelect.value) {
        if (originSelect.value === destSelect.value) {
          e.preventDefault();
          alert('Origin and Destination airports cannot be the same! Please pick two different airports.');
        }
      }
    });
  }

  // Set default date to today if empty
  const dateInput = document.querySelector('input[type="date"]');
  if (dateInput && !dateInput.value) {
    const today = new Date().toISOString().split('T')[0];
    dateInput.value = today;
    dateInput.min = today;
  }
});

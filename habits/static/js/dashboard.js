// Dashboard-specific JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Toggle functionality
    const toggleCheckboxes = document.querySelectorAll('.toggle-checkbox');
    
    toggleCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            const habitCard = this.closest('.habit-card');
            const completionId = habitCard.dataset.completionId;
            
            // Toggle the completed class for visual feedback
            habitCard.classList.toggle('completed');
            
            // Update the stats
            updateStats();
            
            // Send AJAX request to update completion status
            updateCompletionStatus(completionId, this.checked);
        });
    });
    
    // Form interactivity
    const formInputs = document.querySelectorAll('input, select, textarea');
    
    formInputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        
        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
        
        // Add error class if field has errors
        if (input.nextElementSibling && input.nextElementSibling.classList.contains('errorlist')) {
            input.classList.add('error');
        }
    });
    
    // Calendar interactivity
    const completionStatuses = document.querySelectorAll('.completion-status');
    
    completionStatuses.forEach(status => {
        status.addEventListener('click', function() {
            this.classList.toggle('completed');
            this.classList.toggle('not-completed');
            
            const title = this.getAttribute('title');
            if (title.includes('Completed')) {
                this.setAttribute('title', title.replace('Completed', 'Not Completed'));
            } else {
                this.setAttribute('title', title.replace('Not Completed', 'Completed'));
            }
        });
    });
});

function updateStats() {
    const completedElement = document.getElementById('stat-completed');
    const pendingElement = document.getElementById('stat-pending');
    
    const completedCount = document.querySelectorAll('.habit-card.completed').length;
    const totalCount = document.querySelectorAll('.habit-card').length;
    const pendingCount = totalCount - completedCount;
    
    if (completedElement) completedElement.textContent = completedCount;
    if (pendingElement) pendingElement.textContent = pendingCount;
}

function updateCompletionStatus(completionId, completed) {
    // AJAX request to update completion status
    fetch('/api/update-completion/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken(),
        },
        body: JSON.stringify({
            completion_id: completionId,
            completed: completed
        })
    })
    .then(response => response.json())
    .then(data => {
        if (!data.success) {
            // Revert the UI change if the request failed
            const habitCard = document.querySelector(`[data-completion-id="${completionId}"]`);
            habitCard.classList.toggle('completed');
            updateStats();
        }
    })
    .catch(error => {
        console.error('Error updating completion status:', error);
    });
}

function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}

// History page functions
function filterHistory() {
    const select = document.getElementById('habit-select');
    window.location.href = select.value;
}
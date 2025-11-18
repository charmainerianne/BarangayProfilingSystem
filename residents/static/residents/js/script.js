// 1. Camera Configuration
let cameraInitialized = false;

function initCamera() {
    if(document.getElementById('my_camera') && !cameraInitialized) {
        Webcam.set({
            width: 320,
            height: 240,
            image_format: 'jpeg',
            jpeg_quality: 90
        });
        Webcam.attach('#my_camera');
        cameraInitialized = true;
    }
}

function take_snapshot() {
    Webcam.snap(function(data_uri) {
        let hiddenInput = document.getElementById('webcam_image');
        if (hiddenInput) {
            hiddenInput.value = data_uri;
            hiddenInput.classList.remove('input-error'); // Clear error if any
        }
        
        let resultDiv = document.getElementById('results');
        if (resultDiv) {
            resultDiv.innerHTML = '<span class="text-success fw-bold"><i class="bi bi-check-circle-fill"></i> Photo Captured!</span>';
        }
    });
}

// 2. Wizard Logic
function nextStep(targetStep) {
    let activeSection = document.querySelector('.step-section.active');
    if (!activeSection) return; 

    let currentStepId = activeSection.id; 
    let currentStepNum = parseInt(currentStepId.replace('step', ''));

    // CHECK: If moving forward, validate current section
    if (targetStep > currentStepNum) {
        if (!validateSection(activeSection)) {
            return; // STOP if invalid
        }
    }

    // SWITCH STEPS
    document.querySelectorAll('.step-section').forEach(el => el.classList.remove('active'));
    document.getElementById('step' + targetStep).classList.add('active');
    
    // UPDATE UI
    updateProgressBar(targetStep);

    // Init Camera on Step 3
    if(targetStep === 3) {
        setTimeout(initCamera, 100);
    }
}

// 3. ROBUST VALIDATION LOGIC
function validateSection(section) {
    let isValid = true;
    
    // A. Standard Inputs (Text, Date, Number, Select, File, Textarea)
    let standardInputs = section.querySelectorAll('input:not([type="radio"]):not([type="checkbox"]):not([type="hidden"]), select, textarea');
    standardInputs.forEach(input => {
        if (input.hasAttribute('required') && !input.value.trim()) {
            isValid = false;
            showError(input);
        }
    });

    // B. Radio Buttons (Groups)
    let radioNames = new Set();
    section.querySelectorAll('input[type="radio"][required]').forEach(r => radioNames.add(r.name));
    
    radioNames.forEach(name => {
        let radios = section.querySelectorAll(`input[name="${name}"]`);
        let isChecked = Array.from(radios).some(r => r.checked);
        if (!isChecked) {
            isValid = false;
            // Highlight all radio labels in the group
            radios.forEach(r => showError(r.closest('.form-check').querySelector('label'))); 
        }
    });

    // C. Checkboxes (Single)
    section.querySelectorAll('input[type="checkbox"][required]').forEach(box => {
        if (!box.checked) {
            isValid = false;
            showError(box.closest('.form-check').querySelector('label'));
        }
    });

    // D. Hidden Inputs (Specific for Camera)
    let webcamInput = section.querySelector('input[name="webcam_image"]');
    if (webcamInput && webcamInput.hasAttribute('required') && !webcamInput.value) {
        isValid = false;
        // Find the camera box and shake it
        let cameraBox = document.getElementById('my_camera');
        if (cameraBox) {
            cameraBox.classList.add('input-error');
            setTimeout(() => cameraBox.classList.remove('input-error'), 500);
        }
        alert("Please capture a photo for Face Recognition to proceed.");
    }

    return isValid;
}

// Helper to show red border/shake
function showError(element) {
    element.classList.add('input-error');
    // Remove error on interaction
    element.addEventListener('input', () => element.classList.remove('input-error'), { once: true });
    element.addEventListener('change', () => element.classList.remove('input-error'), { once: true });
}

function updateProgressBar(step) {
    document.querySelectorAll('.step-circle').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.progress-line').forEach(el => el.classList.remove('active'));

    for(let i=1; i<=step; i++) {
        let circle = document.getElementById('c' + i);
        if (circle) circle.classList.add('active');
        
        if(i < step) {
            let line = document.getElementById('l' + i);
            if (line) line.classList.add('active');
        }
    }
}
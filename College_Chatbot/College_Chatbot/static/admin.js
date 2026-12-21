document.addEventListener("DOMContentLoaded", function () {

    const statusForms = document.querySelectorAll(".status-form");
    const confirmForms = document.querySelectorAll(".confirm-action-form");
    const winnerUploadForm = document.getElementById("winnerUploadForm");
    const winnerPhotoInput = document.getElementById("winnerPhoto");

    statusForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const confirmed = window.confirm(
                "Are you sure you want to update this complaint status?"
            );
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    confirmForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const promptText =
                form.dataset.confirm || "Are you sure you want to proceed?";
            if (!window.confirm(promptText)) {
                event.preventDefault();
            }
        });
    });

    if (winnerUploadForm && winnerPhotoInput) {
        winnerUploadForm.addEventListener("submit", function (event) {
            const file = winnerPhotoInput.files && winnerPhotoInput.files[0];
            if (file && file.size > 5 * 1024 * 1024) {
                window.alert(
                    "Selected image exceeds 5 MB. Please choose a smaller photo."
                );
                event.preventDefault();
            }
        });
    }

});
